import pygame
import math
import sys

pygame.init()

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача А: Куб и октаэдр")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 100, 255)
RED = (255, 80, 80)


def rotate_y(point, angle):
    x, y, z = point
    x_new = x * math.cos(angle) + z * math.sin(angle)
    y_new = y
    z_new = -x * math.sin(angle) + z * math.cos(angle)
    return (x_new, y_new, z_new)


def orthographic_projection(point, center_x, center_y, scale):
    x, y, z = point
    screen_x = center_x + x * scale
    screen_y = center_y - y * scale
    return (int(screen_x), int(screen_y))


cube_vertices = [
    (-1, -1, -1),
    (1, -1, -1),
    (1, 1, -1),
    (-1, 1, -1),
    (-1, -1, 1),
    (1, -1, 1),
    (1, 1, 1),
    (-1, 1, 1)
]

cube_edges = [
    (0, 1), (1, 2), (2, 3), (3, 0),
    (4, 5), (5, 6), (6, 7), (7, 4),
    (0, 4), (1, 5), (2, 6), (3, 7)
]

octa_vertices = [
    (0, 1.5, 0),
    (1.5, 0, 0),
    (0, 0, 1.5),
    (-1.5, 0, 0),
    (0, 0, -1.5),
    (0, -1.5, 0)
]

octa_edges = [
    (0, 1), (0, 2), (0, 3), (0, 4),
    (5, 1), (5, 2), (5, 3), (5, 4),
    (1, 2), (2, 3), (3, 4), (4, 1)
]

angle = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    screen.fill(WHITE)

    angle += 0.01

    rotated_cube = []
    for vertex in cube_vertices:
        rotated_cube.append(rotate_y(vertex, angle))

    projected_cube = []
    for vertex in rotated_cube:
        projected_cube.append(orthographic_projection(vertex, 300, 350, 120))

    for edge in cube_edges:
        p1 = projected_cube[edge[0]]
        p2 = projected_cube[edge[1]]
        pygame.draw.line(screen, BLUE, p1, p2, 2)

    rotated_octa = []
    for vertex in octa_vertices:
        rotated_octa.append(rotate_y(vertex, angle))

    projected_octa = []
    for vertex in rotated_octa:
        projected_octa.append(orthographic_projection(vertex, 700, 350, 120))

    for edge in octa_edges:
        p1 = projected_octa[edge[0]]
        p2 = projected_octa[edge[1]]
        pygame.draw.line(screen, RED, p1, p2, 2)

    pygame.display.flip()
    clock.tick(60)