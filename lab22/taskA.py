import math
import pygame

pygame.init()

WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Геометрические алгоритмы")

font = pygame.font.SysFont("Arial", 22)
small_font = pygame.font.SysFont("Arial", 18)

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
RED = (220, 50, 50)
GREEN = (50, 200, 80)
BLUE = (70, 120, 255)
YELLOW = (255, 220, 0)
GRAY = (180, 180, 180)

clock = pygame.time.Clock()

def point_in_polygon(point, polygon):
    x, y = point
    inside = False

    n = len(polygon)

    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]

        intersects = ((y1 > y) != (y2 > y)) and (
                x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1
        )

        if intersects:
            inside = not inside

    return inside


def orientation(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - \
           (b[1] - a[1]) * (c[0] - a[0])


def on_segment(a, b, c):
    return (
            min(a[0], b[0]) <= c[0] <= max(a[0], b[0]) and
            min(a[1], b[1]) <= c[1] <= max(a[1], b[1])
    )


def segments_intersect(p1, p2, q1, q2):

    o1 = orientation(p1, p2, q1)
    o2 = orientation(p1, p2, q2)
    o3 = orientation(q1, q2, p1)
    o4 = orientation(q1, q2, p2)

    # Общий случай
    if o1 * o2 < 0 and o3 * o4 < 0:
        return True

    # Частные случаи
    if o1 == 0 and on_segment(p1, p2, q1):
        return True

    if o2 == 0 and on_segment(p1, p2, q2):
        return True

    if o3 == 0 and on_segment(q1, q2, p1):
        return True

    if o4 == 0 and on_segment(q1, q2, p2):
        return True

    return False


def polygon_area(polygon):

    area = 0
    n = len(polygon)

    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]

        area += x1 * y2
        area -= y1 * x2

    return abs(area) / 2




polygon = [
    (250, 200),
    (450, 150),
    (600, 250),
    (550, 450),
    (350, 550),
    (180, 400)
]

test_point = (0, 0)

segment1 = [(750, 200), (1050, 500)]
segment2 = [(1050, 200), (750, 500)]

dragging_point = False

running = True

while running:
    screen.fill(WHITE)
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            test_point = pygame.mouse.get_pos()
            dragging_point = True

        elif event.type == pygame.MOUSEBUTTONUP:
            dragging_point = False

        elif event.type == pygame.MOUSEMOTION:
            if dragging_point:
                test_point = pygame.mouse.get_pos()

    pygame.draw.polygon(screen, BLUE, polygon, 3)

    inside = point_in_polygon(test_point, polygon)

    point_color = GREEN if inside else RED

    pygame.draw.circle(screen, point_color, test_point, 8)

    text = font.render(
        f"Точка внутри полигона: {'ДА' if inside else 'НЕТ'}",
        True,
        BLACK
    )

    screen.blit(text, (40, 40))

    area = polygon_area(polygon)

    area_text = font.render(
        f"Площадь полигона: {area:.2f}",
        True,
        BLACK
    )

    screen.blit(area_text, (40, 80))

    intersect = segments_intersect(
        segment1[0],
        segment1[1],
        segment2[0],
        segment2[1]
    )

    color = GREEN if intersect else RED

    pygame.draw.line(
        screen,
        BLACK,
        segment1[0],
        segment1[1],
        5
    )

    pygame.draw.line(
        screen,
        color,
        segment2[0],
        segment2[1],
        5
    )

    seg_text = font.render(
        f"Отрезки пересекаются: {'ДА' if intersect else 'НЕТ'}",
        True,
        BLACK
    )

    screen.blit(seg_text, (700, 80))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()