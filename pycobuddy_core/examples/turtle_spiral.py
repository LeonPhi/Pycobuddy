# A colourful spiral. Change the numbers to make your own picture!
import turtle

screen = turtle.Screen()
screen.bgcolor("black")
pen = turtle.Turtle()
pen.speed(0)
colors = ["red", "orange", "yellow", "green", "cyan", "purple"]
for step in range(120):
    pen.color(colors[step % len(colors)])
    pen.forward(step * 2)
    pen.left(59)

turtle.done()
