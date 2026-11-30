#Create a dictionary for Pranab Das with name, age, department and location.
pranab_info = {
    "name": "Pranab Das",
    "age": 30,
    "department": "Sales",
    "location": "New York"
}

#Add a new key called 'training_status' and update the age.
pranab_info["training_status"] = "Completed"
pranab_info["age"] = 31

#Print all keys, all values and all key-value pairs.
print("Keys:", pranab_info.keys())
print("Values:", pranab_info.values())
print("Key-Value Pairs:", pranab_info.items())

#Create a nested dictionary for three associates and print one associate's name.
associates = {
    "associate1": {
        "name": "Pranab Das",
        "age": 31,
        "department": "Sales",
        "location": "New York"
    },
    "associate2": {
        "name": "John Doe",
        "age": 25,
        "department": "Marketing",
        "location": "Los Angeles"
    },
    "associate3": {
        "name": "Jane Smith",
        "age": 28,
        "department": "IT",
        "location": "Chicago"
    }
}

print("Name of first associate:", associates["associate1"]["name"])

#Given a list of repeated values, create a dictionary showing the frequency of each value.
values_list = [1, 2, 2, 3, 4, 4, 5]
frequency_dict = {}
for value in values_list:
    frequency_dict[value] = frequency_dict.get(value, 0) + 1
print("Frequency of each value:", frequency_dict)