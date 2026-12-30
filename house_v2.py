"""Animasi Turtle untuk membangun rumah dalam empat fase."""

import math
import turtle
from dataclasses import dataclass


FRAME_MS = 32
FRAMES = 24
PAUSE_MS = 420
WALL = "#a8d0da"
WINDOW = "#fffac0"
DOOR = "#4b2615"
ROOF = "#8e391f"
INK = "#231813"


def outline(*points):
    """Ubah koordinat gambar desain ke koordinat Turtle."""
    return tuple(((x - 252.5) * 1.3, (200 - y) * 1.3) for x, y in points)


def rectangle(left, top, right, bottom):
    return outline((left, bottom), (right, bottom), (right, top), (left, top))


def center(points):
    return tuple(sum(axis) / len(points) for axis in zip(*points))


def position(points, destination, angle=0):
    """Putar terhadap pusat titik sudut, lalu pindahkan pusatnya."""
    cx, cy = center(points)
    tx, ty = destination
    cosine, sine = math.cos(angle), math.sin(angle)
    return tuple(
        (tx + (x - cx) * cosine - (y - cy) * sine,
         ty + (x - cx) * sine + (y - cy) * cosine)
        for x, y in points
    )


def reflect_y(points):
    return tuple((-x, y) for x, y in points)


@dataclass
class Shape:
    points: tuple
    color: str


class HouseAnimation:
    def __init__(self, screen):
        self.screen = screen
        screen.setup(960, 760)
        screen.title("Animasi Membangun Rumah")
        screen.bgcolor("#f3f8fc")
        screen.tracer(0)

        self.pen = turtle.Turtle(visible=False)
        self.pen.penup()
        self.pen.pensize(2)
        self.caption = turtle.Turtle(visible=False)
        self.caption.penup()
        self.caption.goto(0, 325)
        self.caption.color(INK)

        self.shapes = {}
        self.phases = (
            ("Tembok, jendela, dan pintu", self.build_wall),
            ("Atap bawah", self.build_lower_roof),
            ("Atap atas", self.build_upper_roof),
            ("Atap depan", self.build_front_roofs),
        )
        self.next_phase = 0
        self.steps = None
        screen.onkey(self.start_phase, "space")
        screen.listen()
        self.show_prompt()

    def label(self, message):
        self.caption.clear()
        self.caption.write(message, align="center", font=("Arial", 16, "bold"))
        self.screen.update()

    def show_prompt(self):
        if self.next_phase == len(self.phases):
            self.label("Rumah selesai. Tekan Spasi untuk mengulang.")
            return
        title, _ = self.phases[self.next_phase]
        self.label(f"Tekan Spasi untuk memulai fase {self.next_phase + 1} · {title}")

    def start_phase(self):
        if self.steps is not None:
            return
        if self.next_phase == len(self.phases):
            self.shapes.clear()
            self.next_phase = 0
        _, phase = self.phases[self.next_phase]
        self.steps = phase()
        self.advance()

    def advance(self):
        step = next(self.steps, None)
        if step is None:
            self.next_phase += 1
            if self.next_phase == len(self.phases):
                self.redraw()
            self.steps = None
            self.show_prompt()
            return

        message, targets, rotations = step
        self.label(f"Fase {self.next_phase + 1} · {message}")
        if not targets:
            self.redraw()
            self.screen.ontimer(self.advance, 2 * PAUSE_MS)
            return

        starts = {name: self.shapes[name].points for name in targets}

        def tick(frame=0):
            t = frame / FRAMES
            progress = t * t * (3 - 2 * t)
            for name, target in targets.items():
                start = starts[name]
                if frame == FRAMES:
                    self.shapes[name].points = target
                elif name in rotations:
                    destination = self.interpolate(center(start), center(target), progress)
                    self.shapes[name].points = position(
                        start, destination, rotations[name] * progress
                    )
                else:
                    self.shapes[name].points = tuple(
                        self.interpolate(a, b, progress) for a, b in zip(start, target)
                    )
            self.redraw()
            if frame < FRAMES:
                self.screen.ontimer(lambda: tick(frame + 1), FRAME_MS)
            else:
                self.screen.ontimer(self.advance, PAUSE_MS)

        tick()

    @staticmethod
    def interpolate(a, b, progress):
        return tuple(start + (end - start) * progress for start, end in zip(a, b))

    def redraw(self):
        self.pen.clear()
        show_outlines = self.next_phase < len(self.phases)
        for shape in self.shapes.values():
            self.pen.goto(shape.points[0])
            self.pen.color(INK, shape.color)
            self.pen.begin_fill()
            if show_outlines:
                self.pen.pendown()
            for point in shape.points[1:]:
                self.pen.goto(point)
            self.pen.goto(shape.points[0])
            self.pen.end_fill()
            self.pen.penup()
        self.screen.update()

    def build_wall(self):
        targets = {
            "wall": rectangle(73, 171, 432, 359),
            "upper_left": rectangle(132, 174, 163, 205),
            "lower_left": rectangle(132, 292, 163, 323),
            "door": rectangle(226, 278, 279, 359),
        }
        square = ((-40, -40), (40, -40), (40, 40), (-40, 40))
        for name, x, color in zip(targets, (-210, -70, 70, 210), (WALL, WINDOW, WINDOW, DOOR)):
            self.shapes[name] = Shape(position(square, (x, 125)), color)
        yield "Buat empat persegi berukuran sama", {}, {}
        yield "Ubah ukuran dan pasang tembok", {"wall": targets["wall"]}, {}
        yield "Ubah ukuran dan pasang jendela kiri serta pintu", {
            name: targets[name] for name in ("upper_left", "lower_left", "door")
        }, {}

        copies = {}
        for left, right in (("upper_left", "upper_right"), ("lower_left", "lower_right")):
            self.shapes[right] = Shape(targets[left], WINDOW)
            copies[right] = reflect_y(targets[left])
        yield "Refleksikan kedua jendela terhadap sumbu Y", copies, {}

    def build_lower_roof(self):
        left = outline((47, 269), (73, 269), (73, 225))
        middle = rectangle(73, 225, 432, 269)
        triangle = position(left, (-335, 205))
        self.shapes["lower_roof_left"] = Shape(triangle, ROOF)
        self.shapes["lower_roof_middle"] = Shape(position(middle, (0, 205)), ROOF)
        yield "Buat segitiga siku-siku dan persegi panjang", {}, {}

        self.shapes["lower_roof_right"] = Shape(triangle, ROOF)
        yield "Refleksikan salinan segitiga terhadap sumbu Y", {
            "lower_roof_right": reflect_y(triangle),
        }, {}

        yield "Gabungkan ketiga bagian atap bawah", {
            "lower_roof_left": left,
            "lower_roof_middle": middle,
            "lower_roof_right": reflect_y(left),
        }, {}

    def build_upper_roof(self):
        outer_left, bottom_left, bottom_right = outline((35, 171), (144, 171), (361, 171))
        left_x, bottom_y = bottom_left
        right_x, _ = bottom_right
        leg = left_x - outer_left[0]
        roof_top = bottom_y + leg
        half_base = leg / math.sqrt(2)
        triangle = ((0, half_base), (-half_base, 0), (half_base, 0))
        angle = 3 * math.pi / 4

        left = (bottom_left, (left_x, roof_top), outer_left)
        targets = {
            "upper_roof_left": left,
            "upper_roof_middle": (
                bottom_left, bottom_right, (right_x, roof_top), (left_x, roof_top)
            ),
            "upper_roof_right": reflect_y(left),
        }
        rise = 112
        staged = {
            name: tuple((x, y + rise) for x, y in points)
            for name, points in targets.items()
        }
        staging = center(staged["upper_roof_left"])
        left_start = position(triangle, staging)
        self.shapes["upper_roof_left"] = Shape(left_start, ROOF)
        yield "Buat segitiga siku-siku dengan sisi terpanjang di bawah", {}, {}

        right_start = reflect_y(left_start)
        # Alas mendatar membuat salinan terlihat sama saat masih bertumpuk.
        self.shapes["upper_roof_right"] = Shape(position(right_start, staging), ROOF)
        yield "Refleksikan salinan segitiga terhadap sumbu Y", {
            "upper_roof_right": right_start,
        }, {}

        yield "Putar kedua segitiga 135° ke arah berlawanan", {
            "upper_roof_left": staged["upper_roof_left"],
            "upper_roof_right": staged["upper_roof_right"],
        }, {"upper_roof_left": -angle, "upper_roof_right": angle}

        self.shapes["upper_roof_middle"] = Shape(staged["upper_roof_middle"], ROOF)
        yield "Tambahkan persegi panjang", {}, {}
        yield "Turunkan ketiga bagian ke posisi atap atas", targets, {}

    def build_front_roofs(self):
        fascia = outline((81.5, 182.5), (147.5, 116.5), (213.5, 182.5),
                         (203.5, 192.5), (147.5, 136.5), (91.5, 192.5))
        gable = outline((113, 171), (182, 171), (147.5, 136.5))
        rise = 152
        self.shapes["gable_left"] = Shape(tuple((x, y + rise) for x, y in gable), WALL)
        self.shapes["fascia_left"] = Shape(tuple((x, y + rise) for x, y in fascia), ROOF)
        yield "Buat poligon dan segitiga untuk atap depan", {}, {}
        yield "Pasang atap depan kiri", {"gable_left": gable, "fascia_left": fascia}, {}

        self.shapes["gable_right"] = Shape(gable, WALL)
        self.shapes["fascia_right"] = Shape(fascia, ROOF)
        yield "Refleksikan atap depan terhadap sumbu Y", {
            "gable_right": reflect_y(gable),
            "fascia_right": reflect_y(fascia),
        }, {}


def main():
    screen = turtle.Screen()
    HouseAnimation(screen)
    screen.mainloop()


if __name__ == "__main__":
    main()
