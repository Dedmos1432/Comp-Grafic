import pygame
import numpy as np
import sys

# Настройки окна
WIDTH, HEIGHT = 800, 600
FPS = 60


def create_test_image(w, h):
    """Генерирует тестовую шахматную текстуру, если нет своей картинки"""
    img = np.zeros((w, h, 3), dtype=np.uint8)
    for i in range(w):
        for j in range(h):
            if (i // 30 + j // 30) % 2 == 0:
                img[i, j] = [200, 50, 50]  # Красные квадраты
            else:
                img[i, j] = [50, 50, 200]  # Синие квадраты
    # Рисуем белую рамку для наглядности границ
    img[0:5, :] = img[-5:, :] = img[:, 0:5] = img[:, -5:] = [255, 255, 255]
    return img


def get_bilinear_coefficients(src_pts, dst_pts):
    """
    Находит коэффициенты билинейного преобразования (обратного отображения).
    Мы ищем маппинг из экрана (dst) в исходник (src):
    U_src = c0 + c1*X + c2*Y + c3*X*Y
    V_src = d0 + d1*X + d2*Y + d3*X*Y
    """
    A = []
    for pt in dst_pts:
        x, y = pt
        A.append([1, x, y, x * y])

    A = np.array(A)
    U = src_pts[:, 0]
    V = src_pts[:, 1]

    try:
        # Решаем СЛАУ для X и Y
        c = np.linalg.solve(A, U)
        d = np.linalg.solve(A, V)
        return c, d
    except np.linalg.LinAlgError:
        return None, None


def process_warping(img_array, dst_pts, src_pts, screen_w, screen_h):
    """Основной алгоритм: Обратное отображение + Билинейная интерполяция цвета"""
    # 1. Получаем коэффициенты обратного преобразования
    c, d = get_bilinear_coefficients(src_pts, dst_pts)
    output = np.zeros((screen_w, screen_h, 3), dtype=np.uint8)

    if c is None or d is None:
        return output

    # 2. Создаем сетку координат экрана (Inverse Mapping: идем по пикселям экрана)
    X_dst, Y_dst = np.mgrid[0:screen_w, 0:screen_h]

    # 3. Вычисляем, откуда (из каких координат исходника) брать цвет
    X_src = c[0] + c[1] * X_dst + c[2] * Y_dst + c[3] * X_dst * Y_dst
    Y_src = d[0] + d[1] * X_dst + d[2] * Y_dst + d[3] * X_dst * Y_dst

    W_src, H_src, _ = img_array.shape

    # 4. Отсекаем пиксели, которые не попали в исходную картинку (чтобы не было ошибок индекса)
    valid = (X_src >= 0) & (X_src < W_src - 1) & (Y_src >= 0) & (Y_src < H_src - 1)

    X_valid = X_src[valid]
    Y_valid = Y_src[valid]

    if len(X_valid) == 0:
        return output

    # 5. БИЛИНЕЙНАЯ ИНТЕРПОЛЯЦИЯ ЦВЕТА
    # Находим 4 соседних целых пикселя (x0, y0), (x1, y0), (x0, y1), (x1, y1)
    x0 = np.floor(X_valid).astype(int)
    y0 = np.floor(Y_valid).astype(int)
    x1 = x0 + 1
    y1 = y0 + 1

    # Дробные части (веса)
    dx = X_valid - x0
    dy = Y_valid - y0

    dx = dx[:, np.newaxis]
    dy = dy[:, np.newaxis]

    # Берем цвета 4-х соседей
    C00 = img_array[x0, y0]
    C10 = img_array[x1, y0]
    C01 = img_array[x0, y1]
    C11 = img_array[x1, y1]

    # Смешиваем цвета согласно формуле билинейной интерполяции
    C = (C00 * (1 - dx) * (1 - dy) +
         C10 * dx * (1 - dy) +
         C01 * (1 - dx) * dy +
         C11 * dx * dy)

    # Записываем вычисленные цвета в итоговый массив
    output[valid] = C.astype(np.uint8)

    return output


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Билинейный варпинг с обратным отображением")
    clock = pygame.time.Clock()

    # Подготавливаем изображение (Pygame использует формат (Width, Height, 3))
    # Если хочешь загрузить свою картинку:
    # img_surf = pygame.image.load("твоя_картинка.jpg").convert()
    # img_array = pygame.surfarray.pixels3d(img_surf)
    img_array = create_test_image(300, 300)
    W_src, H_src, _ = img_array.shape

    # Исходные координаты углов картинки (Прямоугольник)
    src_pts = np.array([
        [0, 0],
        [W_src, 0],
        [0, H_src],
        [W_src, H_src]
    ], dtype=np.float32)

    # Точки на экране, за которые мы будем тянуть (Четырехугольник)
    offset_x, offset_y = 250, 150
    dst_pts = np.array([
        [offset_x, offset_y],
        [offset_x + W_src, offset_y],
        [offset_x, offset_y + H_src],
        [offset_x + W_src, offset_y + H_src]
    ], dtype=np.float32)

    drag_idx = None
    radius = 10

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    mx, my = event.pos
                    # Проверяем, попали ли в какую-то точку
                    for i, pt in enumerate(dst_pts):
                        if (mx - pt[0]) ** 2 + (my - pt[1]) ** 2 <= radius ** 2:
                            drag_idx = i
                            break

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    drag_idx = None

            elif event.type == pygame.MOUSEMOTION:
                if drag_idx is not None:
                    dst_pts[drag_idx] = event.pos

        # Выполняем рендеринг (магию варпинга)
        warped_array = process_warping(img_array, dst_pts, src_pts, WIDTH, HEIGHT)

        # Отрисовка
        screen.fill((30, 30, 30))  # Темно-серый фон

        # Переносим пиксели на экран Pygame
        pygame.surfarray.blit_array(screen, warped_array)

        # Рисуем контрольные точки для управления
        for pt in dst_pts:
            pygame.draw.circle(screen, (0, 255, 0), (int(pt[0]), int(pt[1])), radius)
            pygame.draw.circle(screen, (255, 255, 255), (int(pt[0]), int(pt[1])), radius, 2)

        pygame.display.flip()
        clock.tick(FPS)
        pygame.display.set_caption(f"Билинейный варпинг | FPS: {int(clock.get_fps())}")

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()