#Print numbers from 1 to 20 using a for loop.
for i in range(1, 21):
    print(i)

#Print all even numbers between 1 and 50.
for i in range(1, 51):
    if i % 2 == 0:
        print(i)   

#Use a while loop to calculate the sum of numbers from 1 to N (ask the user for N)
N = int(input("Enter a number: "))
sum = 0
i = 1
while i <= N:
    sum += i
    i += 1
print("The sum of numbers from 1 to", N, "is:", sum)

#Loop through the string 'Pranab Das' and count the vowels.
string = "Pranab Das"
vowels = "aeiouAEIOU"
count = 0
for char in string:
    if char in vowels:
        count += 1
print("The number of vowels in the string is:", count)

#Use break to stop printing when the loop reaches 7.
for i in range(1, 11):
    if i == 7:
        break
    print(i)

#Use nested loops to print a 5 × 5 multiplication grid.
for i in range(1, 6):
    for j in range(1, 6):
        print(i * j,end=" ")
    print()

#Print this pattern using loops: 1 / 1 2 / 1 2 3 / 1 2 3 4 / 1 2 3 4 5.
for i in range(1, 6):
    for j in range(1, i + 1):
        print(j, end=" ")
    print()

#Find all numbers between 1 and 100 that are divisible by both 3 and 5.
for i in range(1, 100):
    if i % 3 == 0 and i % 5 == 0:
        print(i)

#Challenge: write a program that checks whether a number is prime.
for num in range(2, 1000):
    for i in range(2, num):
        if num % i == 0:
            break
    else:
        print(num, end=" ")