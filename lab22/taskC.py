import math
import random
import pygame

pygame.init()
WIDTH, HEIGHT = 1300, 850

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Триангуляция Делоне")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
BLUE = (70, 120, 255)
RED = (220, 50, 50)
GREEN = (50, 200, 80)
GRAY = (170, 170, 170)

points = []


def generate_points(count=35):
    pts = []

    for _ in range(count):
        x = random.randint(100, WIDTH - 100)
        y = random.randint(100, HEIGHT - 100)

        pts.append((x, y))

    return pts

# лежит ли точка внутри описанной окружности треугольника
def circumcircle_contains(triangle, point):

    ax, ay = triangle[0]
    bx, by = triangle[1]
    cx, cy = triangle[2]

    dx, dy = point

    ax -= dx
    ay -= dy

    bx -= dx
    by -= dy

    cx -= dx
    cy -= dy

    det = (
            (ax * ax + ay * ay) * (bx * cy - cx * by)
            - (bx * bx + by * by) * (ax * cy - cx * ay)
            + (cx * cx + cy * cy) * (ax * by - bx * ay)
    )

    return det > 0


def edge_equal(e1, e2):
    return (
            (e1[0] == e2[0] and e1[1] == e2[1]) or
            (e1[0] == e2[1] and e1[1] == e2[0])
    )


# трингуляция
def delaunay(points):
    #супер треугольник
    margin = 5000

    super_triangle = [
        (-margin, -margin),
        (WIDTH + margin, -margin),
        (WIDTH // 2, HEIGHT + margin)
    ]

    triangles = [tuple(super_triangle)]
    for point in points:

        bad_triangles = []
        for triangle in triangles:

            if circumcircle_contains(triangle, point):
                bad_triangles.append(triangle)

        # Граница дырки
        polygon = []

        for triangle in bad_triangles:

            edges = [
                (triangle[0], triangle[1]),
                (triangle[1], triangle[2]),
                (triangle[2], triangle[0])
            ]

            for edge in edges:
                # общее ли ребро
                shared = False

                for other in bad_triangles:

                    if triangle == other:
                        continue

                    other_edges = [
                        (other[0], other[1]),
                        (other[1], other[2]),
                        (other[2], other[0])
                    ]

                    for oe in other_edges:
                        if edge_equal(edge, oe):
                            shared = True

                if not shared:
                    polygon.append(edge)


        for triangle in bad_triangles:
            triangles.remove(triangle)

        for edge in polygon:

            new_triangle = (
                edge[0],
                edge[1],
                point
            )

            triangles.append(new_triangle)
    final_triangles = []

    for triangle in triangles:

        if (
                super_triangle[0] in triangle or
                super_triangle[1] in triangle or
                super_triangle[2] in triangle
        ):
            continue

        final_triangles.append(triangle)

    return final_triangles

points = generate_points(30)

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

                if points:

                    mouse = pygame.mouse.get_pos()

                    nearest = min(
                        points,
                        key=lambda p:
                        (p[0] - mouse[0]) ** 2 +
                        (p[1] - mouse[1]) ** 2
                    )

                    points.remove(nearest)
        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r:
                points = generate_points(30)


    # ТРИАНГУЛЯЦИЯ

    triangles = delaunay(points)
    for triangle in triangles:

        pygame.draw.polygon(
            screen,
            GRAY,
            triangle,
            1
        )
    for p in points:

        pygame.draw.circle(
            screen,
            BLUE,
            p,
            5
        )
    title = font.render(
        "Триангуляция Делоне — Bowyer-Watson",
        True,
        BLACK
    )

    screen.blit(title, (30, 20))

    info = [
        f"Количество точек: {len(points)}",
        f"Количество треугольников: {len(triangles)}",
    ]

    y = 70

    for line in info:

        txt = font.render(line, True, BLACK)

        screen.blit(txt, (30, y))

        y += 35

    pygame.display.flip()

    clock.tick(60)

pygame.quit()