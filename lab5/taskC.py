import pygame
import math

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 50, 50)
GREEN = (50, 200, 50)

def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])

def is_convex(prev, curr, next):
    return cross(prev, curr, next) > 0

def point_in_triangle(p, a, b, c):
    c1 = cross(p, a, b)
    c2 = cross(p, b, c)
    c3 = cross(p, c, a)
    return (c1 >= 0 and c2 >= 0 and c3 >= 0)


def triangulate(polygon):
    poly = polygon[:]
    triangles = []

    while len(poly) > 3:
        found = False
        for i in range(len(poly)):
            prev = poly[i - 1]
            curr = poly[i]
            next = poly[(i + 1) % len(poly)]

            if not is_convex(prev, curr, next):
                continue

            ear = True
            for p in poly:
                if p in (prev, curr, next):
                    continue
                if point_in_triangle(p, prev, curr, next):
                    ear = False
                    break

            if ear:
                triangles.append((prev, curr, next))
                del poly[i]
                found = True
                break

        if not found:
            break

    if len(poly) == 3:
        triangles.append((poly[0], poly[1], poly[2]))

    return triangles


def merge_hole(outer, hole):
    hole = hole[::-1]
    hole_point = max(hole, key=lambda p: p[0])
    outer_point = min(outer, key=lambda p: (p[0]-hole_point[0])**2 + (p[1]-hole_point[1])**2)
    i_outer = outer.index(outer_point)
    i_hole = hole.index(hole_point)
    new_poly = []
    new_poly += outer[:i_outer+1]
    new_poly += hole[i_hole:] + hole[:i_hole+1]
    new_poly += outer[i_outer:]
    return new_poly


outer = [(100,100),(700,100),(700,500),(100,500)]
hole = [(300,200),(500,200),(500,400),(300,400)]

polygon = merge_hole(outer, hole)
triangles = triangulate(polygon)

running = True
while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    for tri in triangles:
        pygame.draw.polygon(screen, GREEN, tri, 0)
        pygame.draw.polygon(screen, BLACK, tri, 1)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()