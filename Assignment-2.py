#Use nested loops to print a 5 × 5 multiplication grid.
for i in range(1, 6):
    for j in range(1, 6):
        print(i * j, end=" ")
    print()

#Print this pattern using loops: 1 / 1 2 / 1 2 3 / 1 2 3 4 / 1 2 3 4 5.
for i in range(1, 6):
    for j in range(1, i + 1):
        print(j, end=" ")
    print()

#Find all numbers between 1 and 100 that are divisible by both 3 and 5.
for num in range(1, 100):
    if num % 3 == 0 and num % 5 == 0:
        print(num)

#Challenge: write a program that checks whether a number is prime.
def is_prime(n):
    if n <= 1:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True