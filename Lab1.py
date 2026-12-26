from tkinter import *
import math


def zadanie():
    try:
        ygol = float(input("Введите угол поворота (градусы): "))
        x = float(input("Введите координату X центра вращения: "))
        y = float(input("Введите координату Y центра вращения: "))
    except ValueError:
        print("Ошибка: нужно вводить числа!")
        exit()

    root = Tk()

    canvas = Canvas(root, width=1000, height=1000, bg='white')
    canvas.pack()

    x1 = 10
    y1 = 10

    x2 = 250
    y2 = 250

    line_old = canvas.create_line(x1, y1, x2, y2, fill="#1F1F1F", width=2)

    new_x1 = x + (x1 - x) * math.cos(math.radians(ygol)) - (y1 - y) * math.sin(math.radians(ygol))
    new_y1 = y + (x1 - x) * math.sin(math.radians(ygol)) + (y1 - y) * math.cos(math.radians(ygol))
    new_x2 = x + (x2 - x) * math.cos(math.radians(ygol)) - (y2 - y) * math.sin(math.radians(ygol))
    new_y2 = y + (x2 - x) * math.sin(math.radians(ygol)) + (y2 - y) * math.cos(math.radians(ygol))

    line_new = canvas.create_line(new_x1, new_y1, new_x2, new_y2, fill="#1F1F1F", width=2)

    check_val = (x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)

    if abs(check_val) < 1e-9:
        print("Центр вращения лежит на прямой, проходящей через отрезок.")
    else:
        print("Центр вращения НЕ лежит на этой прямой.")
    root.mainloop()


def bresenham():
    try:
        ygol = float(input("Введите угол поворота (градусы): "))
        cx = float(input("Введите координату X центра вращения: "))
        cy = float(input("Введите координату Y центра вращения: "))
        x0 = int(input("Введите X начала отрезка: "))
        y0 = int(input("Введите Y начала отрезка: "))
        x1 = int(input("Введите X конца отрезка: "))
        y1 = int(input("Введите Y конца отрезка: "))
    except ValueError:
        print("Ошибка: нужно вводить целые числа!")
        return

    root = Tk()
    root.title("Алгоритм Брезенхема")
    canvas = Canvas(root, width=800, height=600, bg='white')
    canvas.pack()

    canvas.create_text(400, 20, text=f"Линия от ({x0}, {y0}) до ({x1}, {y1})", fill="blue", font=("Arial", 12))

    A = y1 - y0
    B = x0 - x1

    if abs(A) > abs(B):
        sign = 1
    else:
        sign = -1

    if A < 0:
        signa = -1
    else:
        signa = 1

    if B < 0:
        signb = -1
    else:
        signb = 1

    f = 0
    x = x0
    y = y0

    def plot_point(px, py):
        if 0 <= px < 800 and 0 <= py < 600:
            canvas.create_rectangle(px, py, px + 2, py + 2, fill="red", outline="red")

    plot_point(x, y)

    if sign == -1:
        while True:
            f += A * signa
            if f > 0:
                f -= B * signb
                y += signa
            x -= signb

            plot_point(x, y)

            if x == x1 and y == y1:
                break
    else:
        while True:
            f += B * signb
            if f > 0:
                f -= A * signa
                x -= signb
            y += signa

            plot_point(x, y)

            if x == x1 and y == y1:
                break

    new_x1 = cx + (x0 - cx) * math.cos(math.radians(ygol)) - (y0 - cy) * math.sin(math.radians(ygol))
    new_y1 = cy + (x0 - cx) * math.sin(math.radians(ygol)) + (y0 - cy) * math.cos(math.radians(ygol))
    new_x2 = cx + (x1 - cx) * math.cos(math.radians(ygol)) - (y1 - cy) * math.sin(math.radians(ygol))
    new_y2 = cy + (x1 - cx) * math.sin(math.radians(ygol)) + (y1 - cy) * math.cos(math.radians(ygol))

    line_new = canvas.create_line(new_x1, new_y1, new_x2, new_y2, fill="#1F1F1F", width=2)

    check_val = (cx - x0) * (y1 - y0) - (cy - y0) * (x1 - x0)

    if abs(check_val) < 1e-9:
        print("Центр вращения лежит на прямой, проходящей через отрезок.")
    else:
        print("Центр вращения НЕ лежит на этой прямой.")
    root.mainloop()

# bresenham()
def rotate_shape():
    try:
        ygol = float(input("Введите угол поворота (градусы): "))
        print("Выберите фигуру: 1 - Треугольник, 2 - Прямоугольник")
        fig_type = int(input("Введите номер фигуры: "))
    except ValueError:
        print("Ошибка: нужно вводить числа!")
        return

    root = Tk()
    root.title("Поворот фигуры")
    canvas = Canvas(root, width=800, height=600, bg='white')
    canvas.pack()

    canvas.create_text(400, 20, text="Кликните для установки центра вращения", fill="blue", font=("Arial", 12))

    cx, cy = None, None

    if fig_type == 1:
        points = [(200, 200), (400, 200), (300, 100)]
    else:
        points = [(200, 200), (400, 200), (400, 350), (200, 350)]

    def on_click(event):
        nonlocal cx, cy
        cx, cy = event.x, event.y

        canvas.delete("all")
        canvas.create_text(400, 20, text=f"Центр: ({cx}, {cy}) | Угол: {ygol}°", fill="blue", font=("Arial", 12))

        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            canvas.create_line(x0, y0, x1, y1, fill="red", width=2)

        new_points = []
        for px, py in points:
            nx = cx + (px - cx) * math.cos(math.radians(ygol)) - (py - cy) * math.sin(math.radians(ygol))
            ny = cy + (px - cx) * math.sin(math.radians(ygol)) + (py - cy) * math.cos(math.radians(ygol))
            new_points.append((nx, ny))

        for i in range(len(new_points)):
            x0, y0 = new_points[i]
            x1, y1 = new_points[(i + 1) % len(new_points)]
            canvas.create_line(x0, y0, x1, y1, fill="blue", width=2)

        canvas.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill="green", outline="green")

    canvas.bind("<Button-1>", on_click)
    root.mainloop()


# rotate_shape()




class RotatingPolygon:
    def __init__(self):
        self.root = Tk()
        self.root.title("Поворот звезды с анимацией")

        self.canvas = Canvas(self.root, width=800, height=600, bg='white', highlightthickness=0)
        self.canvas.pack()

        self.angle = 0
        self.speed = 1
        self.animating = False
        self.cx, self.cy = 400, 300

        self.points = []
        self.generate_star()

        self.create_controls()

        self.canvas.bind("<Button-1>", self.set_center)

        self.draw()

    def generate_star(self):
        cx, cy, r, r2 = 400, 300, 150, 70
        self.points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            r_curr = r if i % 2 == 0 else r2
            x = cx + r_curr * math.cos(angle)
            y = cy + r_curr * math.sin(angle)
            self.points.append((x, y))

    def create_controls(self):
        control_frame = Canvas(self.root, width=800, height=80, bg='#f0f0f0', highlightthickness=0)
        control_frame.pack(fill='x')

        Label(control_frame, text="Скорость:", bg='#f0f0f0').grid(row=0, column=0, padx=10)
        self.speed_scale = Scale(control_frame, from_=0, to=10, orient=HORIZONTAL, command=self.update_speed,
                                 bg='#f0f0f0')
        self.speed_scale.set(1)
        self.speed_scale.grid(row=0, column=1, padx=5)

        self.btn_anim = Button(control_frame, text="Старт", command=self.toggle_animation, bg='#4CAF50', fg='white')
        self.btn_anim.grid(row=0, column=2, padx=10)

        Label(control_frame, text="Клик для установки центра вращения", bg='#f0f0f0', fg='blue').grid(row=0, column=3,
                                                                                                      padx=20)

    def update_speed(self, val):
        self.speed = float(val)

    def toggle_animation(self):
        self.animating = not self.animating
        self.btn_anim.config(text="Стоп" if self.animating else "Старт", bg='#f44336' if self.animating else '#4CAF50')
        if self.animating:
            self.animate()

    def set_center(self, event):
        self.cx, self.cy = event.x, event.y
        self.draw()

    def rotate_point(self, px, py, angle_deg):
        rad = math.radians(angle_deg)
        nx = self.cx + (px - self.cx) * math.cos(rad) - (py - self.cy) * math.sin(rad)
        ny = self.cy + (px - self.cx) * math.sin(rad) + (py - self.cy) * math.cos(rad)
        return nx, ny

    def draw(self):
        self.canvas.delete("all")

        rotated = [self.rotate_point(x, y, self.angle) for x, y in self.points]

        self.canvas.create_polygon(rotated, outline='#1F1F1F', fill='', width=3, smooth=True, splinesteps=36)

        for i in range(len(rotated)):
            x, y = rotated[i]
            self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill='#FF5722', outline='')

        self.canvas.create_oval(self.cx - 6, self.cy - 6, self.cx + 6, self.cy + 6, fill='#2196F3', outline='#0D47A1',
                                width=2)

        self.canvas.create_text(400, 25, text=f"Угол: {self.angle:.1f}° | Центр: ({self.cx}, {self.cy})", fill='blue',
                                font=('Arial', 11))

    def animate(self):
        if self.animating:
            self.angle = (self.angle + self.speed) % 360
            self.draw()
            self.root.after(30, self.animate)

app = RotatingPolygon()
app.root.mainloop()

