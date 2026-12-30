import math
import turtle


FRAME_MS = 32
PAUSE_MS = 650
LIFT = 180

screen = turtle.Screen()
screen.setup(960, 760)
screen.title("House Construction Animation")
screen.bgcolor("#f3f8fc")
screen.tracer(0)

pen = turtle.Turtle(visible=False)
pen.speed(0)
pen.pensize(3)

caption = turtle.Turtle(visible=False)
caption.penup()
caption.goto(0, 325)
caption.color("#25374a")



# Each object has its own position and a local outline centered at (0, 0).
# Drawing the building first keeps the door and window visible on top of it.
objects = {
    "building": {
        "position": [-330, 40], "target": [0, -100],
        "points": [(-90, -90), (90, -90), (90, 90), (-90, 90)],
        "color": "#aed3f3", "visible": False,
    },
    "roof": {
        "position": [-110, 40], "target": [0, 35],
        "points": [(-120, -45), (120, -45), (0, 65)],
        "color": "#df715d", "visible": False,
    },
    "door": {
        "position": [110, 40], "target": [40, -150],
        "points": [(-22, -40), (22, -40), (22, 40), (-22, 40)], 
        "color": "#a9754d", "visible": False,
    },
    "window1": {
        "position": [200, 40], "target": [-40, -130],
        "points": [(-16, -16), (16, -16), (16, 16), (-16, 16)],
        "color": "#fff2ad", "visible": False,
    },
    "window2": {
        "position": [300, 40], "target": [-40, -45],
        "points": [(26 * math.cos(math.radians(angle)),
                    26 * math.sin(math.radians(angle)))
                   for angle in range(0, 360, 5)],
        "color": "#fff2ad", "visible": False,
    },
}

# Loop
start_positions = {
    name: obj["position"][:]
    for name, obj in objects.items()
}

spawn_order = ["building", "roof", "door", "window1", "window2"]
construction_order = ["building", "roof", "door", "window1", "window2"]


def label(text):
    caption.clear()
    caption.write(text, align="center", font=("Arial", 17, "bold"))
    screen.update()


def redraw():
    pen.clear()
    for obj in objects.values():
        if not obj["visible"]:
            continue
        x, y = obj["position"]
        points = obj["points"]
        pen.penup()
        pen.goto(x + points[0][0], y + points[0][1])
        pen.color("#25374a", obj["color"])
        pen.begin_fill()
        pen.pendown()
        for px, py in points[1:]:
            pen.goto(x + px, y + py)
        pen.goto(x + points[0][0], y + points[0][1])
        
        pen.end_fill()
        
        pen.penup()
        # Mark each vertex and display its current coordinates.
        # for px, py in (points[::18] if obj is objects["window"] else points):
        #     current_x = x + px
        #     current_y = y + py

        #     pen.goto(current_x, current_y)
        #     pen.dot(1)

        #     pen.goto(current_x + 6, current_y + 6)
        #     pen.write(
        #         f"({current_x:.0f}, {current_y:.0f})",
        #         font=("Arial", 9, "normal"),
        #     )
    screen.update()

# Instant placement purpose
# def animate(moves, duration_ms, on_done):
#     for name, target in moves.items():
#         objects[name]["position"] = list(target)

#     redraw()
#     screen.ontimer(on_done, PAUSE_MS)

# Animation
def animate(moves, duration_ms, on_done):
    """Move one or several objects smoothly to their destination positions."""
    starts = {name: objects[name]["position"][:] for name in moves}
    frames = max(1, round(duration_ms / FRAME_MS))

    def tick(frame=0):
        t = frame / frames
        progress = t * t * (3 - 2 * t)
        for name, target in moves.items():
            start = starts[name]
            objects[name]["position"] = [
                start[0] + (target[0] - start[0]) * progress,
                start[1] + (target[1] - start[1]) * progress,
            ]
        redraw()
        if frame < frames:
            screen.ontimer(lambda: tick(frame + 1), FRAME_MS)
        else:
            screen.ontimer(on_done, PAUSE_MS)

    tick()


def spawn(index=0):
    name = spawn_order[index]
    label("Shapes: " + name.capitalize())
    objects[name]["visible"] = True
    redraw()
    if index + 1 < len(spawn_order):
        screen.ontimer(lambda: spawn(index + 1), PAUSE_MS)
    else:
        screen.ontimer(lift_objects, PAUSE_MS)


def lift_objects():
    label("Move all four shapes up")
    moves = {name: [obj["position"][0], obj["position"][1] + LIFT]
             for name, obj in objects.items()}
    animate(moves, 1400, construct)

# Loop
def restart():
    for name, obj in objects.items():
        obj["position"] = start_positions[name][:]
        obj["visible"] = False

    redraw()
    spawn()

def construct(index=0):
    name = construction_order[index]
    label("Construct the house: " + name.capitalize())

    def next_object():
        if index + 1 < len(construction_order):
            construct(index + 1)
        else:
            label("House complete!")
            screen.ontimer(restart, 1500) #loop

    animate({name: objects[name]["target"]}, 1600, next_object)


screen.ontimer(spawn, 500)
screen.mainloop()
