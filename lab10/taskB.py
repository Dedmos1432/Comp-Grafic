import pygame
import sys
import numpy as np
from PIL import Image, ImageDraw


pygame.init()

IMAGE_1_PATH = "images1.jpg"
IMAGE_2_PATH = "images2.jpg"
GIF_PATH = "morphing_result.gif"

IMG_WIDTH = 600
IMG_HEIGHT = 350

WINDOW_WIDTH = 900
WINDOW_HEIGHT = 520

FRAME_COUNT = 60
GIF_DURATION = 40

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Morphing двух растровых изображений")
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 24)
small_font = pygame.font.SysFont("arial", 18)

TEXT_COLOR = (240, 240, 240)
BACKGROUND = (20, 20, 28)


src_key_points = [
    (250, 55),
    (350, 55),
    (210, 120),
    (390, 120),
    (300, 260),
    (260, 130),
    (340, 130),
    (300, 165),
    (265, 210),
    (335, 210),
    (300, 195),
    (300, 230)
]

dst_key_points = [
    (250, 55),
    (350, 55),
    (134, 125),
    (390, 125),
    (331, 270),
    (102, 132),
    (240, 125),
    (130, 110),
    (165, 215),
    (335, 215),
    (321, 240),
    (100, 235)
]


corner_points = [
    (0, 0),
    (IMG_WIDTH - 1, 0),
    (IMG_WIDTH - 1, IMG_HEIGHT - 1),
    (0, IMG_HEIGHT - 1)
]


src_points = corner_points + src_key_points
dst_points = corner_points + dst_key_points


triangles = [
    (0, 1, 4),
    (1, 5, 4),
    (1, 3, 5),
    (3, 7, 5),
    (3, 2, 7),
    (2, 8, 7),
    (2, 0, 8),
    (0, 4, 8),
    (4, 5, 9),
    (4, 9, 6),
    (5, 7, 10),
    (5, 10, 9),
    (7, 14, 10),
    (7, 11, 14),
    (8, 6, 13),
    (8, 13, 12),
    (6, 9, 13),
    (9, 10, 13),
    (10, 14, 13),
    (12, 13, 15),
    (13, 14, 15),
    (8, 12, 15),
    (11, 7, 8),
    (7, 11, 10),
    (10, 11, 14),
    (11, 15, 14)
]


def load_image(path):
    image = Image.open(path).convert("RGB")
    image = image.resize((IMG_WIDTH, IMG_HEIGHT))
    return image


def lerp(a, b, t):
    return (1 - t) * a + t * b


def lerp_point(p1, p2, t):
    x = lerp(p1[0], p2[0], t)
    y = lerp(p1[1], p2[1], t)
    return (x, y)


def build_middle_points(points1, points2, t):
    result = []

    for i in range(len(points1)):
        point = lerp_point(points1[i], points2[i], t)
        result.append(point)

    return result


def triangle_area(triangle):
    p1 = triangle[0]
    p2 = triangle[1]
    p3 = triangle[2]

    area = abs(
        (p2[0] - p1[0]) * (p3[1] - p1[1])
        -
        (p3[0] - p1[0]) * (p2[1] - p1[1])
    ) / 2

    return area


def affine_coefficients(src_triangle, dst_triangle):
    matrix = []
    vector = []

    for i in range(3):
        x_dst, y_dst = dst_triangle[i]
        x_src, y_src = src_triangle[i]

        matrix.append([x_dst, y_dst, 1, 0, 0, 0])
        matrix.append([0, 0, 0, x_dst, y_dst, 1])

        vector.append(x_src)
        vector.append(y_src)

    matrix = np.array(matrix, dtype=np.float64)
    vector = np.array(vector, dtype=np.float64)

    result = np.linalg.solve(matrix, vector)

    return result


def warp_image(image, source_points, destination_points, base_image):
    result = base_image.copy()

    for triangle in triangles:
        src_triangle = [
            source_points[triangle[0]],
            source_points[triangle[1]],
            source_points[triangle[2]]
        ]

        dst_triangle = [
            destination_points[triangle[0]],
            destination_points[triangle[1]],
            destination_points[triangle[2]]
        ]

        if triangle_area(src_triangle) < 1:
            continue

        if triangle_area(dst_triangle) < 1:
            continue

        min_x = int(max(min(p[0] for p in dst_triangle), 0))
        max_x = int(min(max(p[0] for p in dst_triangle), IMG_WIDTH - 1))
        min_y = int(max(min(p[1] for p in dst_triangle), 0))
        max_y = int(min(max(p[1] for p in dst_triangle), IMG_HEIGHT - 1))

        width = max_x - min_x + 1
        height = max_y - min_y + 1

        if width <= 0 or height <= 0:
            continue

        coeff = affine_coefficients(src_triangle, dst_triangle)

        a, b, c, d, e, f = coeff

        local_coeff = (
            a,
            b,
            a * min_x + b * min_y + c,
            d,
            e,
            d * min_x + e * min_y + f
        )

        warped_patch = image.transform(
            (width, height),
            Image.Transform.AFFINE,
            local_coeff,
            resample=Image.Resampling.BICUBIC
        )

        mask = Image.new("L", (width, height), 0)
        draw = ImageDraw.Draw(mask)

        local_triangle = [
            (dst_triangle[0][0] - min_x, dst_triangle[0][1] - min_y),
            (dst_triangle[1][0] - min_x, dst_triangle[1][1] - min_y),
            (dst_triangle[2][0] - min_x, dst_triangle[2][1] - min_y)
        ]

        draw.polygon(local_triangle, fill=255)

        result.paste(warped_patch, (min_x, min_y), mask)

    return result


def build_morph_frame(image1, image2, t):
    middle_points = build_middle_points(src_points, dst_points, t)

    base_frame = Image.blend(image1, image2, t)

    warped_1 = warp_image(image1, src_points, middle_points, base_frame)
    warped_2 = warp_image(image2, dst_points, middle_points, base_frame)

    frame = Image.blend(warped_1, warped_2, t)

    return frame


def pil_to_pygame(image):
    image = image.convert("RGB")
    data = image.tobytes()
    surface = pygame.image.fromstring(data, image.size, "RGB")
    return surface


def generate_frames(image1, image2):
    frames = []

    for i in range(FRAME_COUNT):
        t = i / (FRAME_COUNT - 1)
        frame = build_morph_frame(image1, image2, t)
        frames.append(frame)

    return frames


def save_gif(frames):
    frames[0].save(
        GIF_PATH,
        save_all=True,
        append_images=frames[1:],
        duration=GIF_DURATION,
        loop=0
    )
def main():
    image1 = load_image(IMAGE_1_PATH)
    image2 = load_image(IMAGE_2_PATH)

    frames = generate_frames(image1, image2)
    save_gif(frames)

    pygame_frames = []

    for frame in frames:
        surface = pil_to_pygame(frame)
        pygame_frames.append(surface)

    frame_index = 0
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill(BACKGROUND)

        current_surface = pygame_frames[frame_index]

        x = (WINDOW_WIDTH - IMG_WIDTH) // 2
        y = 90

        screen.blit(current_surface, (x, y))


        pygame.display.flip()

        frame_index += 1

        if frame_index >= len(pygame_frames):
            frame_index = 0

        clock.tick(25)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()