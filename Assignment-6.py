#Write a function that accepts a number and returns whether it is even or odd.
def check_even_odd(number):
    if number % 2 == 0:
        return "Even"
    else:
        return "Odd"

#Write a function that accepts two numbers and returns the larger number.
def find_larger(num1, num2):
    if num1 > num2:
        return num1
    else:
        return num2

#Write a function that calculates the total price from quantity and unit price.
def calculate_total_price(quantity, unit_price):
    return quantity * unit_price

#Write a function with a default parameter for greeting an associate.
def greet_associate(name="Associate"):
    return f"Hello, {name}!"

#Write a function using *args that returns the sum of all supplied numbers.
def sum_numbers(*args):
    return sum(args)