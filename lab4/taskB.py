import pygame
import math
import random
import sys


WIDTH, HEIGHT = 800, 600
FPS = 60


BG_COLOR = (20, 25, 40)
STAR_COLOR = (255, 215, 0)
POINT_COLOR = (255, 80, 80)
GUIDE_COLOR = (60, 60, 80)


def generate_star_polygon(center_x, center_y, n_rays, R, r):

    points = []
    total_points = n_rays * 2

    for i in range(total_points):
        radius = R if i % 2 == 0 else r

        angle = i * (math.pi / n_rays) - (math.pi / 2)

        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        points.append((x, y))

    return points


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    center = (WIDTH // 2, HEIGHT // 2)
    rays = 5
    outer_R = 200
    inner_r = 80

    points = generate_star_polygon(center[0], center[1], rays, outer_R, inner_r)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                rays = random.randint(3, 12)
                outer_R = random.randint(150, 250)
                inner_r = random.randint(30, 140)
                points = generate_star_polygon(center[0], center[1], rays, outer_R, inner_r)

        screen.fill(BG_COLOR)

        pygame.draw.circle(screen, GUIDE_COLOR, center, outer_R, 1)
        pygame.draw.circle(screen, GUIDE_COLOR, center, inner_r, 1)

        if len(points) > 2:
            pygame.draw.polygon(screen, (100, 80, 0), points)
            pygame.draw.polygon(screen, STAR_COLOR, points, 3)

            for i, p in enumerate(points):
                color = (255, 255, 255) if i % 2 == 0 else (255, 100, 0)
                pygame.draw.circle(screen, color, (int(p[0]), int(p[1])), 4)



        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()