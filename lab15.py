import pygame
import math
import sys


class Vec3:
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

class HeightMap:
    def __init__(self):
        self.W = 0
        self.H = 0
        self.data = []

    def get(self, x, y):
        x = max(0, min(int(x), self.W - 1))
        y = max(0, min(int(y), self.H - 1))
        return self.data[y * self.W + x]

    #Генерация синтетического рельефа
    def generate_synthetic(self, w, h):
        self.W = w
        self.H = h
        self.data = [0.0] * (w * h)
        #Проход по всем пикселям карты
        for y in range(h):
            for x in range(w):
                #Нормализация
                fx = x / w
                fy = y / h
                #Генерация волн
                v = (0.5 * math.sin(fx * 6.28 * 2) * math.cos(fy * 6.28 * 2)
                     + 0.25 * math.sin(fx * 6.28 * 5 + 1) * math.sin(fy * 6.28 * 4)
                     + 0.15 * math.cos(fx * 6.28 * 8) * math.sin(fy * 6.28 * 7 + 0.5)
                     + 0.1 * math.sin(fx * 6.28 * 13 + fy * 6.28 * 11))
                self.data[y * w + x] = (v + 1.0) * 0.5

    def load_from_file(self, path):
        try:
            img = pygame.image.load(path)
            self.W, self.H = img.get_size()
            self.data = [0.0] * (self.W * self.H)

            # проход по пикселям изображения
            for y in range(self.H):
                y_idx = y * self.W
                for x in range(self.W):
                    c = img.get_at((x, y))
                    brightness = (c.r * 0.299 + c.g * 0.587 + c.b * 0.114) / 255.0
                    self.data[y_idx + x] = brightness
            return True
        except Exception:
            return False


STOPS = [
    (0.00, (15, 50, 80)),
    (0.15, (25, 90, 140)),
    (0.25, (50, 130, 180)),
    (0.30, (194, 178, 128)),
    (0.35, (85, 140, 50)),
    (0.45, (70, 160, 60)),
    (0.55, (90, 130, 50)),
    (0.65, (130, 115, 70)),
    (0.75, (120, 90, 60)),
    (0.85, (100, 80, 70)),
    (0.92, (180, 180, 180)),
    (1.00, (255, 255, 255)),
]


def height_color_natural(h):
    if h <= STOPS[0][0]: return STOPS[0][1]
    if h >= STOPS[-1][0]: return STOPS[-1][1]
    for i in range(1, len(STOPS)):
        if h <= STOPS[i][0]:
            #Это вычисление насколько далеко между двумя точками находится значение
            t = (h - STOPS[i - 1][0]) / (STOPS[i][0] - STOPS[i - 1][0])
            a, b = STOPS[i - 1][1], STOPS[i][1]
            return (
                int(a[0] + t * (b[0] - a[0])),
                int(a[1] + t * (b[1] - a[1])),
                int(a[2] + t * (b[2] - a[2]))
            )
    return STOPS[-1][1]


def height_color_monochrome(h):
    return (150, 150, 150)


# Структура полигональной сетки
class Mesh:
    def __init__(self):
        self.verts = []
        self.triIdx = []
        self.colors = []
        self.gridW = 0
        self.gridH = 0

    #Читает карту высот, cоздаёт вершины, назначает цвета,cтроит треугольники
    def build(self, hm, height_scale, height_exp, smoothed, use_natural_colors, cell_size=1.0):
        self.gridW = hm.W
        self.gridH = hm.H
        self.verts = []
        self.colors = []

        offX = (self.gridW - 1) * cell_size * 0.5
        offZ = (self.gridH - 1) * cell_size * 0.5

        #Проход по всем пикселям heightmap
        for y in range(self.gridH):
            for x in range(self.gridW):
                if smoothed:
                    sum_h = (hm.get(x, y) + hm.get(x - 1, y) + hm.get(x + 1, y) +
                             hm.get(x, y - 1) + hm.get(x, y + 1))
                    h = sum_h / 5.0
                else:
                    h = hm.get(x, y)

                raised = (h ** height_exp) * height_scale
                self.verts.append(Vec3(x * cell_size - offX, -raised, y * cell_size - offZ))

                if use_natural_colors:
                    self.colors.append(height_color_natural(h))
                else:
                    self.colors.append(height_color_monochrome(h))

        self.triIdx = []
        for y in range(self.gridH - 1):
            for x in range(self.gridW - 1):
                tl = y * self.gridW + x
                tr = tl + 1
                bl = tl + self.gridW
                br = bl + 1
                # Триангуляция регулярной сетки
                self.triIdx.extend([tl, tr, bl])
                self.triIdx.extend([tr, br, bl])


# Рендеринг 3D сцены
def render_mesh(window, mesh, angleX, angleY, zoom, fov, mode):
    W, h_win = window.get_size()
    cx, cy = W * 0.5, h_win * 0.5
    cx_rot, sx_rot = math.cos(angleX), math.sin(angleX)
    cy_rot, sy_rot = math.cos(angleY), math.sin(angleY)
    fov_25 = fov * 2.5

    #  Трансформация и проекция вершин
    screen_coords = []
    for v in mesh.verts:
        # Масштаб (Zoom)
        vx, vy, vz = v.x * zoom, v.y * zoom, v.z * zoom

        # Поворот вокруг X (rotX)
        t_vy = vy * cx_rot - vz * sx_rot
        t_vz = vy * sx_rot + vz * cx_rot
        vy, vz = t_vy, t_vz

        # Поворот вокруг Y (rotY)
        t_vx = vx * cy_rot + vz * sy_rot
        t_vz = -vx * sy_rot + vz * cy_rot
        vx, vz = t_vx, t_vz

        # Смещение камеры вглубь сцены
        vz += fov_25
        z_proj = vz if vz > 0.001 else 0.001

        # Перспективная проекция
        scale = fov / z_proj
        screen_coords.append((cx + vx * scale, cy + vy * scale, vz))

    tri_idx = mesh.triIdx
    colors = mesh.colors

    if mode == "Solid":
        # Алгоритм художника (Z-сортировка) для устранения артефактов наложения
        tris_to_draw = []
        for i in range(0, len(tri_idx), 3):
            i0, i1, i2 = tri_idx[i], tri_idx[i + 1], tri_idx[i + 2]
            p0, p1, p2 = screen_coords[i0], screen_coords[i1], screen_coords[i2]

            # Средняя глубина треугольника
            avg_z = p0[2] + p1[2] + p2[2]
            c0, c1, c2 = colors[i0], colors[i1], colors[i2]
            avg_c = (
                (c0[0] + c1[0] + c2[0]) // 3,
                (c0[1] + c1[1] + c2[1]) // 3,
                (c0[2] + c1[2] + c2[2]) // 3
            )
            tris_to_draw.append((avg_z, (p0[0], p0[1]), (p1[0], p1[1]), (p2[0], p2[1]), avg_c))

        # Сортируем от дальних к ближним
        tris_to_draw.sort(key=lambda t: t[0], reverse=True)
        for _, p0, p1, p2, color in tris_to_draw:
            pygame.draw.polygon(window, color, [p0, p1, p2])

    else:  # Wireframe режим
        for i in range(0, len(tri_idx), 3):
            i0, i1, i2 = tri_idx[i], tri_idx[i + 1], tri_idx[i + 2]
            p0 = (screen_coords[i0][0], screen_coords[i0][1])
            p1 = (screen_coords[i1][0], screen_coords[i1][1])
            p2 = (screen_coords[i2][0], screen_coords[i2][1])
            c = colors[i0]
            pygame.draw.line(window, c, p0, p1)
            pygame.draw.line(window, c, p1, p2)
            pygame.draw.line(window, c, p2, p0)


def draw_hud(window, font, mode_str, h_scale, h_exp, smoothed):
    info_lines = [
        f"Режим: {mode_str}",
        f"Масштаб высот (+/-): {int(h_scale)}",
        f"Экспонента (9/0): {h_exp:.2f}",
        f"Сглаживание (S): {'ВКЛ' if smoothed else 'ВЫКЛ'}",
        "Мышь: поворот | Колесо: зум"
    ]
    y_offset = 8
    for line in info_lines:
        shadow = font.render(line, True, (0, 0, 0, 160))
        window.blit(shadow, (9, y_offset + 1))
        text = font.render(line, True, (220, 220, 220))
        window.blit(text, (8, y_offset))
        y_offset += 18


def run_viewer(hm, init_mode, allow_smoothing, allow_camera, use_natural_colors, initial_zoom):
    pygame.init()
    window = pygame.display.set_mode((800, 800))
    pygame.display.set_caption("Landscape Viewer")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 14, bold=True)

    angleX = 0.5
    angleY = 0.3
    zoom = initial_zoom
    fov = 400.0
    height_scale = 20.0
    height_exp = 1.0
    smoothed = False
    mode = init_mode

    dragging = False
    last_mouse = (0, 0)
    mesh = Mesh()

    def rebuild_mesh():
        # Ограничение детализации LOD, чтобы CPU рендеринг работал плавно
        step = max(1, min(hm.W, hm.H) // 60)
        sub = HeightMap()
        sub.W = hm.W // step
        sub.H = hm.H // step
        sub.data = [0.0] * (sub.W * sub.H)
        for y in range(sub.H):
            for x in range(sub.W):
                sub.data[y * sub.W + x] = hm.get(x * step, y * step)
        mesh.build(sub, height_scale, height_exp, smoothed, use_natural_colors, 1.0)

    rebuild_mesh()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_1:
                    mode = "Wire"
                elif event.key == pygame.K_2:
                    mode = "Solid"
                elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    height_scale += 2.0
                    rebuild_mesh()
                elif event.key in (pygame.K_MINUS, pygame.K_MINUS, pygame.K_KP_MINUS):
                    height_scale = max(1.0, height_scale - 2.0)
                    rebuild_mesh()
                elif event.key == pygame.K_9:
                    height_exp = max(0.2, height_exp - 0.1)
                    rebuild_mesh()
                elif event.key == pygame.K_0:
                    height_exp += 0.1
                    rebuild_mesh()
                elif event.key == pygame.K_s:
                    if allow_smoothing:
                        smoothed = not smoothed
                        rebuild_mesh()

            if allow_camera:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # ЛКМ нажата
                        dragging = True
                        last_mouse = event.pos
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        dragging = False
                elif event.type == pygame.MOUSEMOTION:
                    if dragging:
                        cur_x, cur_y = event.pos
                        dx = cur_x - last_mouse[0]
                        dy = cur_y - last_mouse[1]
                        angleY += dx * 0.005
                        angleX += dy * 0.005
                        angleX = max(-1.5, min(angleX, 1.5))  # Ограничение инверсии камеры
                        last_mouse = event.pos
                elif event.type == pygame.MOUSEWHEEL:
                    if event.y > 0:  # Скролл вверх
                        zoom *= 1.1
                    elif event.y < 0:  # Скролл вниз
                        zoom *= 0.9
                    zoom = max(0.5, min(zoom, 100.0))

        window.fill((20, 25, 35))
        render_mesh(window, mesh, angleX, angleY, zoom, fov, mode)
        draw_hud(window, font, mode, height_scale, height_exp, smoothed)
        pygame.display.flip()
        clock.tick(60)

    pygame.display.quit()

def main():
    hm = HeightMap()
    hm_loaded = False

    def prepare_height_map():
        nonlocal hm_loaded
        if hm_loaded: return
        path = "image11.jpg"
        if hm.load_from_file(path):
            print(f"Карта загружена: {hm.W}×{hm.H} пикселей\n")
        else:
            hm.generate_synthetic(64, 64)
        hm_loaded = True

    stop = False
    while not stop:
        print("1 - Проволочный режим")
        print("2 - Управление камерой")
        print("3 - Сглаживание ландшафта")
        print("4 - Выход")
        answer = input("Введите ответ: ").strip()

        if answer == "1":
            prepare_height_map()
            print("Проволочный режим [1] | Сплошные треугольники [2]")
            run_viewer(hm, "Wire", False, False, False, 24.0)
        elif answer == "2":
            prepare_height_map()
            print("Поворот [ЛКМ] | Масштабирование [Колесо]")
            run_viewer(hm, "Solid", False, True, True, 8.0)
        elif answer == "3":
            prepare_height_map()
            print("Сглаживание [S] | Высота [+/-] | Экспонента [9/0] | ESC - выход")
            run_viewer(hm, "Solid", True, True, True, 8.0)
        elif answer == "4":
            stop = True
        else:
            print(" НЕВЕРНЫЙ ВАРИАНТ ОТВЕТА ")


if __name__ == "__main__":
    main()