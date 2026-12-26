import pygame
import math
import sys

pygame.init()

WIDTH = 900
HEIGHT = 650

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача A: Сфера и полноценная закраска Гуро")
clock = pygame.time.Clock()

BLACK = (10, 10, 15)
BASE_COLOR = (80, 160, 255)

LIGHT_POS = (2, -3, -4)

AMBIENT = 0.18


def sub(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def length(a):
    return math.sqrt(dot(a, a))


def norm(a):
    l = length(a)

    if l == 0:
        return 0, 0, 0

    return a[0] / l, a[1] / l, a[2] / l


def rotate_y(p, angle):
    x, y, z = p

    c = math.cos(angle)
    s = math.sin(angle)

    new_x = x * c + z * s
    new_y = y
    new_z = -x * s + z * c

    return new_x, new_y, new_z


def rotate_x(p, angle):
    x, y, z = p

    c = math.cos(angle)
    s = math.sin(angle)

    new_x = x
    new_y = y * c - z * s
    new_z = y * s + z * c

    return new_x, new_y, new_z


def project(p):
    x, y, z = p

    distance = 5
    scale = 350

    k = scale / (z + distance)

    screen_x = WIDTH // 2 + x * k
    screen_y = HEIGHT // 2 + y * k

    return screen_x, screen_y


def limit_color(value):
    return max(0, min(255, int(value)))


def get_light(point, normal):
    light_dir = norm(sub(LIGHT_POS, point))
    normal = norm(normal)

    diffuse = max(0, dot(normal, light_dir))

    intensity = AMBIENT + diffuse

    r = BASE_COLOR[0] * intensity
    g = BASE_COLOR[1] * intensity
    b = BASE_COLOR[2] * intensity

    return limit_color(r), limit_color(g), limit_color(b)


def lerp(a, b, t):
    return a + (b - a) * t


def interpolate_vertex(v1, v2, y):
    x1, y1, c1 = v1
    x2, y2, c2 = v2
    #горизонтальное ребро
    if y2 == y1:
        t = 0
    else:
        t = (y - y1) / (y2 - y1)

    x = lerp(x1, x2, t)

    r = lerp(c1[0], c2[0], t)
    g = lerp(c1[1], c2[1], t)
    b = lerp(c1[2], c2[2], t)

    return x, (r, g, b)


def draw_gouraud_line(surface, x1, x2, y, c1, c2):
    if y < 0 or y >= HEIGHT:
        return

    if x1 > x2:
        x1, x2 = x2, x1
        c1, c2 = c2, c1

    start_x = max(0, int(math.ceil(x1)))
    end_x = min(WIDTH - 1, int(math.floor(x2)))

    if end_x < start_x:
        return

    dx = x2 - x1

    for x in range(start_x, end_x + 1):
        if dx == 0:
            t = 0
        else:
            t = (x - x1) / dx

        r = lerp(c1[0], c2[0], t)
        g = lerp(c1[1], c2[1], t)
        b = lerp(c1[2], c2[2], t)

        surface.set_at(
            (x, y),
            (
                limit_color(r),
                limit_color(g),
                limit_color(b)
            )
        )


def draw_gouraud_triangle(surface, p1, p2, p3, c1, c2, c3):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3

    v1 = (x1, y1, c1)
    v2 = (x2, y2, c2)
    v3 = (x3, y3, c3)

    vertices = [v1, v2, v3]
    vertices.sort(key=lambda v: v[1])

    top = vertices[0]
    middle = vertices[1]
    bottom = vertices[2]

    if int(top[1]) == int(bottom[1]):
        return

    y_start = max(0, int(math.ceil(top[1])))
    y_end = min(HEIGHT - 1, int(math.floor(bottom[1])))

    for y in range(y_start, y_end + 1):
        left_x, left_color = interpolate_vertex(top, bottom, y)

        if y < middle[1]:
            right_x, right_color = interpolate_vertex(top, middle, y)
        else:
            right_x, right_color = interpolate_vertex(middle, bottom, y)

        draw_gouraud_line(
            surface,
            left_x,
            right_x,
            y,
            left_color,
            right_color
        )


def create_sphere(radius=1.5, rings=18, parts=32):
    vertices = []
    normals = []
    faces = []

    for i in range(rings + 1):
        theta = math.pi * i / rings

        y = radius * math.cos(theta)
        ring_radius = radius * math.sin(theta)

        for j in range(parts):
            phi = 2 * math.pi * j / parts

            x = ring_radius * math.cos(phi)
            z = ring_radius * math.sin(phi)

            point = (x, y, z)

            vertices.append(point)
            normals.append(norm(point))

    for i in range(rings):
        for j in range(parts):
            a = i * parts + j
            b = i * parts + (j + 1) % parts
            c = (i + 1) * parts + j
            d = (i + 1) * parts + (j + 1) % parts

            faces.append((a, c, b))
            faces.append((b, c, d))

    return vertices, normals, faces


vertices, normals, faces = create_sphere()

angle = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    screen.fill(BLACK)

    angle += 0.01

    new_vertices = []
    new_normals = []

    for v, n in zip(vertices, normals):
        v = rotate_y(v, angle)
        v = rotate_x(v, angle * 0.5)

        n = rotate_y(n, angle)
        n = rotate_x(n, angle * 0.5)

        new_vertices.append(v)
        new_normals.append(n)

    triangles = []

    for face in faces:
        i1, i2, i3 = face

        p1 = new_vertices[i1]
        p2 = new_vertices[i2]
        p3 = new_vertices[i3]

        z = (p1[2] + p2[2] + p3[2]) / 3

        triangles.append((z, i1, i2, i3))

    triangles.sort(reverse=True)

    screen.lock()

    for item in triangles:
        z, i1, i2, i3 = item

        p1_3d = new_vertices[i1]
        p2_3d = new_vertices[i2]
        p3_3d = new_vertices[i3]

        n1 = new_normals[i1]
        n2 = new_normals[i2]
        n3 = new_normals[i3]

        c1 = get_light(p1_3d, n1)
        c2 = get_light(p2_3d, n2)
        c3 = get_light(p3_3d, n3)

        p1_2d = project(p1_3d)
        p2_2d = project(p2_3d)
        p3_2d = project(p3_3d)

        draw_gouraud_triangle(
            screen,
            p1_2d,
            p2_2d,
            p3_2d,
            c1,
            c2,
            c3
        )

    screen.unlock()

    pygame.display.flip()
    clock.tick(60)