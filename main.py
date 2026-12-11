
import os
import sys
import time
import math
import random
import shutil

GREEN = [22, 28, 34, 40, 46, 82]
GOLD = 220
RED = 196
BLUE = 39
PINK = 213
CYAN = 51
WHITE = 255

def color(code):
    return f"\033[38;5;{code}m"

def main():
    width, height = shutil.get_terminal_size((100, 40))
    width = min(width, 110)
    height = min(height, 48)

    cx = width // 2
    top = 3
    tree_h = height - 13
    radius = min(14, width // 4)

    # Create a dense 3D particle tree
    particles = []
    for _ in range(3800):
        t = random.random()
        angle = random.uniform(0, math.tau)
        r = (1 - t) * radius * random.uniform(0.65, 1)
        particles.append((t, angle, r))

    # Spiral garlands
    garlands = []
    for i in range(500):
        t = i / 500
        garlands.append((t, t * math.tau * 5))

    # Ornaments distributed across the tree
    ornaments = []
    for _ in range(65):
        t = random.uniform(0.12, 0.92)
        angle = random.uniform(-1.5, 1.5)
        r = (1 - t) * radius * 0.92
        ornaments.append((t, angle, r, random.choice(
            [RED, GOLD, BLUE, PINK, CYAN]
        )))

    snow = [
        [random.randrange(width), random.randrange(height)]
        for _ in range(width * 2 // 3)
    ]

    frame = 0
    sys.stdout.write("\033[2J\033[?25l")

    try:
        while True:
            screen = [[" " for _ in range(width)]
                      for _ in range(height)]
            colors = [[0 for _ in range(width)]
                      for _ in range(height)]

            def put(x, y, char, shade):
                x, y = int(x), int(y)
                if 0 <= x < width and 0 <= y < height:
                    screen[y][x] = char
                    colors[y][x] = shade

            rotation = frame * 0.025

            # Star
            put(cx, 1, "★", GOLD)
            put(cx - 1, 2, "✦", GOLD)
            put(cx + 1, 2, "✦", GOLD)

            # Tree particle cloud
            for t, angle, r in particles:
                a = angle + rotation
                x = cx + r * math.cos(a)
                y = top + t * tree_h + r * math.sin(a) * 0.22

                depth = math.sin(a)
                shade = random.choice(GREEN)

                if depth > 0.55:
                    shade = random.choice([22, 28, 34])
                elif depth < -0.55:
                    shade = random.choice([34, 40, 46, 82])

                glyph = random.choice([".", ":", "*", "░", "▒"])
                put(x, y, glyph, shade)

            # Spiral garlands
            for t, angle in garlands:
                a = angle + rotation
                r = (1 - t) * radius * 0.98
                x = cx + r * math.cos(a)
                y = top + t * tree_h + r * math.sin(a) * 0.22

                shade = RED if int(t * 30) % 2 == 0 else GOLD
                put(x, y, "~", shade)

            # Colorful ornaments
            for t, angle, r, shade in ornaments:
                a = angle + rotation
                x = cx + r * math.cos(a)
                y = top + t * tree_h + r * math.sin(a) * 0.22

                # Twinkling effect
                if random.random() > 0.08:
                    put(x, y, "●", shade)
                    put(x + 1, y, "·", GOLD)

            # Snow-covered circular base
            base_y = top + tree_h + 1
            for i in range(180):
                a = random.random() * math.tau
                r = random.random() * radius * 1.55
                x = cx + r * math.cos(a)
                y = base_y + r * math.sin(a) * 0.17
                put(x, y, random.choice(["_", ".", "░", "·"]), WHITE)

            # Tree trunk
            for y in range(base_y - 1, base_y + 2):
                put(cx - 1, y, "█", 94)
                put(cx, y, "█", 130)

            # Christmas presents
            gifts = [
                (-13, 5, RED),
                (-8, 4, 46),
                (-2, 5, GOLD),
                (5, 4, BLUE),
                (11, 5, RED)
            ]

            for offset, size, shade in gifts:
                x = cx + offset
                y = base_y + 2

                for row in range(size):
                    put(x, y + row, "[", shade)
                    for col in range(3):
                        put(x + col + 1, y + row, "█", shade)
                    put(x + 4, y + row, "]", shade)

                put(x + 2, y - 1, "✦", GOLD)

            # Falling snow
            for flake in snow:
                x, y = flake
                put(x, y, random.choice([".", "·", "*"]), WHITE)
                flake[1] += 1
                if flake[1] >= height:
                    flake[0] = random.randrange(width)
                    flake[1] = 0

            # Render the frame
            output = ["\033[H"]

            for y in range(height):
                current = None
                line = ""

                for x in range(width):
                    shade = colors[y][x]

                    if shade != current:
                        line += color(shade) if shade else "\033[0m"
                        current = shade

                    line += screen[y][x]

                output.append(line + "\033[0m")

            output.append(
                "\n\033[38;5;220m"
                "             MERRY CHRISTMAS  ✦  "
                "\033[0m"
            )

            sys.stdout.write("\n".join(output))
            sys.stdout.flush()

            frame += 1
            time.sleep(0.09)

    except KeyboardInterrupt:
        pass

    finally:
        sys.stdout.write("\033[0m\033[?25h\n")
        print("Merry Christmas!")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
