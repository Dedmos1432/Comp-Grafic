import pygame
import math

pygame.init()

WIDTH, HEIGHT = 1400, 800

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Interactive Bilinear Warping")

clock = pygame.time.Clock()

image = pygame.image.load("image.jpg").convert()

img_w, img_h = image.get_size()

ORIGINAL_X = 50
ORIGINAL_Y = 150
start_x = 750
start_y = 150

quad = [
    [start_x, start_y],
    [start_x + img_w, start_y],
    [start_x + img_w, start_y + img_h],
    [start_x, start_y + img_h]
]

selected_corner = None

# БИЛИНЕЙНОЕ ОТОБРАЖЕНИЕ

def bilinear_transform(u, v, p0, p1, p2, p3):

    x = (
        (1 - u) * (1 - v) * p0[0] +
        u * (1 - v) * p1[0] +
        u * v * p2[0] +
        (1 - u) * v * p3[0]
    )

    y = (
        (1 - u) * (1 - v) * p0[1] +
        u * (1 - v) * p1[1] +
        u * v * p2[1] +
        (1 - u) * v * p3[1]
    )

    return int(x), int(y)

# ВАРПИНГ
def warp_image(surface, image, quad):

    p0, p1, p2, p3 = quad

    img_w, img_h = image.get_size()

    for y in range(img_h):

        v = y / (img_h - 1)

        for x in range(img_w):

            u = x / (img_w - 1)

            dst_x, dst_y = bilinear_transform(
                u, v,
                p0, p1, p2, p3
            )

            if 0 <= dst_x < WIDTH and 0 <= dst_y < HEIGHT:

                color = image.get_at((x, y))

                surface.set_at((dst_x, dst_y), color)

def draw_grid(surface, quad, steps=20):

    p0, p1, p2, p3 = quad
    for i in range(steps + 1):

        u = i / steps

        points = []

        for j in range(steps + 1):

            v = j / steps

            point = bilinear_transform(
                u, v,
                p0, p1, p2, p3
            )
            points.append(point)
        pygame.draw.lines(
            surface,
            (255, 255, 255),
            False,
            points,
            1
        )

    for j in range(steps + 1):

        v = j / steps

        points = []

        for i in range(steps + 1):

            u = i / steps

            point = bilinear_transform(
                u, v,
                p0, p1, p2, p3
            )

            points.append(point)

        pygame.draw.lines(
            surface,
            (255, 255, 255),
            False,
            points,
            1
        )

def draw_corners(surface, quad):

    names = ["A", "B", "C", "D"]

    font = pygame.font.SysFont(None, 28)

    for i, point in enumerate(quad):

        pygame.draw.circle(surface, (0, 255, 0), point, 10)

        label = font.render(names[i], True, (255, 255, 255))

        surface.blit(label, (point[0] + 15, point[1] - 15))

running = True

while running:
    screen.fill((25, 25, 25))
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:

            mx, my = pygame.mouse.get_pos()

            for i, point in enumerate(quad):

                if math.dist((mx, my), point) < 15:
                    selected_corner = i
                    break

        elif event.type == pygame.MOUSEBUTTONUP:

            selected_corner = None

        elif event.type == pygame.MOUSEMOTION:

            if selected_corner is not None:

                quad[selected_corner][0] = event.pos[0]
                quad[selected_corner][1] = event.pos[1]

    screen.blit(image, (ORIGINAL_X, ORIGINAL_Y))

    pygame.draw.rect(
        screen,
        (255, 255, 255),
        (
            ORIGINAL_X,
            ORIGINAL_Y,
            img_w,
            img_h
        ),
        2
    )

    warp_image(screen, image, quad)

    draw_grid(screen, quad)

    pygame.draw.polygon(
        screen,
        (255, 0, 0),
        quad,
        3
    )

    draw_corners(screen, quad)

    font = pygame.font.SysFont(None, 34)

    title1 = font.render(
        "Original Image",
        True,
        (255, 255, 255)
    )

    title2 = font.render(
        "Interactive Bilinear Warping",
        True,
        (255, 255, 255)
    )

    instruction = font.render(
        "Drag green corners with mouse",
        True,
        (255, 255, 0)
    )

    screen.blit(title1, (50, 80))
    screen.blit(title2, (750, 80))
    screen.blit(instruction, (450, 30))
    pygame.display.flip()

    clock.tick(60)

pygame.quit()