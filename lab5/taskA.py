import pygame
import sys

WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)


def get_fan_triangles(points):
    triangles = []
    if len(points) < 3:
        return triangles

    v0 = points[0]
    for i in range(1, len(points) - 1):
        v1 = points[i]
        v2 = points[i + 1]
        triangles.append((v0, v1, v2))

    return triangles


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()


    polygon_points = [
        (400, 100), (600, 200), (650, 400),
        (400, 550), (150, 400), (200, 200)
    ]

    show_triangles = True

    while True:
        screen.fill(WHITE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


        pygame.draw.polygon(screen, BLACK, polygon_points, 2)

        for i, pt in enumerate(polygon_points):
            pygame.draw.circle(screen, RED, pt, 5)
            font = pygame.font.SysFont(None, 24)
            img = font.render(str(i), True, BLACK)
            screen.blit(img, (pt[0] + 10, pt[1] - 10))

        if show_triangles:
            triangles = get_fan_triangles(polygon_points)
            for tri in triangles:
                pygame.draw.line(screen, BLUE, tri[0], tri[2], 1)



        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()