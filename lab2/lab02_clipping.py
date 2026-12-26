import pygame
import math
import random


from rasterizer import Rasterizer as rasterizer
from geometry import Geometry as geometry
from geometry import Vector2 as vector2

class Lab02:
    def __init__(self):
        self.SCREEN_WIDTH = 800
        self.SCREEN_HEIGHT = 600
        self.HALF_SCREEN_WIDTH = self.SCREEN_WIDTH // 2
        self.HALF_SCREEN_HEIGHT = self.SCREEN_HEIGHT // 2

        self.rects_A = []
        self.rects_B = []
        self.rects_C = []
        self.generate_rects_A()
        self.generate_rects_B()
        self.generate_rects_C()

        self.current_rects = []

        self.current_task = 'A'

        self.CLIP_WINDOW_P1_X = 200
        self.CLIP_WINDOW_P1_Y = 150
        self.CLIP_WINDOW_P2_X = 600
        self.CLIP_WINDOW_P2_Y = 450
        self.CLIP_WINDOW = [
            (self.CLIP_WINDOW_P1_X, self.CLIP_WINDOW_P1_Y),
            (self.CLIP_WINDOW_P1_X, self.CLIP_WINDOW_P2_Y),
            (self.CLIP_WINDOW_P2_X, self.CLIP_WINDOW_P2_Y),
            (self.CLIP_WINDOW_P2_X, self.CLIP_WINDOW_P1_Y),
        ]


    def on_enter(self):
        print("\n"
              "Задание 2. Отсечение (Clipping)\n"
              "Задачи:\n"
              "– Задача А: Прямоугольники смещены только по оси X/Y (концентрические квадраты). Отсечение алгоритмом Сазерленда-Коэна\n"
              "– Задача Б: Прямоугольники повернуты на случайный угол (вращение относительно своего центра). Отсечение алгоритмом Лианга-Барски (работает с любыми ориентациями).\n"
              "– Задача В: Прямоугольники имеют случайный радиус, случайный угол поворота и случайное смещение центра (хаотичное наложение). Дополнительно реализовать отсечение не только отрезков, но и заливку видимых частей прямоугольников с учетом отсечения."
              "\n")

    def generate_rects_A(self):
        for i in range(30):
            offset_x = i * 30 // 2
            offset_y = i * 20 // 2

            self.rects_A.append([
                (self.HALF_SCREEN_WIDTH - offset_x, self.HALF_SCREEN_HEIGHT + offset_y),
                (self.HALF_SCREEN_WIDTH + offset_x, self.HALF_SCREEN_HEIGHT + offset_y),
                (self.HALF_SCREEN_WIDTH + offset_x, self.HALF_SCREEN_HEIGHT - offset_y),
                (self.HALF_SCREEN_WIDTH - offset_x, self.HALF_SCREEN_HEIGHT - offset_y)
            ])

    def generate_rects_B(self):
        for i in range(30):
            offset_x = i * 30 // 2
            offset_y = i * 20 // 2

            angle = random.uniform(0, 2 * math.pi)
            p_window_center = (self.HALF_SCREEN_WIDTH, self.HALF_SCREEN_HEIGHT)

            self.rects_B.append([
                geometry.rotate_point((self.HALF_SCREEN_WIDTH - offset_x, self.HALF_SCREEN_HEIGHT + offset_y), p_window_center, angle),
                geometry.rotate_point((self.HALF_SCREEN_WIDTH + offset_x, self.HALF_SCREEN_HEIGHT + offset_y),p_window_center, angle),
                geometry.rotate_point((self.HALF_SCREEN_WIDTH + offset_x, self.HALF_SCREEN_HEIGHT - offset_y),p_window_center, angle),
                geometry.rotate_point((self.HALF_SCREEN_WIDTH - offset_x, self.HALF_SCREEN_HEIGHT - offset_y),p_window_center, angle)
            ])

    def generate_rects_C(self):
        for i in range(30):
            center_x = random.randint(1, self.SCREEN_WIDTH)
            center_y = random.randint(1, self.SCREEN_HEIGHT)

            offset_x = random.randint(10, self.HALF_SCREEN_WIDTH // 2)
            offset_y = random.randint(10, self.HALF_SCREEN_HEIGHT // 2)

            angle = random.uniform(0, 2 * math.pi)

            color = (random.randint(50, 255), random.randint(100, 255), random.randint(50, 255))

            points = [
                geometry.rotate_point((center_x - offset_x, center_y + offset_y), (center_x, center_y), angle),
                geometry.rotate_point((center_x + offset_x, center_y + offset_y), (center_x, center_y), angle),
                geometry.rotate_point((center_x + offset_x, center_y - offset_y), (center_x, center_y), angle),
                geometry.rotate_point((center_x - offset_x, center_y - offset_y), (center_x, center_y), angle)
            ]

            self.rects_C.append({"points": points, "color": color})

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if self.current_task == 'A':
                    self.rects_A.clear()
                    self.generate_rects_A()
                elif self.current_task == 'B':
                    self.rects_B.clear()
                    self.generate_rects_B()
                elif self.current_task == 'C':
                    self.rects_C.clear()
                    self.generate_rects_C()

            if event.key == pygame.K_a:
                self.current_task = 'A'
            elif event.key == pygame.K_b:
                self.current_task = 'B'
            elif event.key == pygame.K_c:
                self.current_task = 'C'
    def update(self,delta_time):
        pass
    def draw(self, surface):
        for i in range(4):
            p1 = self.CLIP_WINDOW[i]
            p2 = self.CLIP_WINDOW[(i + 1) % 4]
            self.draw_line(p1, p2, (255, 0, 0), surface)

        if self.current_task in ['A', 'B']:
            self.current_rects = self.rects_A if self.current_task == 'A' else self.rects_B
            for rect in self.current_rects:
                self.draw_rect_lines(rect, (255, 255, 255), surface)

        elif self.current_task == 'C':
            clip_box = (self.CLIP_WINDOW_P1_X, self.CLIP_WINDOW_P1_Y, self.CLIP_WINDOW_P2_X, self.CLIP_WINDOW_P2_Y)

            for rect_data in self.rects_C:
                points = rect_data["points"]
                color = rect_data["color"]

                clipped_poly = geometry.clip_polygon_sutherland_hodgman(points, clip_box)

                if clipped_poly and len(clipped_poly) >= 3:
                    boundary_color = (255, 255, 255)

                    temp_surf = pygame.Surface((surface.get_width(), surface.get_height()))
                    transparent_color = (1, 1, 1)
                    temp_surf.fill(transparent_color)
                    temp_surf.set_colorkey(transparent_color)

                    for i in range(len(clipped_poly)):
                        p1 = clipped_poly[i]
                        p2 = clipped_poly[(i + 1) % len(clipped_poly)]
                        self.draw_line(p1, p2, boundary_color, temp_surf)

                    cx = sum(p[0] for p in clipped_poly) / len(clipped_poly)
                    cy = sum(p[1] for p in clipped_poly) / len(clipped_poly)
                    cx_int, cy_int = int(cx), int(cy)

                    if 0 <= cx_int < temp_surf.get_width() and 0 <= cy_int < temp_surf.get_height():
                        if temp_surf.get_at((cx_int, cy_int))[:3] != boundary_color:
                            rasterizer.flood_fill(temp_surf, cx_int, cy_int, color, boundary_color)

                    surface.blit(temp_surf, (0, 0))

    def draw_rect_lines(self, points, color, surface):
        for i in range(4):
            p1 = points[i]
            p2 = points[(i + 1) % 4]

            cliped_line = None
            if self.current_task == 'A':
                cliped_line = geometry.clip_line_sutherland_cohen(
                    p1[0], p1[1], p2[0], p2[1],
                    self.CLIP_WINDOW_P1_X, self.CLIP_WINDOW_P1_Y,
                    self.CLIP_WINDOW_P2_X, self.CLIP_WINDOW_P2_Y
                )
            elif self.current_task == 'B':
                rMin = vector2(self.CLIP_WINDOW_P1_X, self.CLIP_WINDOW_P1_Y)
                rMax = vector2(self.CLIP_WINDOW_P2_X, self.CLIP_WINDOW_P2_Y)
                a = vector2(p1[0], p1[1])
                b = vector2(p2[0], p2[1])
                cliped_line = geometry.clip_liang_barsky(rMin, rMax, a, b)

            if cliped_line is not None:
                p1_clipped = (cliped_line[0], cliped_line[1])
                p2_clipped = (cliped_line[2], cliped_line[3])
                self.draw_line(p1_clipped, p2_clipped, color, surface)

    def draw_line(self, p1, p2, color, surface):
        p1_int = (int(round(p1[0])), int(round(p1[1])))
        p2_int = (int(round(p2[0])), int(round(p2[1])))

        points = rasterizer.line(p1_int[0], p1_int[1], p2_int[0], p2_int[1])
        for point in points:
            if 0 <= point[0] < surface.get_width() and 0 <= point[1] < surface.get_height():
                surface.set_at(point, color)