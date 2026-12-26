import pygame
import math
import sys
import random

pygame.init()


WIDTH, HEIGHT = 800, 700
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Нерегулярное Дерево Пифагора")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BRANCH_COLOR = (139, 69, 19)

ANGLE_L_DEG = random.uniform(15, 45)
ANGLE_R_DEG = random.uniform(15, 45)

SCALE_L = random.uniform(0.7, 0.8)
SCALE_R = random.uniform(0.7, 0.8)

MAX_DEPTH = 12

START_LENGTH = 150
START_POS = (WIDTH // 2, HEIGHT - 50)
START_ANGLE_DEG = 90

def draw_fractal_tree(surface, color, x_start, y_start, length, angle_deg, depth):

    if depth == 0 or length < 2:
        return
    angle_rad = math.radians(angle_deg)
    x_end = x_start + length * math.cos(angle_rad)
    y_end = y_start - length * math.sin(angle_rad)
    line_thickness = max(1, depth // 2)
    pygame.draw.line(surface, color, (x_start, y_start), (x_end, y_end), line_thickness)

    # Левая ветвь
    new_length_l = length * SCALE_L
    new_angle_l = angle_deg + ANGLE_L_DEG
    draw_fractal_tree(surface, color, x_end, y_end, new_length_l, new_angle_l, depth - 1)


    # Правая ветвь
    new_length_r = length * SCALE_R
    new_angle_r = angle_deg - ANGLE_R_DEG
    draw_fractal_tree(surface, color, x_end, y_end, new_length_r, new_angle_r, depth - 1)

def main():
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        SCREEN.fill(WHITE)

        draw_fractal_tree(
            SCREEN,
            BRANCH_COLOR,
            START_POS[0],
            START_POS[1],
            START_LENGTH,
            START_ANGLE_DEG,
            MAX_DEPTH
        )

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()