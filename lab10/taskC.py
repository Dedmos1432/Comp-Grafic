import pygame
import sys
import math
from PIL import Image, ImageDraw
pygame.init()
IMAGE_1_PATH = "images1.jpg"
IMAGE_2_PATH = "images2.jpg"
GIF_PATH = "morphing_contour.gif"

IMG_W = 600
IMG_H = 350

WIN_W = 900
WIN_H = 520

POINT_COUNT = 50
FRAME_COUNT = 60
GIF_DURATION = 40

screen = pygame.display.set_mode((WIN_W, WIN_H))
pygame.display.set_caption("Morphing по контурам")
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 22)

BG = (20, 20, 28)
WHITE = (240, 240, 240)
RED = (255, 80, 80)
GREEN = (80, 255, 120)

def load_image(path):
    img = Image.open(path).convert("RGB")
    img = img.resize((IMG_W, IMG_H))
    return img

def pil_to_surface(img):
    return pygame.image.fromstring(img.tobytes(), img.size, "RGB")


def lerp(a, b, t):
    return (1 - t) * a + t * b


def lerp_point(p1, p2, t):
    return (lerp(p1[0], p2[0], t), lerp(p1[1], p2[1], t))


def distance(p1, p2):
    return math.sqrt((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2)


def contour_length(points):
    total = 0
    for i in range(len(points)):
        total += distance(points[i], points[(i + 1) % len(points)])
    return total


def resample_contour(points, count):
    result = []
    total_len = contour_length(points)
    step = total_len / count

    current_i = 0
    current_p = points[0]
    next_p = points[1]
    segment_len = distance(current_p, next_p)
    passed = 0

    result.append(points[0])

    for k in range(1, count):
        target = k * step

        while passed + segment_len < target:
            passed += segment_len
            current_i = (current_i + 1) % len(points)
            current_p = points[current_i]
            next_p = points[(current_i + 1) % len(points)]
            segment_len = distance(current_p, next_p)

        local_t = (target - passed) / segment_len
        result.append(lerp_point(current_p, next_p, local_t))

    return result


def center_of(points):
    x = sum(p[0] for p in points) / len(points)
    y = sum(p[1] for p in points) / len(points)
    return (x, y)


def build_mesh(points):
    center = center_of(points)
    mesh_points = [center] + points

    triangles = []

    for i in range(len(points)):
        a = 0
        b = i + 1
        c = ((i + 1) % len(points)) + 1
        triangles.append((a, b, c))

    return mesh_points, triangles


def triangle_area(tri):
    p1, p2, p3 = tri

    return abs(
        (p2[0] - p1[0]) * (p3[1] - p1[1])
        - (p3[0] - p1[0]) * (p2[1] - p1[1])
    ) / 2


def affine_coefficients(src, dst):
    import numpy as np

    matrix = []
    vector = []

    for i in range(3):
        xd, yd = dst[i]
        xs, ys = src[i]

        matrix.append([xd, yd, 1, 0, 0, 0])
        matrix.append([0, 0, 0, xd, yd, 1])

        vector.append(xs)
        vector.append(ys)

    matrix = np.array(matrix, dtype=float)
    vector = np.array(vector, dtype=float)

    return np.linalg.solve(matrix, vector)


def warp_image(image, src_points, dst_points, triangles, base):
    result = base.copy()

    for tr in triangles:
        src_tri = [src_points[tr[0]], src_points[tr[1]], src_points[tr[2]]]
        dst_tri = [dst_points[tr[0]], dst_points[tr[1]], dst_points[tr[2]]]

        if triangle_area(src_tri) < 1 or triangle_area(dst_tri) < 1:
            continue

        min_x = int(max(min(p[0] for p in dst_tri), 0))
        max_x = int(min(max(p[0] for p in dst_tri), IMG_W - 1))
        min_y = int(max(min(p[1] for p in dst_tri), 0))
        max_y = int(min(max(p[1] for p in dst_tri), IMG_H - 1))

        w = max_x - min_x + 1
        h = max_y - min_y + 1

        if w <= 0 or h <= 0:
            continue

        a, b, c, d, e, f = affine_coefficients(src_tri, dst_tri)

        coeff = (
            a,
            b,
            a * min_x + b * min_y + c,
            d,
            e,
            d * min_x + e * min_y + f
        )

        patch = image.transform(
            (w, h),
            Image.Transform.AFFINE,
            coeff,
            resample=Image.Resampling.BICUBIC
        )

        mask = Image.new("L", (w, h), 0)
        draw = ImageDraw.Draw(mask)

        local_tri = [
            (dst_tri[0][0] - min_x, dst_tri[0][1] - min_y),
            (dst_tri[1][0] - min_x, dst_tri[1][1] - min_y),
            (dst_tri[2][0] - min_x, dst_tri[2][1] - min_y)
        ]

        draw.polygon(local_tri, fill=255)
        result.paste(patch, (min_x, min_y), mask)

    return result


def build_frame(img1, img2, mesh1, mesh2, triangles, t):
    middle = []

    for i in range(len(mesh1)):
        middle.append(lerp_point(mesh1[i], mesh2[i], t))

    base = Image.blend(img1, img2, t)

    w1 = warp_image(img1, mesh1, middle, triangles, base)
    w2 = warp_image(img2, mesh2, middle, triangles, base)

    return Image.blend(w1, w2, t)


def generate_gif(img1, img2, contour1, contour2):
    contour1 = resample_contour(contour1, POINT_COUNT)
    contour2 = resample_contour(contour2, POINT_COUNT)

    mesh1, triangles = build_mesh(contour1)
    mesh2, _ = build_mesh(contour2)

    frames = []

    for i in range(FRAME_COUNT):
        t = i / (FRAME_COUNT - 1)
        frame = build_frame(img1, img2, mesh1, mesh2, triangles, t)
        frames.append(frame)

    frames[0].save(
        GIF_PATH,
        save_all=True,
        append_images=frames[1:],
        duration=GIF_DURATION,
        loop=0
    )

    return frames
def draw_interface(surface, points):
    screen.fill(BG)

    x = (WIN_W - IMG_W) // 2
    y = 80

    screen.blit(surface, (x, y))

    for p in points:
        pygame.draw.circle(screen, RED, (int(p[0] + x), int(p[1] + y)), 4)

    if len(points) > 1:
        shifted = [(int(p[0] + x), int(p[1] + y)) for p in points]
        pygame.draw.lines(screen, GREEN, False, shifted, 2)


    pygame.display.flip()


def show_animation(frames):
    surfaces = [pil_to_surface(frame) for frame in frames]
    index = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        screen.fill(BG)

        x = (WIN_W - IMG_W) // 2
        y = 80

        screen.blit(surfaces[index], (x, y))


        pygame.display.flip()

        index += 1

        if index >= len(surfaces):
            index = 0

        clock.tick(25)


def select_contour(surface):
    points = []

    while True:
        draw_interface(surface, points)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    x0 = (WIN_W - IMG_W) // 2
                    y0 = 80

                    x, y = event.pos

                    if x0 <= x < x0 + IMG_W and y0 <= y < y0 + IMG_H:
                        points.append((x - x0, y - y0))

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if len(points) >= 5:
                        return points

        clock.tick(60)
def main():
    img1 = load_image(IMAGE_1_PATH)
    img2 = load_image(IMAGE_2_PATH)

    surface1 = pil_to_surface(img1)
    surface2 = pil_to_surface(img2)

    contour1 = select_contour(surface1)
    contour2 = select_contour(surface2)

    frames = generate_gif(img1, img2, contour1, contour2)

    show_animation(frames)
if __name__ == "__main__":
    main()