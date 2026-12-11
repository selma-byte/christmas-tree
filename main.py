
import os
import sys
import time
import random
import shutil
import ctypes

# Enable ANSI colors on Windows
if os.name == "nt":
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass

GREEN = "\033[32m"
BRIGHT_GREEN = "\033[92m"
DARK_GREEN = "\033[38;5;22m"
GOLD = "\033[93m"
RED = "\033[91m"
BLUE = "\033[94m"
PINK = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
RESET = "\033[0m"

COLORS = [RED, GOLD, BLUE, PINK, CYAN, WHITE]

def create_tree():
    width, height = shutil.get_terminal_size((80, 30))
    width = min(width, 100)
    height = max(height, 25)

    center = width // 2
    top = 2
    bottom = height - 8
    tree_height = bottom - top
    max_width = min(23, int(tree_height * 0.75))

    ornaments = []
    for y in range(top + 2, bottom - 1):
        half = int((y - top) * max_width / tree_height)
        for _ in range(2):
            x = random.randint(max(0, center-half+1),
                               min(width-1, center+half-1))
            ornaments.append((x, y))

    snow = [
        [random.randint(0, width-1),
         random.randint(0, height-1)]
        for _ in range(width // 2)
    ]

    return width, height, center, top, bottom, max_width, ornaments, snow


def draw_frame(frame, settings):
    width, height, center, top, bottom, max_width, ornaments, snow = settings

    canvas = [[" " for _ in range(width)] for _ in range(height)]
    colors = [[RESET for _ in range(width)] for _ in range(height)]

    def put(x, y, char, color):
        if 0 <= x < width and 0 <= y < height:
            canvas[y][x] = char
            colors[y][x] = color

    # Star
    put(center, 0, "★", GOLD)
    put(center-1, 1, "✦", GOLD)
    put(center+1, 1, "✦", GOLD)

    # Christmas tree
    for y in range(top, bottom):
        half = int((y-top) * max_width / (bottom-top))
        for x in range(center-half, center+half+1):
            if x < 0 or x >= width:
                continue

            if x in (center-half, center+half):
                put(x, y, "▲", BRIGHT_GREEN)
            elif random.random() < 0.78:
                color = random.choice([GREEN, DARK_GREEN, BRIGHT_GREEN])
                put(x, y, random.choice(["*", "♣", "▲"]), color)

    # Garland
    for y in range(top+4, bottom-1, 4):
        half = int((y-top) * max_width / (bottom-top))
        for x in range(center-half+1, center+half):
            if (x + y) % 2 == 0:
                put(x, y, "~", GOLD)

    # Colorful ornaments
    for x, y in ornaments:
        put(x, y, random.choice(["●", "◆", "o"]), random.choice(COLORS))

    # Trunk
    for y in range(bottom, bottom+3):
        put(center, y, "█", GOLD)
        put(center-1, y, "█", GOLD)

    # Gifts
    gift_y = bottom + 3
    gifts = [
        (-10, "▣", RED),
        (-5, "▣", BLUE),
        (4, "▣", PINK),
        (9, "▣", GOLD)
    ]

    for offset, char, color in gifts:
        x = center + offset
        put(x, gift_y, char, color)
        put(x, gift_y+1, "═", color)

    # Falling snow
    for flake in snow:
        x, y = flake
        put(x, y, random.choice([".", "*", "·"]), WHITE)
        flake[1] += 1
        if flake[1] >= height:
            flake[0] = random.randint(0, width-1)
            flake[1] = 0

    # Display
    lines = []
    for y in range(height):
        line = ""
        current_color = RESET
        for x in range(width):
            if colors[y][x] != current_color:
                current_color = colors[y][x]
                line += current_color
            line += canvas[y][x]
        line += RESET
        lines.append(line)

    sys.stdout.write("\033[H" + "\n".join(lines))
    sys.stdout.flush()


def main():
    settings = create_tree()
    sys.stdout.write("\033[2J\033[?25l")
    frame = 0

    try:
        while True:
            draw_frame(frame, settings)
            frame += 1
            time.sleep(0.12)

    except KeyboardInterrupt:
        pass

    finally:
        sys.stdout.write("\033[0m\033[?25h\n")
        print("Merry Christmas! 🎄")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
