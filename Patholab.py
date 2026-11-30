import uuid
from datetime import datetime, timedelta
import mysql.connector
from waitress import serve
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "pathology-ai-secret-key"

# ---------------------------------------------------------
# MYSQL DATABASE CONFIGURATION
# ---------------------------------------------------------
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",            
    "password": "test", 
    "database": "pathology_ai_db",
    "port": 3306,
}


def get_db():
    return mysql.connector.connect(**MYSQL_CONFIG)


# ---------------------------------------------------------
# 1. AI ENGINE: SAMPLE DELAY & MISROUTING DETECTOR
# ---------------------------------------------------------
EXPECTED_DEPT_BY_TEST = {
    "CBC": "Hematology",
    "HbA1c": "Biochemistry",
    "Lipid Profile": "Biochemistry",
    "Blood Culture": "Microbiology",
    "Serum Potassium": "Biochemistry",
}


def analyze_sample_ai(sample_row):
    """Predicts turnaround delays and flags department misrouting."""
    alerts = []
    status = sample_row["status"]
    test_type = sample_row["test_type"]
    current_bench = sample_row["current_bench"]
    created_at = sample_row["created_at"]  # MySQL returns a datetime object directly
    elapsed_mins = (datetime.now() - created_at).total_seconds() / 60.0

    # Misrouting check
    expected_dept = EXPECTED_DEPT_BY_TEST.get(test_type, "General Lab")
    if current_bench not in ("Collection Hub", "Dispatch", expected_dept):
        alerts.append(f"MISROUTED: Sent to {current_bench}, expected {expected_dept}")

    # Delay prediction check (SLA thresholds in minutes)
    if status in ("Collected", "In Transit") and elapsed_mins > 45:
        alerts.append(f"DELAY RISK: {int(elapsed_mins)}m in transit (SLA: 45m)")
    elif status == "Lab Processing" and elapsed_mins > 120:
        alerts.append(f"SLA BREACH: Processing delayed ({int(elapsed_mins)}m)")

    return " | ".join(alerts) if alerts else "On Track"


# ---------------------------------------------------------
# 2. AI ENGINE: LABORATORY REPORT VALIDATOR
# ---------------------------------------------------------
REFERENCE_RANGES = {
    "CBC": {"unit": "g/dL (Hb)", "min": 12.0, "max": 17.5, "crit_low": 7.0, "crit_high": 20.0, "max_delta_pct": 25.0},
    "Serum Potassium": {"unit": "mmol/L", "min": 3.5, "max": 5.1, "crit_low": 2.8, "crit_high": 6.2, "max_delta_pct": 20.0},
    "HbA1c": {"unit": "%", "min": 4.0, "max": 5.6, "crit_low": 3.0, "crit_high": 14.0, "max_delta_pct": 15.0},
    "Lipid Profile": {"unit": "mg/dL (LDL)", "min": 0.0, "max": 100.0, "crit_low": 0.0, "crit_high": 250.0, "max_delta_pct": 30.0},
    "Blood Culture": {"unit": "CFU/mL", "min": 0.0, "max": 0.0, "crit_low": -1.0, "crit_high": 1.0, "max_delta_pct": 100.0},
}


def validate_report_ai(test_type, result_val, prev_val, notes):
    """Checks completeness, critical values, delta shifts, and inconsistencies."""
    flags = []
    ref = REFERENCE_RANGES.get(test_type)

    # 1. Completeness check
    if result_val is None or str(result_val).strip() == "":
        return "BLOCKED: Missing primary test value"
    if not notes or len(notes.strip()) < 3:
        flags.append("INCOMPLETE: Missing technician QC note")

    val = float(result_val)
    prev = float(prev_val) if prev_val is not None else None

    if ref:
        # 2. Critical panic value check
        if val <= ref["crit_low"] or val >= ref["crit_high"]:
            flags.append(f"CRITICAL VALUE ({val} {ref['unit']}): Immediate clinician call required")
        elif val < ref["min"] or val > ref["max"]:
            flags.append(f"Out of Range ({val} {ref['unit']})")

        # 3. Delta check (unexpected change vs historical value)
        if prev is not None and prev > 0:
            pct_change = abs(val - prev) / prev * 100.0
            if pct_change > ref["max_delta_pct"]:
                flags.append(f"DELTA ALERT: {pct_change:.1f}% shift from prior ({prev})")

    # 4. Inconsistency check
    if test_type == "Serum Potassium" and val > 5.5 and "hemolyzed" not in notes.lower():
        flags.append("INCONSISTENCY: High K+ without hemolysis check noted")

    return " | ".join(flags) if flags else "AI Verified: Ready for Sign-off"


# ---------------------------------------------------------
# 3. AI ENGINE: HOME COLLECTION DISPATCH & ETA
# ---------------------------------------------------------
TECHNICIANS = [
    {"name": "Ravi Kumar", "zone": "North", "base_eta": 20},
    {"name": "Ananya Sharma", "zone": "South", "base_eta": 25},
    {"name": "Vikram Singh", "zone": "East", "base_eta": 18},
    {"name": "Meera Nair", "zone": "West", "base_eta": 22},
]


def assign_home_collection_ai(zone, active_zone_count):
    """Groups visits geographically and predicts arrival ETA."""
    tech = next((t for t in TECHNICIANS if t["zone"] == zone), TECHNICIANS[0])
    predicted_eta = tech["base_eta"] + (active_zone_count * 12)
    eta_time = (datetime.now() + timedelta(minutes=predicted_eta)).strftime("%I:%M %p")
    return tech["name"], f"{eta_time} (~{predicted_eta} mins, Cluster #{active_zone_count + 1})"


# ---------------------------------------------------------
# WEB ROUTES
# ---------------------------------------------------------
@app.route("/")
def dashboard():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM samples ORDER BY id DESC")
    raw_samples = cursor.fetchall()

    cursor.execute("SELECT * FROM home_bookings ORDER BY id DESC")
    bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    samples = []
    ai_alerts_count = 0
    pending_validation_count = 0

    for s in raw_samples:
        s["tracking_ai"] = analyze_sample_ai(s)
        if s["result_value"] is not None:
            s["validation_ai"] = validate_report_ai(
                s["test_type"], s["result_value"], s["prev_value"], s["tech_notes"]
            )
            if not s["report_approved"]:
                pending_validation_count += 1
        else:
            s["validation_ai"] = "Awaiting Lab Result"

        if (
            "On Track" not in s["tracking_ai"]
            or "CRITICAL" in s["validation_ai"]
            or "DELTA" in s["validation_ai"]
            or "MISROUTED" in s["tracking_ai"]
        ):
            ai_alerts_count += 1
        samples.append(s)

    stats = {
        "total_samples": len(samples),
        "ai_alerts": ai_alerts_count,
        "pending_validation": pending_validation_count,
        "home_collections": len(bookings),
    }
    return render_template("index.html", samples=samples, bookings=bookings, stats=stats)


@app.route("/register-sample", methods=["POST"])
def register_sample():
    patient_name = request.form["patient_name"]
    phone = request.form["phone"]
    test_type = request.form["test_type"]
    current_bench = request.form["current_bench"]
    prev_val = request.form.get("prev_value")
    prev_val = float(prev_val) if prev_val else None

    barcode = f"BC-{uuid.uuid4().hex[:5].upper()}"

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO samples (barcode, patient_name, phone, test_type, current_bench, status, created_at, prev_value)
        VALUES (%s, %s, %s, %s, %s, 'Collected', %s, %s)
        """,
        (barcode, patient_name, phone, test_type, current_bench, datetime.now(), prev_val),
    )
    conn.commit()
    cursor.close()
    conn.close()

    flash(f"Sample registered with Barcode/QR ID {barcode}. AI tracking active.", "success")
    return redirect(url_for("dashboard"))


@app.route("/update-tracking/<int:sample_id>", methods=["POST"])
def update_tracking(sample_id):
    new_status = request.form["status"]
    new_bench = request.form["current_bench"]

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE samples SET status = %s, current_bench = %s WHERE id = %s",
        (new_status, new_bench, sample_id),
    )
    conn.commit()
    cursor.close()
    conn.close()

    flash("Barcode scan logged and AI routing analysis updated.", "success")
    return redirect(url_for("dashboard"))


@app.route("/submit-result", methods=["POST"])
def submit_result():
    sample_id = int(request.form["sample_id"])
    result_value = float(request.form["result_value"])
    tech_notes = request.form["tech_notes"]

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE samples
        SET result_value = %s, tech_notes = %s, status = 'Lab Processing'
        WHERE id = %s
        """,
        (result_value, tech_notes, sample_id),
    )
    conn.commit()
    cursor.close()
    conn.close()

    flash("Lab result saved. AI Report Validator has audited the values.", "success")
    return redirect(url_for("dashboard"))


@app.route("/approve-report/<int:sample_id>", methods=["POST"])
def approve_report(sample_id):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM samples WHERE id = %s", (sample_id,))
    sample = cursor.fetchone()

    if sample and sample["result_value"] is not None:
        cursor.execute(
            """
            UPDATE samples
            SET report_approved = 1, status = 'Reported', notification_sent = 1
            WHERE id = %s
            """,
            (sample_id,),
        )
        conn.commit()
        flash(
            f"Report for {sample['patient_name']} ({sample['barcode']}) approved! Automated report-ready alert sent to {sample['phone']}.",
            "success",
        )
    else:
        flash("Cannot approve report without a valid test result.", "error")

    cursor.close()
    conn.close()
    return redirect(url_for("dashboard"))


@app.route("/book-home-collection", methods=["POST"])
def book_home_collection():
    patient_name = request.form["patient_name"]
    phone = request.form["phone"]
    zone = request.form["zone"]
    address = request.form["address"]
    test_type = request.form["test_type"]

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM home_bookings WHERE zone = %s AND booking_status != 'Collected'",
        (zone,),
    )
    zone_count = cursor.fetchone()[0]

    assigned_tech, predicted_eta = assign_home_collection_ai(zone, zone_count)

    cursor.execute(
        """
        INSERT INTO home_bookings (patient_name, phone, zone, address, test_type, assigned_tech, predicted_eta)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (patient_name, phone, zone, address, test_type, assigned_tech, predicted_eta),
    )
    conn.commit()
    cursor.close()
    conn.close()

    flash(
        f"Booking grouped into {zone} Zone. Assigned to {assigned_tech} with predicted arrival at {predicted_eta}.",
        "success",
    )
    return redirect(url_for("dashboard"))


@app.route("/convert-booking/<int:booking_id>", methods=["POST"])
def convert_booking(booking_id):
    """Converts a completed home visit directly into a tracked barcode sample."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM home_bookings WHERE id = %s", (booking_id,))
    b = cursor.fetchone()

    if b:
        barcode = f"BC-{uuid.uuid4().hex[:5].upper()}"
        cursor.execute(
            "UPDATE home_bookings SET booking_status = 'Collected' WHERE id = %s",
            (booking_id,),
        )
        cursor.execute(
            """
            INSERT INTO samples (barcode, patient_name, phone, test_type, current_bench, status, created_at)
            VALUES (%s, %s, %s, %s, 'In Transit', 'In Transit', %s)
            """,
            (barcode, b["patient_name"], b["phone"], b["test_type"], datetime.now()),
        )
        conn.commit()
        flash(
            f"Home sample collected by {b['assigned_tech']}. Generated Barcode {barcode} for lab transit.",
            "success",
        )

    cursor.close()
    conn.close()
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    serve(app, host="127.0.0.1", port=5000)