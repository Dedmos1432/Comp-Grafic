import pygame
import sys
import math
from math import comb


pygame.init()

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача Б: Безье, B-Spline, Катмулл-Ром")

clock = pygame.time.Clock()

WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
BLUE = (40, 110, 255)
RED = (230, 70, 70)
GRAY = (150, 150, 150)
DARK_GRAY = (80, 80, 80)

RADIUS = 9
STEPS = 40

font = pygame.font.SysFont("arial", 22)
small_font = pygame.font.SysFont("arial", 18)

points = [
    [120, 500],
    [250, 200],
    [420, 450],
    [600, 180],
    [800, 500]
]

mode = "Bezier"
selected = None


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def point_at_mouse(pos):
    for i, p in enumerate(points):
        if dist(pos, p) <= RADIUS + 5:
            return i
    return None


def lerp_points(coeffs, pts):
    x = sum(c * p[0] for c, p in zip(coeffs, pts))
    y = sum(c * p[1] for c, p in zip(coeffs, pts))
    return int(x), int(y)


def bezier_curve(pts):
    if len(pts) < 2:
        return []
    #степень кривой Безье
    n = len(pts) - 1
    curve = []

    for step in range(STEPS * len(pts) + 1):
        t = step / (STEPS * len(pts))
        coeffs = []

        for i in range(n + 1):
            b = comb(n, i) * (t ** i) * ((1 - t) ** (n - i))
            coeffs.append(b)

        curve.append(lerp_points(coeffs, pts))

    return curve


def bspline_curve(pts):
    if len(pts) < 4:
        return []

    curve = []

    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]

        for step in range(STEPS + 1):
            t = step / STEPS
            t2 = t * t
            t3 = t2 * t

            b0 = (-t3 + 3 * t2 - 3 * t + 1) / 6
            b1 = (3 * t3 - 6 * t2 + 4) / 6
            b2 = (-3 * t3 + 3 * t2 + 3 * t + 1) / 6
            b3 = t3 / 6

            curve.append(lerp_points([b0, b1, b2, b3], [p0, p1, p2, p3]))

    return curve


def catmull_rom_curve(pts):
    if len(pts) < 4:
        return []

    curve = []

    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]

        for step in range(STEPS + 1):
            t = step / STEPS
            t2 = t * t
            t3 = t2 * t

            x = 0.5 * (
                2 * p1[0]
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )

            y = 0.5 * (
                2 * p1[1]
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )

            curve.append((int(x), int(y)))

    return curve


def build_curve():
    if mode == "Bezier":
        return bezier_curve(points)

    if mode == "B-Spline":
        return bspline_curve(points)

    if mode == "Catmull-Rom":
        return catmull_rom_curve(points)

    return []


def draw_info():
    text1 = font.render(f"Режим: {mode}", True, BLACK)
    screen.blit(text1, (20, 20))
    if mode != "Bezier" and len(points) < 4:
        warn = small_font.render("Для B-Spline и Катмулл-Ром нужно минимум 4 точки", True, RED)
        screen.blit(warn, (20, 85))


def draw_polygon():
    if len(points) > 1:
        pygame.draw.lines(screen, GRAY, False, points, 2)


def draw_points():
    for i, p in enumerate(points):
        pygame.draw.circle(screen, RED, p, RADIUS)
        pygame.draw.circle(screen, BLACK, p, RADIUS, 2)

        label = small_font.render(f"P{i}", True, BLACK)
        screen.blit(label, (p[0] + 12, p[1] - 12))


def draw_curve(curve):
    if len(curve) > 1:
        pygame.draw.lines(screen, BLUE, False, curve, 4)


running = True

while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                mode = "Bezier"
            elif event.key == pygame.K_2:
                mode = "B-Spline"
            elif event.key == pygame.K_3:
                mode = "Catmull-Rom"

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                selected = point_at_mouse(event.pos)

                if selected is None:
                    points.append([event.pos[0], event.pos[1]])

            elif event.button == 3:
                index = point_at_mouse(event.pos)

                if index is not None:
                    points.pop(index)

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                selected = None

        elif event.type == pygame.MOUSEMOTION:
            if selected is not None:
                points[selected][0] = event.pos[0]
                points[selected][1] = event.pos[1]

    curve = build_curve()

    draw_info()
    draw_polygon()
    draw_curve(curve)
    draw_points()

    pygame.display.flip()
    clock.tick(60)


pygame.quit()
sys.exit()