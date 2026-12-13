# Draw a square with the turtle. The window stays open until you close it.
import turtle

pen = turtle.Turtle()
pen.color("blue")
for side in range(4):
    pen.forward(100)
    pen.left(90)

turtle.done()
