import math
import turtle

screen = turtle.Screen()
screen.title("Rumah - Compound Shape")
# screen.tracer(0)

dinding = ((-90, -190), (90, -190), (90, -10), (-90, -10))
atap = ((-120, -10), (120, -10), (0, 100))
pintu = ((18, -190), (62, -190), (62, -110), (18, -110))
jendela = tuple(
    (-40 + 26 * math.cos(sudut), -65 + 26 * math.sin(sudut))
    for sudut in map(math.radians, range(360))
)

bentuk_rumah = turtle.Shape("compound")
for komponen in (dinding, atap, pintu, jendela):
    bentuk_rumah.addcomponent(komponen, fill="", outline="black")

screen.register_shape("rumah", bentuk_rumah)
rumah = turtle.Turtle(shape="rumah", visible=False)
rumah.penup()
# Menghadap ke atas agar koordinat bentuk sejajar dengan sumbu layar.
rumah.setheading(90)
rumah.shapesize(outline=3)
rumah.showturtle()

screen.update()
screen.mainloop()
