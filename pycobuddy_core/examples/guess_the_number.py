# A guessing game. The program asks questions and you type the answers.
import random

secret = random.randint(1, 10)
print("I am thinking of a number from 1 to 10.")
guess = int(input("Your guess? "))
if guess == secret:
    print("You got it!")
else:
    print("Not this time. It was", secret)
