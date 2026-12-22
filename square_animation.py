"""Six phases: points, lines, fill, translation, rotation, and scaling.

Run this file with Python on a desktop with Tkinter available.
"""

import math
import turtle


SIDE = 100
MOVE_LEFT = 200
PAUSE_MS = 1200
FRAME_MS = 16
BLUE = "dodgerblue"
OUTLINE = "navy"



screen = turtle.Screen()
screen.setup(800, 600)
screen.title("Computer Graphics: Six-Phase Square Animation")
screen.bgcolor("white")
screen.tracer(0)  # Each timer tick draws one complete animation frame.

drawing = turtle.Turtle(visible=False)
drawing.speed(0)
drawing.pensize(5)

caption = turtle.Turtle(visible=False)
caption.penup()
caption.goto(0, 230)
caption.color(OUTLINE)

# Local vertices, ordered clockwise around the square's center.
half = SIDE / 2
vertices = [(-half, half), (half, half),
            (half, -half), (-half, -half)]

def label(text):
    caption.clear()
    caption.write(text, align="center", font=("Arial", 16, "bold"))
    screen.update()

def transformed(cx=0, angle=0, scale=1):
    # Rotate and scale about the square's center, then translate it.
    radians = math.radians(angle)
    cosine, sine = math.cos(radians), math.sin(radians)
    return [(cx + scale * (x * cosine - y * sine),
                scale * (x * sine + y * cosine))
            for x, y in vertices]

def polygon(points, filled=False):
    drawing.penup()
    drawing.goto(points[0])
    drawing.color(OUTLINE, BLUE)
    if filled:
        drawing.begin_fill()
    drawing.pendown()
    for point in points[1:]:
        drawing.goto(point)
    drawing.goto(points[0])
    if filled:
        drawing.end_fill()
    drawing.penup()

def render(cx=0, angle=0, scale=1):
    drawing.clear()
    polygon(transformed(cx, angle, scale), filled=True)
    screen.update()

def animate(duration_ms, draw_frame, on_done):
    frames = max(1, round(duration_ms / FRAME_MS))

    def tick(frame=0):
        progress = frame / frames
        # Smooth acceleration and deceleration at each phase boundary.
        eased = progress * progress * (3 - 2 * progress)
        draw_frame(eased)
        if frame < frames:
            screen.ontimer(lambda: tick(frame + 1), FRAME_MS)
        else:
            screen.ontimer(on_done, PAUSE_MS)

    tick()

def phase_one(index=0):
    if index == 0:
        label("Phase 1: Four corner dots")
    drawing.penup()
    drawing.goto(vertices[index])
    drawing.dot(5)
    screen.update()
    if index < 3:
        screen.ontimer(lambda: phase_one(index + 1), 400)
    else:
        screen.ontimer(phase_two, PAUSE_MS)

def phase_two():
    label("Phase 2: Connect the dots")

    def draw_lines(progress):
        drawing.clear()
        drawing.color(OUTLINE)
        drawing.penup()
        drawing.goto(vertices[0])
        drawing.pendown()
        # Reveal the four edges in sequence, including the closing edge.
        remaining = progress * 4
        for index in range(4):
            start = vertices[index]
            end = vertices[(index + 1) % 4]
            fraction = min(1, max(0, remaining - index))
            drawing.goto(start[0] + (end[0] - start[0]) * fraction,
                            start[1] + (end[1] - start[1]) * fraction)
            if fraction < 1:
                break
        drawing.penup()
        for point in vertices:
            drawing.goto(point)
            drawing.dot(5)
        screen.update()

    animate(2400, draw_lines, phase_three)

def phase_three():
    label("Phase 3: Fill the square blue")

    render()
    screen.ontimer(phase_four, PAUSE_MS)
    # def draw_fill(progress):
    #     drawing.clear()
    #     # Reveal the blue interior from the bottom edge upward.
    #     top = -half + SIDE * progress
    #     if progress > 0:
    #         polygon([(-half, -half), (half, -half),
    #                     (half, top), (-half, top)], filled=True)
    #     polygon(vertices)
    #     screen.update()

    # animate(1000, draw_fill, phase_four)

def phase_four():
    label("Phase 4: Move the square left")
    animate(1500, lambda t: render(cx=-MOVE_LEFT * t), phase_five)

def phase_five():
    label("Phase 5: Rotate 45 degrees clockwise")
    # Negative angles rotate clockwise in Turtle's coordinate system.
    animate(1500, lambda t: render(cx=-MOVE_LEFT, angle=-45 * t),
            phase_six)

def phase_six():
    label("Phase 6: Scale to half the original size")
    animate(1500,
            lambda t: render(cx=-MOVE_LEFT, angle=-45, scale=1 - 0.5 * t),
            finish)

def finish():
    label("Complete: 50 x 50 square | Close the window to exit")

screen.ontimer(phase_one, 500)
screen.mainloop()