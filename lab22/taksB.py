import random
import pygame

pygame.init()
WIDTH, HEIGHT = 1200, 800

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Выпуклая оболочка — Graham Scan")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
BLUE = (70, 120, 255)
RED = (220, 50, 50)
GREEN = (50, 200, 80)
GRAY = (170, 170, 170)

points = []


def generate_points(count=30):
    pts = []

    for _ in range(count):
        x = random.randint(100, WIDTH - 100)
        y = random.randint(100, HEIGHT - 100)

        pts.append((x, y))

    return pts


def cross(o, a, b):
    return (
            (a[0] - o[0]) * (b[1] - o[1]) -
            (a[1] - o[1]) * (b[0] - o[0])
    )

def graham_scan(points):
    if len(points) < 3:
        return points

    points = sorted(points)

    # Нижняя часть оболочки
    lower = []

    for p in points:

        while len(lower) >= 2 and cross(
                lower[-2],
                lower[-1],
                p
        ) <= 0:
            lower.pop()

        lower.append(p)

    # Верхняя часть оболочки
    upper = []

    for p in reversed(points):

        while len(upper) >= 2 and cross(
                upper[-2],
                upper[-1],
                p
        ) <= 0:
            upper.pop()

        upper.append(p)

    hull = lower[:-1] + upper[:-1]

    return hull

points = generate_points(40)

running = True

while running:

    screen.fill(WHITE)
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                points.append(pygame.mouse.get_pos())

            elif event.button == 3:

                mouse = pygame.mouse.get_pos()

                if points:
                    nearest = min(
                        points,
                        key=lambda p:
                        (p[0] - mouse[0]) ** 2 +
                        (p[1] - mouse[1]) ** 2
                    )

                    points.remove(nearest)

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r:
                points = generate_points(40)


    hull = graham_scan(points)
    if len(hull) >= 2:

        for i in range(len(hull)):

            p1 = hull[i]
            p2 = hull[(i + 1) % len(hull)]

            pygame.draw.line(
                screen,
                RED,
                p1,
                p2,
                4
            )
    for p in points:

        color = BLUE

        if p in hull:
            color = GREEN

        pygame.draw.circle(screen, color, p, 6)

    title = font.render(
        "Алгоритм Graham Scan — Выпуклая оболочка",
        True,
        BLACK
    )
    screen.blit(title, (30, 20))
    pygame.display.flip()

    clock.tick(60)

pygame.quit()