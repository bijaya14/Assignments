#Create a tuple containing an associate's name, ID and department. Unpack and print the values.
#Try changing one tuple element. Record the error and explain why it occurs.
associate_info = ("Pranab Das", "ID123", "Sales")
name, id, department = associate_info
print(f"Name: {name}, ID: {id}, Department: {department}")

#Convert [1, 2, 2, 3, 4, 4, 5] into a set to remove duplicates.
unique_numbers = set([1, 2, 2, 3, 4, 4, 5])
print("Unique numbers:", unique_numbers)

#Given two sets of employee skills, find union, intersection and difference.
skills_set1 = {"Python", "Java", "SQL", "C++"}
skills_set2 = {"Java", "JavaScript", "HTML", "CSS"}

union_skills = skills_set1.union(skills_set2)
intersection_skills = skills_set1.intersection(skills_set2)
difference_skills = skills_set1.difference(skills_set2)

print("Union of skills:", union_skills)
print("Intersection of skills:", intersection_skills)
print("Difference of skills:", difference_skills)

#Check whether one set is a subset of another.
is_subset = skills_set1.issubset(skills_set2)
print("Is skills_set1 a subset of skills_set2?", is_subset)