import pygame
import math
import sys

pygame.init()

WIDTH = 1100
HEIGHT = 750

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Задача В: Фонг, specular и тени")
clock = pygame.time.Clock()

BLACK = (8, 8, 12)
FLOOR_COLOR = (45, 45, 50)
SHADOW_COLOR = (5, 5, 5)

CAMERA_POS = (0, 0, -7)
FLOOR_Y = 1.8

AMBIENT = 0.18
SHININESS = 30

lights = [
    {
        "pos": (-3, -4, -3),
        "color": (255, 120, 90)
    },
    {
        "pos": (4, -3, -2),
        "color": (90, 140, 255)
    }
]


def add(a, b):
    return a[0] + b[0], a[1] + b[1], a[2] + b[2]


def sub(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def mul(a, k):
    return a[0] * k, a[1] * k, a[2] * k


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def length(a):
    return math.sqrt(dot(a, a))


def norm(a):
    l = length(a)
    if l == 0:
        return 0, 0, 0
    return a[0] / l, a[1] / l, a[2] / l


def reflect(v, n):
    return sub(v, mul(n, 2 * dot(v, n)))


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

    distance = 8
    scale = 440

    k = scale / (z + distance)

    screen_x = WIDTH // 2 + x * k
    screen_y = HEIGHT // 2 + y * k

    return screen_x, screen_y


def limit_color(value):
    return max(0, min(255, int(value)))


def average3(a, b, c):
    return (
        (a[0] + b[0] + c[0]) / 3,
        (a[1] + b[1] + c[1]) / 3,
        (a[2] + b[2] + c[2]) / 3
    )


def phong_light(point, normal, base_color):
    normal = norm(normal)

    view_dir = norm(sub(CAMERA_POS, point))

    r = base_color[0] * AMBIENT
    g = base_color[1] * AMBIENT
    b = base_color[2] * AMBIENT

    for light in lights:
        light_pos = light["pos"]
        light_color = light["color"]

        light_dir = norm(sub(light_pos, point))

        diffuse = max(0, dot(normal, light_dir))

        reverse_light = mul(light_dir, -1)
        reflected = norm(reflect(reverse_light, normal))

        specular = max(0, dot(reflected, view_dir)) ** SHININESS

        r += base_color[0] * diffuse * light_color[0] / 255
        g += base_color[1] * diffuse * light_color[1] / 255
        b += base_color[2] * diffuse * light_color[2] / 255

        r += 255 * specular * light_color[0] / 255
        g += 255 * specular * light_color[1] / 255
        b += 255 * specular * light_color[2] / 255

    return limit_color(r), limit_color(g), limit_color(b)


def create_sphere(radius=1.0, rings=8, parts=14):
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
            b_index = i * parts + (j + 1) % parts
            c = (i + 1) * parts + j
            d = (i + 1) * parts + (j + 1) % parts

            faces.append((a, c, b_index))
            faces.append((b_index, c, d))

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


def shadow_point(point, light_pos):
    t = (FLOOR_Y - light_pos[1]) / (point[1] - light_pos[1])

    x = light_pos[0] + (point[0] - light_pos[0]) * t
    y = FLOOR_Y
    z = light_pos[2] + (point[2] - light_pos[2]) * t

    return x, y, z


def draw_shadow(p1, p2, p3):
    light_pos = lights[0]["pos"]

    s1 = shadow_point(p1, light_pos)
    s2 = shadow_point(p2, light_pos)
    s3 = shadow_point(p3, light_pos)

    pygame.draw.polygon(
        screen,
        SHADOW_COLOR,
        [
            project(s1),
            project(s2),
            project(s3)
        ]
    )


sphere_big = create_sphere(1.0)

torus = create_torus()

angle = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    screen.fill(BLACK)

    pygame.draw.polygon(
        screen,
        FLOOR_COLOR,
        [
            project((-5, FLOOR_Y, -3)),
            project((5, FLOOR_Y, -3)),
            project((5, FLOOR_Y, 4)),
            project((-5, FLOOR_Y, 4))
        ]
    )

    angle += 0.01

    scene = [
        (sphere_big, (-2.0, 0.0, 0), (80, 170, 255)),
        (torus, (1.2, 0.0, 0), (255, 130, 80)),
    ]

    triangles = []

    for obj, offset, base_color in scene:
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

    for item in triangles:
        z, p1, p2, p3, n1, n2, n3, base_color = item
        draw_shadow(p1, p2, p3)

    triangles.sort(reverse=True)

    for item in triangles:
        z, p1, p2, p3, n1, n2, n3, base_color = item

        center = average3(p1, p2, p3)
        normal = norm(average3(n1, n2, n3))

        color = phong_light(center, normal, base_color)

        pygame.draw.polygon(
            screen,
            color,
            [
                project(p1),
                project(p2),
                project(p3)
            ]
        )

    for light in lights:
        pygame.draw.circle(
            screen,
            light["color"],
            project(light["pos"]),
            8
        )

    

    pygame.display.flip()
    clock.tick(60)