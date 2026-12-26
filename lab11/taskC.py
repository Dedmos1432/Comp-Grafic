import pygame
import sys
import math


pygame.init()

WIDTH, HEIGHT = 1000, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача В: Рациональная B-Spline / NURBS с весами")

clock = pygame.time.Clock()

WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
BLUE = (40, 110, 255)
RED = (230, 70, 70)
GREEN = (40, 180, 90)
GRAY = (150, 150, 150)
DARK_GRAY = (80, 80, 80)
LIGHT_GRAY = (215, 215, 215)

RADIUS = 9
STEPS = 40

SLIDER_X = 220
SLIDER_Y = 660
SLIDER_W = 560
SLIDER_H = 6
MIN_WEIGHT = 0.1
MAX_WEIGHT = 10.0

font = pygame.font.SysFont("arial", 22)
small_font = pygame.font.SysFont("arial", 18)

points = [
    [120, 480],
    [250, 180],
    [420, 450],
    [600, 170],
    [800, 500]
]

weights = [1.0, 1.0, 1.0, 1.0, 1.0]

selected = None
dragging_point = False
dragging_slider = False


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def point_at_mouse(pos):
    for i, p in enumerate(points):
        if dist(pos, p) <= RADIUS + 5:
            return i
    return None


def slider_value_to_x(value):
    k = (value - MIN_WEIGHT) / (MAX_WEIGHT - MIN_WEIGHT)
    return SLIDER_X + int(k * SLIDER_W)


def slider_x_to_value(x):
    x = max(SLIDER_X, min(SLIDER_X + SLIDER_W, x))
    k = (x - SLIDER_X) / SLIDER_W
    return MIN_WEIGHT + k * (MAX_WEIGHT - MIN_WEIGHT)


def mouse_on_slider(pos):
    x, y = pos
    return SLIDER_X <= x <= SLIDER_X + SLIDER_W and SLIDER_Y - 15 <= y <= SLIDER_Y + 15


def rational_bspline_curve(pts, wts):
    if len(pts) < 4:
        return []

    curve = []

    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
        w0, w1, w2, w3 = wts[i], wts[i + 1], wts[i + 2], wts[i + 3]

        for step in range(STEPS + 1):
            t = step / STEPS
            t2 = t * t
            t3 = t2 * t

            b0 = (-t3 + 3 * t2 - 3 * t + 1) / 6
            b1 = (3 * t3 - 6 * t2 + 4) / 6
            b2 = (-3 * t3 + 3 * t2 + 3 * t + 1) / 6
            b3 = t3 / 6

            denominator = b0 * w0 + b1 * w1 + b2 * w2 + b3 * w3

            if denominator == 0:
                continue

            x = (
                b0 * w0 * p0[0]
                + b1 * w1 * p1[0]
                + b2 * w2 * p2[0]
                + b3 * w3 * p3[0]
            ) / denominator

            y = (
                b0 * w0 * p0[1]
                + b1 * w1 * p1[1]
                + b2 * w2 * p2[1]
                + b3 * w3 * p3[1]
            ) / denominator

            curve.append((int(x), int(y)))

    return curve


def draw_info():
    if len(points) < 4:
        warn = small_font.render("Для построения кривой нужно минимум 4 точки", True, RED)
        screen.blit(warn, (20, 85))
def draw_polygon():
    if len(points) > 1:
        pygame.draw.lines(screen, GRAY, False, points, 2)

def draw_curve(curve):
    if len(curve) > 1:
        pygame.draw.lines(screen, BLUE, False, curve, 4)


def draw_points():
    for i, p in enumerate(points):
        color = GREEN if i == selected else RED

        pygame.draw.circle(screen, color, p, RADIUS)
        pygame.draw.circle(screen, BLACK, p, RADIUS, 2)

        label = small_font.render(f"P{i}  w={weights[i]:.1f}", True, BLACK)
        screen.blit(label, (p[0] + 12, p[1] - 12))


def draw_slider():
    pygame.draw.rect(screen, LIGHT_GRAY, (SLIDER_X, SLIDER_Y - 20, SLIDER_W, 40))
    pygame.draw.line(screen, DARK_GRAY, (SLIDER_X, SLIDER_Y), (SLIDER_X + SLIDER_W, SLIDER_Y), SLIDER_H)

    min_text = small_font.render(str(MIN_WEIGHT), True, BLACK)
    max_text = small_font.render(str(MAX_WEIGHT), True, BLACK)
    screen.blit(min_text, (SLIDER_X - 35, SLIDER_Y - 10))
    screen.blit(max_text, (SLIDER_X + SLIDER_W + 10, SLIDER_Y - 10))

    if selected is not None:
        knob_x = slider_value_to_x(weights[selected])
        pygame.draw.circle(screen, BLUE, (knob_x, SLIDER_Y), 12)
        pygame.draw.circle(screen, BLACK, (knob_x, SLIDER_Y), 12, 2)

        text = font.render(f"Вес выбранной точки P{selected}: {weights[selected]:.2f}", True, BLACK)
    else:
        text = font.render("Выбери точку, чтобы менять её вес", True, BLACK)

    screen.blit(text, (SLIDER_X, SLIDER_Y - 55))


running = True

while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if selected is not None and mouse_on_slider(event.pos):
                    dragging_slider = True
                    weights[selected] = slider_x_to_value(event.pos[0])
                else:
                    index = point_at_mouse(event.pos)

                    if index is not None:
                        selected = index
                        dragging_point = True
                    else:
                        points.append([event.pos[0], event.pos[1]])
                        weights.append(1.0)
                        selected = len(points) - 1

            elif event.button == 3:
                index = point_at_mouse(event.pos)

                if index is not None:
                    points.pop(index)
                    weights.pop(index)

                    if selected == index:
                        selected = None
                    elif selected is not None and selected > index:
                        selected -= 1

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                dragging_point = False
                dragging_slider = False

        elif event.type == pygame.MOUSEMOTION:
            if dragging_point and selected is not None:
                points[selected][0] = event.pos[0]
                points[selected][1] = event.pos[1]

            if dragging_slider and selected is not None:
                weights[selected] = slider_x_to_value(event.pos[0])

    curve = rational_bspline_curve(points, weights)

    draw_info()
    draw_polygon()
    draw_curve(curve)
    draw_points()
    draw_slider()

    pygame.display.flip()
    clock.tick(60)


pygame.quit()
sys.exit()