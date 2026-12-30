import turtle

screen = turtle.Screen()
# screen.tracer(0)

pen = turtle.Turtle(visible=False)
pen.pensize(3)

dinding = [(-90, -190), (90, -190), (90, -10), (-90, -10)]
atap = [(-120, -10), (120, -10), (0, 100)]
pintu = [(18, -190), (62, -190), (62, -110), (18, -110)]

for bentuk in (dinding, atap, pintu):
    pen.penup()
    pen.goto(bentuk[0])
    pen.pendown()
    for titik in bentuk[1:]:
        pen.goto(titik)
    pen.goto(bentuk[0])

# Jendela berpusat di (-40, -65) dengan jari-jari 26.
pen.penup()
pen.goto(-40, -91)
pen.pendown()
pen.circle(26, steps=360)

screen.update()
screen.mainloop()
