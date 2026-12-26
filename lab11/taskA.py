import pygame
import sys
import math


pygame.init()


WIDTH = 1000
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача А: Кубическая кривая Безье по 4 точкам")

clock = pygame.time.Clock()


WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
BLUE = (40, 110, 255)
RED = (230, 70, 70)
GRAY = (150, 150, 150)
DARK_GRAY = (80, 80, 80)


POINT_RADIUS = 10
CURVE_STEPS = 100


font = pygame.font.SysFont("arial", 22)
small_font = pygame.font.SysFont("arial", 18)


control_points = [
    [150, 500],
    [300, 150],
    [700, 150],
    [850, 500]
]


selected_point = None


def distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def bezier_point(p0, p1, p2, p3, t):
    one_minus_t = 1 - t
    #полиномы Бернштейна
    b0 = one_minus_t ** 3
    b1 = 3 * t * one_minus_t ** 2
    b2 = 3 * t ** 2 * one_minus_t
    b3 = t ** 3

    x = (
        b0 * p0[0]
        + b1 * p1[0]
        + b2 * p2[0]
        + b3 * p3[0]
    )

    y = (
        b0 * p0[1]
        + b1 * p1[1]
        + b2 * p2[1]
        + b3 * p3[1]
    )

    return int(x), int(y)


def build_bezier_curve(points):
    curve_points = []

    p0 = points[0]
    p1 = points[1]
    p2 = points[2]
    p3 = points[3]

    for i in range(CURVE_STEPS + 1):
        t = i / CURVE_STEPS
        point = bezier_point(p0, p1, p2, p3, t)
        curve_points.append(point)

    return curve_points
def draw_control_polygon(points):
    for i in range(len(points) - 1):
        pygame.draw.line(
            screen,
            GRAY,
            points[i],
            points[i + 1],
            2
        )
def draw_control_points(points):
    for i, point in enumerate(points):
        x, y = point

        pygame.draw.circle(screen, RED, (x, y), POINT_RADIUS)
        pygame.draw.circle(screen, BLACK, (x, y), POINT_RADIUS, 2)

        label = small_font.render(f"P{i}", True, BLACK)
        screen.blit(label, (x + 12, y - 12))


def draw_curve(curve_points):
    if len(curve_points) > 1:
        pygame.draw.lines(
            screen,
            BLUE,
            False,
            curve_points,
            4
        )


def find_selected_point(mouse_pos):
    mouse_x, mouse_y = mouse_pos

    for i, point in enumerate(control_points):
        x, y = point

        if distance(mouse_x, mouse_y, x, y) <= POINT_RADIUS + 5:
            return i

    return None


running = True

while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                selected_point = find_selected_point(event.pos)

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                selected_point = None

        elif event.type == pygame.MOUSEMOTION:
            if selected_point is not None:
                mouse_x, mouse_y = event.pos

                control_points[selected_point][0] = mouse_x
                control_points[selected_point][1] = mouse_y

    curve_points = build_bezier_curve(control_points)

    draw_control_polygon(control_points)
    draw_curve(curve_points)
    draw_control_points(control_points)

    pygame.display.flip()
    clock.tick(60)


pygame.quit()
sys.exit()