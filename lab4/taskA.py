import pygame
import random
import math
import sys


pygame.init()


WIDTH, HEIGHT = 800, 600
FPS = 60
BG_COLOR = (30, 30, 30)
POLYGON_COLOR = (100, 200, 100)
POINT_COLOR = (255, 100, 100)
ELLIPSE_COLOR = (80, 80, 80)


def generate_convex_polygon_on_ellipse(center_x, center_y, a, b, num_points):


    angles = [random.uniform(0, 2 * math.pi) for _ in range(num_points)]
    angles.sort()

    points = []

    for angle in angles:
        x = center_x + a * math.cos(angle)
        y = center_y + b * math.sin(angle)
        points.append((x, y))

    return points


def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()


    center_x, center_y = WIDTH // 2, HEIGHT // 2
    a, b = 300, 150
    num_points = 8


    polygon_points = generate_convex_polygon_on_ellipse(center_x, center_y, a, b, num_points)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:

                num_points = random.randint(5, 15)
                polygon_points = generate_convex_polygon_on_ellipse(center_x, center_y, a, b, num_points)

        screen.fill(BG_COLOR)


        ellipse_rect = pygame.Rect(center_x - a, center_y - b, a * 2, b * 2)
        pygame.draw.ellipse(screen, ELLIPSE_COLOR, ellipse_rect, 1)

        if len(polygon_points) >= 3:
            pygame.draw.polygon(screen, POLYGON_COLOR, polygon_points, 3)

            for point in polygon_points:
                pygame.draw.circle(screen, POINT_COLOR, (int(point[0]), int(point[1])), 6)




        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()