import pygame
import numpy as np
import sys

# Настройки окна
WIDTH, HEIGHT = 800, 600
FPS = 60


def create_test_image(w, h):
    """Генерирует тестовую текстуру (шахматная доска + круг), чтобы было видно искажения"""
    img = np.zeros((w, h, 3), dtype=np.uint8)
    for i in range(w):
        for j in range(h):
            if (i // 40 + j // 40) % 2 == 0:
                img[i, j] = [200, 200, 200]
            else:
                img[i, j] = [50, 50, 50]

    # Рисуем красный круг в центре
    Y, X = np.ogrid[:h, :w]
    dist = np.sqrt((X - h / 2) ** 2 + (Y - w / 2) ** 2)
    img[dist < min(w, h) / 3] = [200, 50, 50]
    return img


def warp_to_fixed_quad(img_array, dst_pts):
    """
    Выполняет точное обратное билинейное отображение в заданный 4-угольник
    dst_pts: 4 точки [Top-Left, Top-Right, Bottom-Right, Bottom-Left]
    """
    W_src, H_src, _ = img_array.shape

    # Находим ограничивающий прямоугольник (Bounding Box) целевой фигуры
    min_x = int(np.floor(np.min(dst_pts[:, 0])))
    max_x = int(np.ceil(np.max(dst_pts[:, 0])))
    min_y = int(np.floor(np.min(dst_pts[:, 1])))
    max_y = int(np.ceil(np.max(dst_pts[:, 1])))

    bw = max_x - min_x
    bh = max_y - min_y

    # Создаем сетку координат экрана внутри Bounding Box
    X_dst, Y_dst = np.mgrid[min_x:max_x, min_y:max_y]

    # --- МАТЕМАТИКА ОБРАТНОГО ОТОБРАЖЕНИЯ ---
    # Координаты углов: P0(TL), P1(TR), P2(BR), P3(BL)
    Ax, Ay = dst_pts[0]
    Bx, By = dst_pts[1] - dst_pts[0]
    Cx, Cy = dst_pts[3] - dst_pts[0]
    Dx, Dy = dst_pts[2] - dst_pts[1] - dst_pts[3] + dst_pts[0]

    dX = X_dst - Ax
    dY = Y_dst - Ay

    # Коэффициенты квадратного уравнения: a*u^2 + b*u + c = 0
    a = By * Dx - Bx * Dy
    b = dX * Dy - dY * Dx + By * Cx - Bx * Cy
    c = dX * Cy - dY * Cx

    # Игнорируем предупреждения деления на ноль, мы их обработаем масками
    with np.errstate(invalid='ignore', divide='ignore'):
        delta = b ** 2 - 4 * a * c
        valid_delta = delta >= 0

        u = np.full(X_dst.shape, -1.0)

        # Если a == 0 (аффинное преобразование, например ромб)
        if abs(a) < 1e-6:
            u[valid_delta] = -c[valid_delta] / b[valid_delta]
        else:
            # Если a != 0 (билинейное искажение, например трапеция)
            sqrt_delta = np.sqrt(delta[valid_delta])
            u1 = (-b[valid_delta] + sqrt_delta) / (2 * a)
            u2 = (-b[valid_delta] - sqrt_delta) / (2 * a)
            # Берем корень, который попадает в диапазон [0, 1]
            u[valid_delta] = np.where((u1 >= -0.001) & (u1 <= 1.001), u1, u2)

        # Находим координату v
        v = np.full(X_dst.shape, -1.0)
        denom_x = Cx + Dx * u
        denom_y = Cy + Dy * u

        use_x = np.abs(denom_x) > np.abs(denom_y)
        v[use_x] = (dX[use_x] - Bx * u[use_x]) / denom_x[use_x]
        v[~use_x] = (dY[~use_x] - By * u[~use_x]) / denom_y[~use_x]

    # Отсекаем пиксели, которые не принадлежат четырехугольнику
    valid_pixels = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)

    # Переводим нормализованные [0, 1] координаты в пиксели исходника
    X_src = u[valid_pixels] * (W_src - 1)
    Y_src = v[valid_pixels] * (H_src - 1)

    # --- БИЛИНЕЙНАЯ ИНТЕРПОЛЯЦИЯ ЦВЕТА ---
    x0 = np.floor(X_src).astype(int)
    y0 = np.floor(Y_src).astype(int)
    x1 = np.clip(x0 + 1, 0, W_src - 1)
    y1 = np.clip(y0 + 1, 0, H_src - 1)

    dx_color = (X_src - x0)[:, np.newaxis]
    dy_color = (Y_src - y0)[:, np.newaxis]

    C00 = img_array[x0, y0]
    C10 = img_array[x1, y0]
    C01 = img_array[x0, y1]
    C11 = img_array[x1, y1]

    # Смешиваем цвета
    C = (C00 * (1 - dx_color) * (1 - dy_color) +
         C10 * dx_color * (1 - dy_color) +
         C01 * (1 - dx_color) * dy_color +
         C11 * dx_color * dy_color)

    # Собираем итоговую картинку
    output = np.zeros((bw, bh, 3), dtype=np.uint8)
    output[valid_pixels] = C.astype(np.uint8)

    return output, min_x, min_y


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("9А: Билинейный варпинг (1-Оригинал, 2-Трапеция, 3-Ромб)")
    font = pygame.font.SysFont(None, 36)

    # Создаем исходное изображение 300x300
    img_array = create_test_image(300, 300)

    # Три фиксированных состояния (Вариант А)
    # Порядок точек: Top-Left, Top-Right, Bottom-Right, Bottom-Left
    shapes = {
        "1": {"name": "Оригинал (Прямоугольник)",
              "pts": np.array([[250, 150], [550, 150], [550, 450], [250, 450]], dtype=float)},
        "2": {"name": "Трапеция", "pts": np.array([[300, 150], [500, 150], [600, 450], [200, 450]], dtype=float)},
        "3": {"name": "Ромб", "pts": np.array([[400, 100], [600, 300], [400, 500], [200, 300]], dtype=float)}
    }

    current_shape = "1"

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.unicode in shapes:
                    current_shape = event.unicode

        screen.fill((30, 30, 30))

        # Получаем точки текущей фигуры и выполняем варпинг
        pts = shapes[current_shape]["pts"]
        warped_array, min_x, min_y = warp_to_fixed_quad(img_array, pts)

        # Рендерим массив Numpy в поверхность Pygame и рисуем
        surf = pygame.surfarray.make_surface(warped_array)
        screen.blit(surf, (min_x, min_y))

        # Отрисовка контура фигуры
        pygame.draw.polygon(screen, (0, 255, 0), pts, 2)

        # Инструкции
        text1 = font.render(shapes[current_shape]["name"], True, (255, 255, 255))
        text2 = font.render("Нажми 1, 2 или 3 для смены формы", True, (200, 200, 200))
        screen.blit(text1, (20, 20))
        screen.blit(text2, (20, 60))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()