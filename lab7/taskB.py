import pygame
import math
import sys

pygame.init()

WIDTH = 1000
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача Б: Гуро и Фонг")
clock = pygame.time.Clock()

BLACK = (10, 10, 15)

LIGHT_POS = (3, -4, -4)
AMBIENT = 0.25

mode = "gouraud"


def add(a, b):
    return a[0] + b[0], a[1] + b[1], a[2] + b[2]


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

    return x * c + z * s, y, -x * s + z * c


def rotate_x(p, angle):
    x, y, z = p

    c = math.cos(angle)
    s = math.sin(angle)

    return x, y * c - z * s, y * s + z * c


def project(p):
    x, y, z = p

    distance = 7
    scale = 420

    k = scale / (z + distance)

    screen_x = WIDTH // 2 + x * k
    screen_y = HEIGHT // 2 + y * k

    return screen_x, screen_y


def limit_color(value):
    return max(0, min(255, int(value)))


def get_light(point, normal, base_color):
    light_dir = norm(sub(LIGHT_POS, point))
    normal = norm(normal)

    diffuse = max(0, dot(normal, light_dir))

    intensity = AMBIENT + diffuse

    r = base_color[0] * intensity
    g = base_color[1] * intensity
    b = base_color[2] * intensity

    return limit_color(r), limit_color(g), limit_color(b)


def average3(a, b, c):
    return (
        (a[0] + b[0] + c[0]) / 3,
        (a[1] + b[1] + c[1]) / 3,
        (a[2] + b[2] + c[2]) / 3
    )


def average_color(c1, c2, c3):
    return (
        (c1[0] + c2[0] + c3[0]) // 3,
        (c1[1] + c2[1] + c3[1]) // 3,
        (c1[2] + c2[2] + c3[2]) // 3
    )


def create_sphere(radius=1.1, rings=8, parts=14):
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


def create_torus(big_radius=1.0, small_radius=0.35, parts1=18, parts2=8):
    vertices = []
    normals = []
    faces = []

    for i in range(parts1):
        u = 2 * math.pi * i / parts1

        for j in range(parts2):
            v = 2 * math.pi * j / parts2

            x = (big_radius + small_radius * math.cos(v)) * math.cos(u)
            y = small_radius * math.sin(v)
            z = (big_radius + small_radius * math.cos(v)) * math.sin(u)

            nx = math.cos(v) * math.cos(u)
            ny = math.sin(v)
            nz = math.cos(v) * math.sin(u)

            vertices.append((x, y, z))
            normals.append(norm((nx, ny, nz)))

    for i in range(parts1):
        for j in range(parts2):
            a = i * parts2 + j
            b = i * parts2 + (j + 1) % parts2
            c = ((i + 1) % parts1) * parts2 + j
            d = ((i + 1) % parts1) * parts2 + (j + 1) % parts2

            faces.append((a, c, b))
            faces.append((b, c, d))

    return vertices, normals, faces


def transform_object(obj, offset, angle):
    vertices, normals, faces = obj

    new_vertices = []
    new_normals = []

    for v, n in zip(vertices, normals):
        v = rotate_y(v, angle)
        v = rotate_x(v, angle * 0.5)
        v = add(v, offset)

        n = rotate_y(n, angle)
        n = rotate_x(n, angle * 0.5)

        new_vertices.append(v)
        new_normals.append(n)

    return new_vertices, new_normals, faces


sphere = create_sphere()
torus = create_torus()

angle = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                mode = "gouraud"

            if event.key == pygame.K_2:
                mode = "phong"

    screen.fill(BLACK)

    angle += 0.01

    objects = [
        (sphere, (-1.6, 0, 0), (80, 170, 255)),
        (torus, (1.6, 0, 0), (255, 140, 80))
    ]

    triangles = []

    for obj, offset, base_color in objects:
        vertices, normals, faces = transform_object(obj, offset, angle)

        for face in faces:
            i1, i2, i3 = face

            p1 = vertices[i1]
            p2 = vertices[i2]
            p3 = vertices[i3]

            n1 = normals[i1]
            n2 = normals[i2]
            n3 = normals[i3]

            z = (p1[2] + p2[2] + p3[2]) / 3

            triangles.append((z, p1, p2, p3, n1, n2, n3, base_color))

    triangles.sort(reverse=True)

    for item in triangles:
        z, p1, p2, p3, n1, n2, n3, base_color = item

        if mode == "gouraud":
            c1 = get_light(p1, n1, base_color)
            c2 = get_light(p2, n2, base_color)
            c3 = get_light(p3, n3, base_color)

            color = average_color(c1, c2, c3)

        else:
            center = average3(p1, p2, p3)
            normal = norm(average3(n1, n2, n3))

            color = get_light(center, normal, base_color)

        pygame.draw.polygon(
            screen,
            color,
            [
                project(p1),
                project(p2),
                project(p3)
            ]
        )



    pygame.display.flip()
    clock.tick(60)