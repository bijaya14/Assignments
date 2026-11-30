#Create a list of 8 associate names including 'Pranab Das'.
associate_names = ["Pranab Das", "Alice Smith", "Bob Johnson", "Charlie Brown", "David Wilson", "Eva Green", "Frank Miller", "Grace Lee"]

#Add two names, remove one name, and print the updated list.
associate_names.append("Hannah Davis")
associate_names.append("Ian Clark")
associate_names.remove("Alice Smith")
print(associate_names)

#Print the first three names, last two names and the list in reverse order.
print("First three names:", associate_names[:3])
print("Last two names:", associate_names[-2:])
print("List in reverse order:", associate_names[::-1])

#Given a list of scores, calculate average, highest and lowest score.
scores = [85, 92, 78, 90, 88, 95, 80, 87]
average_score = sum(scores) / len(scores)
highest_score = max(scores)
lowest_score = min(scores)
print("Average score:", average_score)
print("Highest score:", highest_score)
print("Lowest score:", lowest_score)

#Use enumerate() to print each associate with their index.
for index, name in enumerate(associate_names):
    print(f"Index: {index}, Name: {name}")

#