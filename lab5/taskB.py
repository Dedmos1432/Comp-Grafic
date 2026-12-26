import pygame
import sys


WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

def cross_product(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def is_point_in_triangle(p, a, b, c):
    cp1 = cross_product(a, b, p)
    cp2 = cross_product(b, c, p)
    cp3 = cross_product(c, a, p)
    return (cp1 >= 0 and cp2 >= 0 and cp3 >= 0) or (cp1 <= 0 and cp2 <= 0 and cp3 <= 0)


def is_ear(p_idx, points):
    n = len(points)
    prev_idx = (p_idx - 1) % n
    next_idx = (p_idx + 1) % n

    a = points[prev_idx]
    b = points[p_idx]
    c = points[next_idx]
    if cross_product(a, b, c) <= 0:
        return False

    for i in range(n):
        if i in [prev_idx, p_idx, next_idx]:
            continue
        if is_point_in_triangle(points[i], a, b, c):
            return False

    return True


def ear_clipping(polygon):
    points = list(polygon)
    triangles = []


    area = 0
    for i in range(len(points)):
        area += cross_product((0, 0), points[i - 1], points[i])
    if area < 0:
        points.reverse()

    while len(points) > 3:
        ear_found = False
        for i in range(len(points)):
            if is_ear(i, points):
                prev_p = points[(i - 1) % len(points)]
                curr_p = points[i]
                next_p = points[(i + 1) % len(points)]

                triangles.append((prev_p, curr_p, next_p))
                points.pop(i)
                ear_found = True
                break

        if not ear_found:
            break

    if len(points) == 3:
        triangles.append(tuple(points))

    return triangles


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ear Clipping Triangulation")

    polygon = [
        (100, 100), (200, 150), (300, 100), (400, 200),
        (350, 400), (250, 300), (150, 450), (50, 300)
    ]

    triangles = ear_clipping(polygon)

    while True:
        screen.fill(WHITE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        for tri in triangles:
            pygame.draw.polygon(screen, BLUE, tri, 1)

        pygame.draw.polygon(screen, BLACK, polygon, 3)


        for p in polygon:
            pygame.draw.circle(screen, RED, p, 5)

        pygame.display.flip()


if __name__ == "__main__":
    main()