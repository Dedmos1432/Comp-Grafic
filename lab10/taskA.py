import pygame
import math
import sys

pygame.init()

WIDTH = 900
HEIGHT = 650

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Morphing: круг в квадрат через 4 опорные точки")

clock = pygame.time.Clock()

BACKGROUND_START = (15, 18, 30)
BACKGROUND_END = (30, 15, 20)
CIRCLE_COLOR = (70, 150, 255)
SQUARE_COLOR = (255, 90, 90)
POINT_COLOR = (255, 230, 80)
LINE_COLOR = (220, 220, 220)
TEXT_COLOR = (240, 240, 240)

font = pygame.font.SysFont("arial", 22)
small_font = pygame.font.SysFont("arial", 16)

CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2 + 20

RADIUS = 150
SQUARE_SIZE = 300
HALF = SQUARE_SIZE // 2


def lerp(a, b, t):
    return (1 - t) * a + t * b


def lerp_point(p0, p1, t):
    x = lerp(p0[0], p1[0], t)
    y = lerp(p0[1], p1[1], t)
    return (x, y)


def lerp_color(c0, c1, t):
    r = int(lerp(c0[0], c1[0], t))
    g = int(lerp(c0[1], c1[1], t))
    b = int(lerp(c0[2], c1[2], t))
    return (r, g, b)


def circle_point(angle_degrees):
    angle = math.radians(angle_degrees)

    x = CENTER_X + RADIUS * math.cos(angle)
    y = CENTER_Y + RADIUS * math.sin(angle)

    return (x, y)


circle_control_points = [
    circle_point(225),  # верхне-левая диагональная точка круга
    circle_point(315),  # верхне-правая диагональная точка круга
    circle_point(45),   # нижне-правая диагональная точка круга
    circle_point(135)   # нижне-левая диагональная точка круга
]

square_control_points = [
    (CENTER_X - HALF, CENTER_Y - HALF),  # верхний левый угол квадрата
    (CENTER_X + HALF, CENTER_Y - HALF),  # верхний правый угол квадрата
    (CENTER_X + HALF, CENTER_Y + HALF),  # нижний правый угол квадрата
    (CENTER_X - HALF, CENTER_Y + HALF)   # нижний левый угол квадрата
]


def build_circle_contour(points_per_side):
    contour = []

    angle_segments = [
        (225, 315),
        (315, 405),
        (45, 135),
        (135, 225)
    ]

    for start_angle, end_angle in angle_segments:
        for i in range(points_per_side):
            local_t = i / points_per_side
            angle = lerp(start_angle, end_angle, local_t)
            point = circle_point(angle)
            contour.append(point)

    return contour


def build_square_contour(points_per_side):
    contour = []

    p1 = square_control_points[0]
    p2 = square_control_points[1]
    p3 = square_control_points[2]
    p4 = square_control_points[3]

    square_segments = [
        (p1, p2),
        (p2, p3),
        (p3, p4),
        (p4, p1)
    ]

    for start_point, end_point in square_segments:
        for i in range(points_per_side):
            local_t = i / points_per_side
            point = lerp_point(start_point, end_point, local_t)
            contour.append(point)

    return contour


def build_morphed_contour(circle_contour, square_contour, t):
    morphed = []

    for i in range(len(circle_contour)):
        p0 = circle_contour[i]
        p1 = square_contour[i]

        current_point = lerp_point(p0, p1, t)
        morphed.append(current_point)

    return morphed


def draw_control_points(t):
    for i in range(4):
        p0 = circle_control_points[i]
        p1 = square_control_points[i]

        current = lerp_point(p0, p1, t)

        pygame.draw.circle(
            screen,
            POINT_COLOR,
            (int(current[0]), int(current[1])),
            7
        )

        label = small_font.render(f"P{i + 1}", True, TEXT_COLOR)

        screen.blit(
            label,
            (int(current[0]) + 10, int(current[1]) - 10)
        )


def draw_info(t):
    title = font.render("Morphing = warping + cross-dissolve", True, TEXT_COLOR)
    screen.blit(title, (30, 25))

    text_t = small_font.render(f"t = {t:.2f}", True, TEXT_COLOR)
    screen.blit(text_t, (30, 65))


def main():
    points_per_side = 40

    circle_contour = build_circle_contour(points_per_side)
    square_contour = build_square_contour(points_per_side)

    t = 0.0
    direction = 1
    speed = 0.008

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        t += speed * direction

        if t >= 1.0:
            t = 1.0
            direction = -1

        if t <= 0.0:
            t = 0.0
            direction = 1

        background_color = lerp_color(BACKGROUND_START, BACKGROUND_END, t)
        screen.fill(background_color)

        morphed_contour = build_morphed_contour(
            circle_contour,
            square_contour,
            t
        )

        shape_color = lerp_color(CIRCLE_COLOR, SQUARE_COLOR, t)

        int_points = []

        for point in morphed_contour:
            x = int(point[0])
            y = int(point[1])
            int_points.append((x, y))

        pygame.draw.polygon(screen, shape_color, int_points)
        pygame.draw.polygon(screen, LINE_COLOR, int_points, 2)

        draw_control_points(t)
        draw_info(t)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()