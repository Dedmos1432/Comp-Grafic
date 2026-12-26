import pygame
import math
import sys

pygame.init()

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача В: Тор с настоящим простым z-буфером")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
GRAY = (40, 40, 40)
FILL = (210, 210, 255)


def rotate_x(point, angle):
    x, y, z = point
    x_new = x
    y_new = y * math.cos(angle) - z * math.sin(angle)
    z_new = y * math.sin(angle) + z * math.cos(angle)
    return x_new, y_new, z_new


def rotate_y(point, angle):
    x, y, z = point
    x_new = x * math.cos(angle) + z * math.sin(angle)
    y_new = y
    z_new = -x * math.sin(angle) + z * math.cos(angle)
    return x_new, y_new, z_new


def project_point(point, center_x, center_y, scale, distance, focal_length):
    x, y, z = point

    z_camera = z + distance

    if z_camera <= 0.1:
        z_camera = 0.1

    sx = center_x + (x * focal_length / z_camera) * scale
    sy = center_y - (y * focal_length / z_camera) * scale

    return int(sx), int(sy), z_camera


def create_torus(R, r, seg1, seg2):
    vertices = []
    faces = []

    for i in range(seg1):
        u = 2 * math.pi * i / seg1

        for j in range(seg2):
            v = 2 * math.pi * j / seg2

            x = (R + r * math.cos(v)) * math.cos(u)
            y = r * math.sin(v)
            z = (R + r * math.cos(v)) * math.sin(u)

            vertices.append((x, y, z))

    for i in range(seg1):
        for j in range(seg2):
            a = i * seg2 + j
            b = i * seg2 + (j + 1) % seg2
            c = ((i + 1) % seg1) * seg2 + (j + 1) % seg2
            d = ((i + 1) % seg1) * seg2 + j

            faces.append((a, b, c, d))

    return vertices, faces


def face_normal(p1, p2, p3):
    ax = p2[0] - p1[0]
    ay = p2[1] - p1[1]
    az = p2[2] - p1[2]

    bx = p3[0] - p1[0]
    by = p3[1] - p1[1]
    bz = p3[2] - p1[2]

    nx = ay * bz - az * by
    ny = az * bx - ax * bz
    nz = ax * by - ay * bx

    return nx, ny, nz


def edge_function(a, b, p):
    return (p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])


def draw_triangle_with_zbuffer(screen, zbuffer, p1, p2, p3, color):
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    x3, y3, z3 = p3

    min_x = max(0, min(x1, x2, x3))
    max_x = min(WIDTH - 1, max(x1, x2, x3))
    min_y = max(0, min(y1, y2, y3))
    max_y = min(HEIGHT - 1, max(y1, y2, y3))

    area = edge_function(p1, p2, p3)

    if area == 0:
        return

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            p = (x, y)

            w1 = edge_function(p2, p3, p)
            w2 = edge_function(p3, p1, p)
            w3 = edge_function(p1, p2, p)

            if (w1 >= 0 and w2 >= 0 and w3 >= 0) or (w1 <= 0 and w2 <= 0 and w3 <= 0):
                #Барицентрические веса
                w1 = w1 / area
                w2 = w2 / area
                w3 = w3 / area

                z = z1 * w1 + z2 * w2 + z3 * w3

                if z < zbuffer[x][y]:
                    zbuffer[x][y] = z
                    screen.set_at((x, y), color)


vertices, faces = create_torus(2.0, 0.8, 24, 16)

angle_x = 0
angle_y = 0
focal_length = 2.0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                focal_length += 0.2

            if event.key == pygame.K_DOWN:
                focal_length -= 0.2

                if focal_length < 0.4:
                    focal_length = 0.4

    screen.fill(WHITE)

    zbuffer = [[10**9 for _ in range(HEIGHT)] for _ in range(WIDTH)]

    angle_x += 0.01
    angle_y += 0.015

    rotated = []

    for vertex in vertices:
        p = rotate_x(vertex, angle_x)
        p = rotate_y(p, angle_y)
        rotated.append(p)

    projected = []

    for vertex in rotated:
        p = project_point(vertex, WIDTH // 2, HEIGHT // 2, 160, 6, focal_length)
        projected.append(p)

    for face in faces:
        p1_3d = rotated[face[0]]
        p2_3d = rotated[face[1]]
        p3_3d = rotated[face[2]]

        normal = face_normal(p1_3d, p2_3d, p3_3d)

        if normal[2] >= 0:
            continue

        a = projected[face[0]]
        b = projected[face[1]]
        c = projected[face[2]]
        d = projected[face[3]]

        draw_triangle_with_zbuffer(screen, zbuffer, a, b, c, FILL)
        draw_triangle_with_zbuffer(screen, zbuffer, a, c, d, FILL)

        pygame.draw.line(screen, GRAY, (a[0], a[1]), (b[0], b[1]), 1)
        pygame.draw.line(screen, GRAY, (b[0], b[1]), (c[0], c[1]), 1)
        pygame.draw.line(screen, GRAY, (c[0], c[1]), (d[0], d[1]), 1)
        pygame.draw.line(screen, GRAY, (d[0], d[1]), (a[0], a[1]), 1)

    pygame.display.flip()
    clock.tick(60)