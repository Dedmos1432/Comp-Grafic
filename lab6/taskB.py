import pygame
import math
import sys

pygame.init()

WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача Б: Цилиндр, конус, пирамида")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 100, 255)
GREEN = (50, 180, 90)
RED = (255, 80, 80)


def rotate_x(point, angle):
    x, y, z = point
    x_new = x
    y_new = y * math.cos(angle) - z * math.sin(angle)
    z_new = y * math.sin(angle) + z * math.cos(angle)
    return (x_new, y_new, z_new)


def rotate_y(point, angle):
    x, y, z = point
    x_new = x * math.cos(angle) + z * math.sin(angle)
    y_new = y
    z_new = -x * math.sin(angle) + z * math.cos(angle)
    return (x_new, y_new, z_new)


def perspective_projection(point, center_x, center_y, scale, distance, focal_length):
    x, y, z = point
    z = z + distance
    if z <= 0.1:
        z = 0.1
    screen_x = center_x + (x * focal_length / z) * scale
    screen_y = center_y - (y * focal_length / z) * scale
    return (int(screen_x), int(screen_y))


def create_cylinder(radius, height, segments):
    vertices = []
    edges = []

    for i in range(segments):
        angle = 2 * math.pi * i / segments
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        vertices.append((x, height / 2, z))
        vertices.append((x, -height / 2, z))

    for i in range(segments):
        top1 = 2 * i
        bottom1 = 2 * i + 1
        top2 = 2 * ((i + 1) % segments)
        bottom2 = 2 * ((i + 1) % segments) + 1

        edges.append((top1, top2))
        edges.append((bottom1, bottom2))
        edges.append((top1, bottom1))

    return vertices, edges


def create_cone(radius, height, segments):
    vertices = [(0, height / 2, 0)]
    edges = []

    for i in range(segments):
        angle = 2 * math.pi * i / segments
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        vertices.append((x, -height / 2, z))

    for i in range(segments):
        p1 = 1 + i
        p2 = 1 + ((i + 1) % segments)
        edges.append((0, p1))
        edges.append((p1, p2))

    return vertices, edges


def create_pyramid(size, height):
    vertices = [
        (0, height / 2, 0),
        (-size, -height / 2, -size),
        (size, -height / 2, -size),
        (size, -height / 2, size),
        (-size, -height / 2, size)
    ]

    edges = [
        (0, 1), (0, 2), (0, 3), (0, 4),
        (1, 2), (2, 3), (3, 4), (4, 1)
    ]

    return vertices, edges


cylinder_vertices, cylinder_edges = create_cylinder(1, 2, 100)
cone_vertices, cone_edges = create_cone(1, 2, 100)
pyramid_vertices, pyramid_edges = create_pyramid(1, 2)

angle_x = 0
angle_y = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    screen.fill(WHITE)

    angle_x += 0.01
    angle_y += 0.015

    objects = [
        (cylinder_vertices, cylinder_edges, 200, 350, BLUE),
        (cone_vertices, cone_edges, 600, 350, GREEN),
        (pyramid_vertices, pyramid_edges, 1000, 350, RED)
    ]

    for vertices, edges, cx, cy, color in objects:
        rotated = []
        for vertex in vertices:
            p = rotate_x(vertex, angle_x)
            p = rotate_y(p, angle_y)
            rotated.append(p)

        projected = []
        for vertex in rotated:
            projected.append(perspective_projection(vertex, cx, cy, 140, 5, 2))

        for edge in edges:
            p1 = projected[edge[0]]
            p2 = projected[edge[1]]
            pygame.draw.line(screen, color, p1, p2, 2)

    pygame.display.flip()
    clock.tick(60)