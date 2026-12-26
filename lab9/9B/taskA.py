import pygame

pygame.init()

# =========================
# НАСТРОЙКИ
# =========================
WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Triangle Mesh Warping (2x2)")

clock = pygame.time.Clock()

# =========================
# ИЗОБРАЖЕНИЕ
# =========================
image = pygame.image.load("image.jpg").convert()
img_w, img_h = image.get_size()

# =========================
# 2x2 СЕТКА (4 точки управления)
# порядок:
# p0 --- p1
# |       |
# p2 --- p3
# =========================
quad = [
    [700, 150],              # p0
    [1000, 150],             # p1
    [700, 500],              # p2
    [1000, 500]              # p3
]

selected = 0  # можно двигать только одну точку

# =========================
# БАРИЦЕНТРИКА
# =========================
def barycentric(px, py, a, b, c):
    den = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1])
    if den == 0:
        return -1, -1, -1

    u = ((b[1]-c[1])*(px-c[0]) + (c[0]-b[0])*(py-c[1])) / den
    v = ((c[1]-a[1])*(px-c[0]) + (a[0]-c[0])*(py-c[1])) / den
    w = 1 - u - v
    return u, v, w

def inside(u, v, w):
    return u >= 0 and v >= 0 and w >= 0

# =========================
# СЕМПЛИНГ ТЕКСТУРЫ
# =========================
def sample(img, u, v):
    x = int(u * img_w)
    y = int(v * img_h)

    x = max(0, min(img_w - 1, x))
    y = max(0, min(img_h - 1, y))

    return img.get_at((x, y))

# =========================
# INVERSE TRIANGLE WARP
# =========================
def warp_triangles(src):
    dst = pygame.Surface((WIDTH, HEIGHT))
    dst.fill((30, 30, 30))

    p0, p1, p2, p3 = quad

    # 2 треугольника сетки 2x2
    triangles = [
        (p0, p1, p3),
        (p0, p3, p2)
    ]

    for y in range(0, HEIGHT, 2):
        for x in range(0, WIDTH, 2):

            for a, b, c in triangles:

                u, v, w = barycentric(x, y, a, b, c)

                if not inside(u, v, w):
                    continue

                color = sample(src, u, v)
                dst.set_at((x, y), color)
                break

    return dst

# =========================
# РЕНДЕР ОДИН РАЗ (ускорение)
# =========================
output = warp_triangles(image)

# =========================
# MAIN LOOP
# =========================
running = True
while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # -------------------------
        # ДВИЖЕНИЕ ТОЛЬКО ОДНОЙ ТОЧКИ
        # -------------------------
        elif event.type == pygame.MOUSEMOTION:
            if pygame.mouse.get_pressed()[0]:
                quad[selected][0], quad[selected][1] = event.pos
                output = warp_triangles(image)

        # выбор точки (фиксируем только одну)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                selected = 0
            elif event.key == pygame.K_2:
                selected = 1
            elif event.key == pygame.K_3:
                selected = 2
            elif event.key == pygame.K_4:
                selected = 3

    # =========================
    # ОТРИСОВКА
    # =========================
    screen.blit(output, (0, 0))

    # точки управления
    colors = [(255,0,0),(0,255,0),(0,0,255),(255,255,0)]

    for i, p in enumerate(quad):
        pygame.draw.circle(screen, colors[i], p, 8)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()