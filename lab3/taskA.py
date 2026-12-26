import pygame
import math
import sys

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Классическое Дерево Пифагора")

BG_COLOR = (255, 255, 255)
TREE_COLOR = (34, 139, 34)


def draw_pythagoras_tree(surface, x, y, size, angle, depth):
    if depth == 0 or size < 2:
        return
    rad = math.radians(angle)

    p1 = (x, y)
    p2 = (x + size * math.cos(rad), y - size * math.sin(rad))
    p3 = (p2[0] - size * math.sin(rad), p2[1] - size * math.cos(rad))
    p4 = (x - size * math.sin(rad), y - size * math.cos(rad))

    pygame.draw.polygon(surface, TREE_COLOR, [p1, p2, p3, p4], 1)

    new_size = size * 0.5
    draw_pythagoras_tree(surface, p4[0], p4[1], new_size, angle + 45, depth - 1)


    draw_pythagoras_tree(surface,  p3[0],  p3[1], new_size, angle - 45, depth - 1)


def main():
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill(BG_COLOR)

        initial_size = 100
        start_x = WIDTH // 2 - initial_size // 2
        start_y = HEIGHT - 50

        draw_pythagoras_tree(screen, start_x, start_y, initial_size, 0, 10)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()