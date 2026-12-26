import pygame

class Rasterizer:
    @staticmethod
    def line(x1, y1, x2, y2):
        path = []

        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x2 >= x1 else -1
        sy = 1 if y2 >= y1 else -1

        if dy <= dx:
            d = (dy << 1) - dx
            d1 = dy << 1
            d2 = (dy - dx) << 1

            path.append( (x1, y1) )

            x = x1
            y = y1

            for i in range(1, dx + 1):
                x += sx

                if d > 0:
                    d += d2
                    y += sy
                else:
                    d += d1

                path.append( (x, y) )
        else:
            d = (dx << 1) - dy
            d1 = dx << 1
            d2 = (dx - dy) << 1

            path.append( (x1, y1) )

            x = x1
            y = y1

            for i in range(1, dy + 1):
                y += sy

                if d > 0:
                    d += d2
                    x += sx
                else:
                    d += d1

                path.append( (x, y) )

        return path

    @staticmethod
    def wu_line(x1, y1, x2, y2):
        def round(x):
            return int(x + 0.5)

        def fpart(x):
            return x % 1

        def add_point(x, y, intensity):
            if steep:
                points.append( (y, x, intensity) )
            else:
                points.append( (x, y, intensity) )

        points = []
        steep = False

        if abs(y2 - y1) > abs(x2 - x1):
            x1, y1 = y1, x1
            x2, y2 = y2, x2
            steep = True

        if x2 < x1:
            x1, x2 = x2, x1
            y1, y2 = y2, y1

        dx = x2 - x1
        dy = y2 - y1
        gradient = dy / dx

        xend = round(x1)
        yend = y1 + gradient * (xend - x1)
        xgap = 1 - fpart(x1 + 0.5)
        xpxl1 = xend
        ypxl1 = int(yend)

        add_point(xpxl1, ypxl1, (1 - fpart(yend)) * xgap)
        add_point(xpxl1, ypxl1 + 1, fpart(yend) * xgap)

        intery = yend + gradient

        xend = round(x2)
        yend = y2 + gradient * (xend - x2)
        xgap = fpart(x2 + 0.5)
        xpxl2 = xend
        ypxl2 = int(yend)

        add_point(xpxl2, ypxl2, (1 - fpart(yend)) * xgap)
        add_point(xpxl2, ypxl2 + 1, fpart(yend) * xgap)

        for x in range(xpxl1 + 1, xpxl2):
            add_point(x, int(intery), 1 - fpart(intery))
            add_point(x, int(intery) + 1, fpart(intery))
            intery = intery + gradient

        return points

    @staticmethod
    def flood_fill(surface, start_x, start_y, fill_color, boundary_color):
        def in_screen(x=None, y=None):
            if x is None and y is None: return None

            if y is None:
                return 0 <= x < screen_width
            elif x is None:
                return 0 <= y < screen_height
            else:
                return 0 <= x < screen_width and 0 <= y < screen_height

        screen_width = surface.get_width()
        screen_height = surface.get_height()

        stack = []
        get = lambda x, y: tuple(surface.get_at((x, y))[:3])

        start_color = get(start_x, start_y)
        if start_color == boundary_color or start_color == fill_color:
            return

        stack.append((start_x, start_y))

        while len(stack) > 0:
            x, y = stack.pop()

            if get(x, y) == boundary_color or get(x, y) == fill_color:
                continue

            left = x

            while in_screen(x=left) and get(left, y) != boundary_color:
                left -= 1
            left += 1

            right = x + 1

            while in_screen(x=right) and get(right, y) != boundary_color:
                right += 1
            right -= 1

            pygame.draw.line(surface, fill_color, (left, y), (right, y))

            pos = left
            y_down = y - 1
            if in_screen(y=y_down):
                while pos <= right:
                    while pos <= right and (get(pos, y_down) == boundary_color or get(pos, y_down) == fill_color):
                        pos += 1
                    if pos <= right:
                        stack.append((pos, y_down))
                        while pos <= right and get(pos, y_down) != boundary_color and get(pos, y_down) != fill_color:
                            pos += 1

            pos = left
            y_up = y + 1
            if in_screen(y=y_up):
                while pos <= right:
                    while pos <= right and (get(pos, y_up) == boundary_color or get(pos, y_up) == fill_color):
                        pos += 1
                    if pos <= right:
                        stack.append((pos, y_up))
                        while pos <= right and get(pos, y_up) != boundary_color and get(pos, y_up) != fill_color:
                            pos += 1