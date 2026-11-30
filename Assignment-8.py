#Store associate names and assessment scores in a dictionary.

associates = {
    "Pranab Das": 88,
    "Riya Sen": 92,
    "Rahul Das": 85,
    "Amit Kumar": 90
}
print(associates)

#Write a function to calculate the average score.
def calculate_average(scores):
    total_score = sum(scores)
    average_score = total_score / len(scores)
    return average_score    
# Calculate and print the average score
average = calculate_average(associates.values())
print(f"Average score: {average}")

#Use a loop to display each associate and their score.
for associate, score in associates.items():
    print(f"{associate}: {score}")

#Use filter() to create a list of associates scoring 70 or above.
high_scorers = list(filter(lambda x: x[1] >= 70, associates.items()))
print("Associates scoring 70 or above:")
for associate, score in high_scorers:
    print(f"{associate}: {score}")

#Use map() to create a list of score values increased by 5 bonus points.
bonus_scores = list(map(lambda score: score + 5, associates.values()))

print(bonus_scores)

#Display the highest score and the associate who achieved it.
highest_score = max(associates.values())

for name, score in associates.items():
    if score == highest_score:
        print("Associate:", name)
        print("Highest Score:", highest_score)