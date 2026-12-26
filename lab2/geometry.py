import math as m
import numpy as np

from math_utils import MathUtils as mu

class Vector2:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):
        return Vector2(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar):
        return self.__mul__(scalar)

class Geometry:
    @staticmethod
    def rotate_point(point, pivot, angle):
        vector = np.array([point[0], point[1], 1.0])

        Tma = mu.get_translation_matrix(-pivot[0], -pivot[1])
        Ra = mu.get_rotation_matrix(angle)
        Ta = mu.get_translation_matrix(pivot[0], pivot[1])

        Tmatrix = Tma @ Ra @ Ta

        result_vector = vector @ Tmatrix

        return result_vector[0], result_vector[1]

    @staticmethod
    #Алгоритм Сазерленда-Коэна
    def clip_line_sutherland_cohen(x1, y1, x2, y2, X1, Y1, X2, Y2):
        def outCode(x, y, X1, Y1, X2, Y2):
            code = 0
            #Слева от окна
            if (x < X1):
                code |= 0x01
            #Справа от окна
            if (y < Y1):
                code |= 0x02
            #Справа от окна
            if (x > X2):
                code |= 0x04
            #Снизу от окна
            if (y > Y2):
                code |= 0x08

            return code

        code1 = outCode(x1, y1, X1, Y1, X2, Y2)
        code2 = outCode(x2, y2, X1, Y1, X2, Y2)
        inside = (code1 | code2) == 0
        outside = (code1 & code2) != 0

        while not outside and not inside:
            if code1 == 0:
                x1, x2 = x2, x1
                y1, y2 = y2, y1
                code1, code2 = code2, code1
            if code1 & 0x01:
                y1 += (y2 - y1) * (X1 - x1) / (x2 - x1)
                x1 = X1
            elif code1 & 0x02:
                x1 += (x2 - x1) * (Y1 - y1) / (y2 - y1)
                y1 = Y1
            elif code1 & 0x04:
                y1 += (y2 - y1) * (X2 - x1) / (x2 - x1)
                x1 = X2
            elif code1 & 0x08:
                x1 += (x2 - x1) * (Y2 - y1) / (y2 - y1)
                y1 = Y2

            code1 = outCode(x1, y1, X1, Y1, X2, Y2)
            code2 = outCode(x2, y2, X1, Y1, X2, Y2)
            inside = (code1 | code2) == 0
            outside = (code1 & code2) != 0

        return None if outside else (x1, y1, x2, y2)
    #Алгоритм Лианга-Барски
    @staticmethod
    def clip_liang_barsky(rMin, rMax, a, b):
        EPS = 1e-6

        p = [0.0] * 4
        q = [0.0] * 4

        d = b - a
        t1 = 0.0
        t2 = 1.0

        p[0] = -d.x
        p[1] = d.x
        p[2] = -d.y
        p[3] = d.y
        q[0] = a.x - rMin.x
        q[1] = rMax.x - a.x
        q[2] = a.y - rMin.y
        q[3] = rMax.y - a.y

        for i in range(4):
            if m.fabs(p[i]) < EPS:
                if q[i] >= 0:
                    if i < 2:
                        if a.y < rMin.y:
                            a.y = rMin.y
                        if b.y > rMax.y:
                            b.y = rMax.y
                    if i > 1:
                        if a.x < rMin.x:
                            a.x = rMin.x
                        if b.x > rMax.x:
                            b.x = rMax.x

        for i in range(4):
            if m.fabs(p[i]) < EPS:
                continue

            temp = q[i] / p[i]

            if p[i] < 0:
                if t1 <= temp:
                    t1 = temp
            else:
                if t2 > temp:
                    t2 = temp

        if t1 >= t2:
            return None

        b = a + t2 * d
        a = a + t1 * d

        return (a.x, a.y, b.x, b.y)
    #Алгоритм Сазерленда-Ходжмана
    @staticmethod
    def clip_polygon_sutherland_hodgman(polygon, clip_box):
        xmin, ymin, xmax, ymax = clip_box

        def inside(p, edge):
            if edge == 0: return p[0] >= xmin
            if edge == 1: return p[0] <= xmax
            if edge == 2: return p[1] >= ymin
            if edge == 3: return p[1] <= ymax
            return False

        def intersect(s, q, edge):
            x1, y1 = s
            x2, y2 = q
            if edge == 0:
                x = xmin
                y = y1 + (y2 - y1) * (xmin - x1) / (x2 - x1)
            elif edge == 1:
                x = xmax
                y = y1 + (y2 - y1) * (xmax - x1) / (x2 - x1)
            elif edge == 2:
                y = ymin
                x = x1 + (x2 - x1) * (ymin - y1) / (y2 - y1)
            elif edge == 3:
                y = ymax
                x = x1 + (x2 - x1) * (ymax - y1) / (y2 - y1)
            return (x, y)

        output_list = polygon

        for edge in range(4):
            input_list = output_list
            output_list = []

            if not input_list:
                break

            s = input_list[-1]
            for q in input_list:
                if inside(q, edge):
                    if not inside(s, edge):
                        output_list.append(intersect(s, q, edge))
                    output_list.append(q)
                elif inside(s, edge):
                    output_list.append(intersect(s, q, edge))
                s = q

        return output_list