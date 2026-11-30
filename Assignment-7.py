#Create a lambda function that returns the cube of a number.
cube = lambda x: x ** 3

print(cube(3))
print(cube(5))
print(cube(2))

#Use map() to convert a list of Celsius temperatures into Fahrenheit.
celsius_temps = [0, 20, 37, 100]
fahrenheit_temps = list(map(lambda c: (c * 9/5) + 32, celsius_temps))
print(fahrenheit_temps)

#Use map() to convert a list of numeric strings into integers.
numeric_strings = ["1", "2", "3", "4", "5"]
integers = list(map(int, numeric_strings))
print(integers)

#Use filter() to select numbers greater than 10 from a list.
numbers = [5, 10, 15, 20, 25]
greater_than_ten = list(filter(lambda x: x > 10, numbers))
print(greater_than_ten)

#Use filter() with lambda to select even numbers greater than 5.
even_greater_than_five = list(filter(lambda x: x > 5 and x % 2 == 0, numbers))
print(even_greater_than_five)