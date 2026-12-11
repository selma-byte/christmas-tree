import sys
import os
import time
import math
import random
import shutil

os.system("")  # enables ANSI colours in the Windows terminal

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ----------------------------- settings -----------------------------
FPS = 20
ROT_SPEED = 0.035      # tree rotation per frame (0 = no rotation)
TIERS = 6              # number of branch layers
TURNS = 5              # how many times the garland wraps the tree
N_ORNAMENTS = 56
N_GIFTS = 6

BLACK = (0, 0, 0)
WHITE = (240, 244, 240)
GOLD = (255, 196, 40)
RED = (225, 40, 40)
BLUE = (40, 120, 250)
PINK = (240, 110, 185)
SILVER = (200, 210, 225)
GREEN = (40, 160, 60)
PURPLE = (150, 70, 200)

# animation timeline (in frames)
T_TREE = 0        # tree grows from the top down
T_GARLAND = 25    # garland winds around
T_GIFTS = 50      # gifts drop in
T_ORN = 85        # ornaments pop onto the branches


# ----------------------------- helpers ------------------------------
def hnoise(a, b):
    """Deterministic pseudo-random number 0..1 from two ints."""
    n = (a * 374761393 + b * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def mul(c, k):
    return (min(255, max(0, int(c[0] * k))),
            min(255, max(0, int(c[1] * k))),
            min(255, max(0, int(c[2] * k))))


def mix(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


def inside(poly, x, y):
    """Point in polygon (ray casting)."""
    ok = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            ok = not ok
        j = i
    return ok


# ------------------------------- main -------------------------------
def main():
    term = shutil.get_terminal_size((100, 40))
    W = min(term.columns - 1, 120)
    H = min((term.lines - 2) * 2, 130)
    H -= H % 2

    # layout (everything scales with the terminal size)
    cx = W // 2
    top = int(H * 0.14)
    bottom = int(H * 0.74)
    th = bottom - top
    R = min(int(th * 0.44), int((W / 2 - 2) / 1.4))
    base_y = bottom + int(H * 0.07)
    prx = int(R * 1.35)
    pry = max(4, int(R * 0.30))

    rng = random.Random(7)
    px = [[BLACK] * W for _ in range(H)]

    def put(x, y, c):
        x = int(x)
        y = int(y)
        if 0 <= x < W and 0 <= y < H:
            px[y][x] = c

    def add(x, y, c, a):
        x = int(x)
        y = int(y)
        if 0 <= x < W and 0 <= y < H:
            o = px[y][x]
            px[y][x] = (min(255, int(o[0] + c[0] * a)),
                        min(255, int(o[1] + c[1] * a)),
                        min(255, int(o[2] + c[2] * a)))

    # ----------------------- scene data -----------------------
    palette = [GOLD, RED, BLUE, PINK, SILVER, RED, GOLD]
    ornaments = []
    heights = [0.12 + 0.80 * (k + 0.5) / N_ORNAMENTS for k in range(N_ORNAMENTS)]
    rng.shuffle(heights)                           # evenly spread, random order
    for i in range(N_ORNAMENTS):
        a = i * 2.399963                           # golden angle around the tree
        ornaments.append((heights[i], a, palette[i % len(palette)], i))

    gift_cols = [(RED, GOLD), (BLUE, SILVER), (GREEN, GOLD),
                 (PURPLE, GOLD), (GOLD, RED), (BLUE, GOLD)]
    gifts = []
    for i in range(N_GIFTS):
        body, ribbon = gift_cols[i % len(gift_cols)]
        gifts.append({
            "phi": i * 2 * math.pi / N_GIFTS + 0.4,
            "w": R * (0.30 + 0.07 * (i % 3)),
            "h": R * (0.27 + 0.09 * ((i + 1) % 3)),
            "body": body,
            "ribbon": ribbon,
            "start": T_GIFTS + i * 6,
        })

    snow = [[rng.uniform(0, W), rng.uniform(0, H),
             rng.uniform(0.35, 1.1), rng.uniform(0, 6.28)]
            for _ in range(max(30, W * 3 // 4))]

    # ----------------------- drawing parts -----------------------
    def draw_snow(frame):
        for f in snow:
            f[1] += f[2]
            f[0] += math.sin(frame * 0.06 + f[3]) * 0.25
            if f[1] >= H:
                f[1] = 0
                f[0] = rng.uniform(0, W)
            b = 120 + int(135 * f[2] / 1.1)
            put(f[0] % W, f[1], (b, b, b))

    def draw_platform(rot):
        for y in range(base_y - pry, base_y + pry + 5):
            for x in range(cx - prx - 1, cx + prx + 2):
                dx = (x - cx) / prx
                dy = (y - base_y) / pry
                if dx * dx + dy * dy <= 1:
                    phi = math.atan2(dy, dx) + rot
                    rr = math.sqrt(dx * dx + dy * dy)
                    n = hnoise(int(phi * 18), int(rr * 14))
                    lit = 0.78 + 0.22 * (dy * 0.5 + 0.5)
                    base = mix((150, 168, 185), (245, 248, 252), n)
                    put(x, y, mul(base, lit))
                else:
                    dy2 = (y - base_y - 3) / pry
                    if dx * dx + dy2 * dy2 <= 1:
                        put(x, y, (95, 115, 135))

    def draw_trunk():
        for y in range(bottom - 2, base_y + 1):
            for x in range(cx - 3, cx + 4):
                put(x, y, mul((115, 70, 28), 1.1 - 0.12 * abs(x - cx)))

    def draw_tree(frame, rot, g):
        ymax = min(bottom, top + int(g * th))
        for y in range(top, ymax):
            t = (y - top) / th
            cone = 0.06 + 0.94 * t
            u = (t * TIERS) % 1.0
            r = R * cone * (0.78 + 0.22 * u)
            if r < 1:
                r = 1
            ir = int(r)
            for x in range(cx - ir - 1, cx + ir + 2):
                dx = x - cx
                if abs(dx) > r:
                    continue
                s = max(-1.0, min(1.0, dx / r))
                nz = math.sqrt(1 - s * s)
                ang = math.asin(s) + rot           # angle around the tree
                lam = max(0.0, -0.55 * s + 0.8 * nz)
                uc = int(ang * 16)
                n = hnoise(uc, y)
                n2 = hnoise(int(ang * 5) + 7, y // 2)

                shade = (0.30 + 0.75 * lam) * (0.65 + 0.5 * n) * (0.62 + 0.45 * u)
                if n2 > 0.7:
                    shade *= 1.25
                c = mul((30, 140, 48), shade)

                if r - abs(dx) < 1.5 and n > 0.35:      # needle tips on the edge
                    c = mul((50, 175, 70), 0.8 + 0.4 * n)

                lh = hnoise(uc // 2 + 31, y // 2 + 17)  # tiny fairy lights
                if lh > 0.985:
                    phase = int(lh * 1000) % 4
                    c = (255, 230, 140) if (frame // 5) % 4 == phase else (200, 150, 40)
                put(x, y, c)

    def draw_garland(rot, gt):
        steps = 900
        n = int(steps * min(1.0, gt))
        for i in range(n):
            s = i / steps
            t = 0.07 + 0.88 * s
            ang = s * TURNS * 2 * math.pi + rot + 0.6
            z = math.cos(ang)
            if z < 0:                       # hidden behind the tree
                continue
            r = R * (0.06 + 0.94 * t) * 0.92
            x = cx + r * math.sin(ang)
            y = top + t * th
            col = GOLD if (i // 6) % 3 == 0 else RED
            col = mul(col, 0.55 + 0.45 * z)
            put(x, y, col)
            put(x, y + 1, mul(col, 0.8))

    def sphere(x, y, rad, col, z):
        xi = int(round(x))
        yi = int(round(y))
        ir = int(math.ceil(rad))
        depth = 0.65 + 0.35 * max(0.0, z)
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if math.hypot(dx, dy) > rad:
                    continue
                nx = dx / rad
                ny = dy / rad
                nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
                lam = max(0.0, -0.45 * nx - 0.55 * ny + 0.7 * nz)
                c = mul(col, (0.30 + 0.85 * lam) * depth)
                if lam > 0.93:
                    c = mix(c, (255, 255, 255), 0.7)
                put(xi + dx, yi + dy, c)
        put(xi, yi - ir - 1, GOLD)          # little cap on top

    def draw_ornaments(frame, rot):
        items = []
        for t, a, col, i in ornaments:
            p = (frame - (T_ORN + i * 2)) / 8
            if p <= 0:
                continue
            sc = min(1.0, p) * (1 + 0.25 * math.sin(min(p, 1.0) * math.pi))  # pop
            ang = a + rot
            z = math.cos(ang)
            if z < -0.2:
                continue
            r = R * (0.06 + 0.94 * t) * 0.9
            x = cx + r * math.sin(ang)
            y = top + t * th + 2
            rad = max(2.0, R * 0.15 * (0.6 + 0.5 * t)) * sc
            items.append((z, x, y, rad, col))
        items.sort(key=lambda it: it[0])
        for z, x, y, rad, col in items:
            sphere(x, y, rad, col, z)

    ring = prx * 0.68
    ydepth = pry * 0.62

    def gift_info(gf, rot):
        phi = gf["phi"] + rot
        return math.cos(phi), phi

    def draw_gift(gf, rot, frame):
        p = (frame - gf["start"]) / 10
        if p <= 0:
            return
        z, phi = gift_info(gf, rot)
        gx = cx + ring * math.sin(phi)
        gy = base_y + ydepth * z
        drop = 0 if p >= 1 else (1 - p) ** 2 * H * 0.35
        scale = 0.85 + 0.15 * z
        dep = 0.7 + 0.3 * max(0.0, z)
        w = max(5, int(gf["w"] * scale))
        h = max(5, int(gf["h"] * scale))
        x0 = int(gx - w / 2)
        y0 = int(gy - drop - h)
        body, ribbon = gf["body"], gf["ribbon"]
        rb = mul(ribbon, dep)
        rx = x0 + w // 2

        for yy in range(y0, y0 + h):
            for xx in range(x0, x0 + w):
                f = (xx - x0) / w
                put(xx, yy, mul(body, (1.1 - 0.35 * f) * dep))
        for yy in (y0 - 2, y0 - 1):                       # lid
            for xx in range(x0 - 1, x0 + w + 1):
                put(xx, yy, mul(body, 1.3 * dep))
        for yy in range(y0 - 2, y0 + h):                  # vertical ribbon
            put(rx, yy, rb)
            put(rx + 1, yy, rb)
        for xx in range(x0 - 1, x0 + w + 1):              # horizontal ribbon
            put(xx, y0 + h // 2, rb)
        # bow
        for bx, by in [(rx - 2, y0 - 4), (rx - 1, y0 - 3), (rx + 3, y0 - 4),
                       (rx + 2, y0 - 3), (rx - 3, y0 - 4), (rx + 4, y0 - 4),
                       (rx, y0 - 3), (rx + 1, y0 - 3)]:
            put(bx, by, rb)

    def draw_star(frame, rot, sc):
        if sc <= 0:
            return
        os_ = max(4.0, R * 0.19) * sc
        ins = os_ * 0.45
        sx = cx
        sy = top - os_ + 2
        wf = 0.4 + 0.6 * abs(math.cos(rot * 1.3))     # star spins around
        pts = []
        for i in range(10):
            rr = os_ if i % 2 == 0 else ins
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((sx + math.cos(a) * rr * wf, sy + math.sin(a) * rr))
        pulse = 0.75 + 0.25 * math.sin(frame * 0.2)
        gr = int(os_ * 2.2)
        for dy in range(-gr, gr + 1):
            for dx in range(-gr, gr + 1):
                d = math.hypot(dx, dy)
                if d < gr:
                    add(sx + dx, sy + dy, GOLD, 0.22 * pulse * (1 - d / gr) ** 2)
        for y in range(int(sy - os_) - 1, int(sy + os_) + 2):
            for x in range(int(sx - os_) - 1, int(sx + os_) + 2):
                if inside(pts, x + 0.5, y + 0.5):
                    d = math.hypot(x - sx, y - sy) / os_
                    put(x, y, mix((255, 245, 170), (235, 150, 20), min(1.0, d)))

    # ----------------------- frame composition -----------------------
    def render(frame):
        for row in px:
            row[:] = [BLACK] * W

        rot = frame * ROT_SPEED
        g = (frame - T_TREE) / 30
        gt = (frame - T_GARLAND) / 40

        draw_snow(frame)
        draw_platform(rot)

        back = sorted([gf for gf in gifts if gift_info(gf, rot)[0] < 0],
                      key=lambda gf: gift_info(gf, rot)[0])
        front = sorted([gf for gf in gifts if gift_info(gf, rot)[0] >= 0],
                       key=lambda gf: gift_info(gf, rot)[0])

        for gf in back:
            draw_gift(gf, rot, frame)

        draw_trunk()
        draw_tree(frame, rot, min(1.0, max(0.0, g)))
        if gt > 0:
            draw_garland(rot, gt)
        draw_ornaments(frame, rot)

        for gf in front:
            draw_gift(gf, rot, frame)

        draw_star(frame, rot, min(1.0, frame / 10))

        # two pixels per character: "▀" = top pixel (fg) + bottom pixel (bg)
        out = ["\033[H"]
        last = None
        for y in range(0, H, 2):
            up = px[y]
            lo = px[y + 1]
            for x in range(W):
                u = up[x]
                l = lo[x]
                key = (u, l)
                blank = (u == BLACK and l == BLACK)
                if key != last:
                    if blank:
                        out.append("\033[48;2;0;0;0m")
                    else:
                        out.append(
                            f"\033[38;2;{u[0]};{u[1]};{u[2]};"
                            f"48;2;{l[0]};{l[1]};{l[2]}m")
                    last = key
                out.append(" " if blank else "\u2580")
            out.append("\033[0m\n")
            last = None
        sys.stdout.write("".join(out))
        sys.stdout.flush()

    sys.stdout.write("\033[2J\033[?25l")
    frame = 0
    try:
        while True:
            t0 = time.perf_counter()
            render(frame)
            frame += 1
            dt = time.perf_counter() - t0
            time.sleep(max(0.0, 1.0 / FPS - dt))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[0m\033[?25h\n")
        print("Merry Christmas!")
        sys.stdout.flush()


if __name__ == "__main__":
    main()