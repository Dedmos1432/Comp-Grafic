import pygame
import random
import math
import sys



def rand_float(lo, hi):
    return random.uniform(lo, hi)


def rand_int(lo, hi):
    return random.randint(lo, hi)


def clamp(val, min_val, max_val):
    return max(min_val, min(val, max_val))


def lerp_color(a, b, t):
    t = clamp(t, 0.0, 1.0)
    return (
        int(a[0] + t * (b[0] - a[0])),
        int(a[1] + t * (b[1] - a[1])),
        int(a[2] + t * (b[2] - a[2])),
        int(a[3] + t * (b[3] - a[3]))
    )


_circle_cache = {}


def draw_circle_alpha(surface, color, center, radius):
    r = max(1, int(radius))
    key = (r, color)
    if key not in _circle_cache:
        target = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(target, color, (r, r), r)
        _circle_cache[key] = target
    surface.blit(_circle_cache[key], (center[0] - r, center[1] - r))


_fire_cache = {}


def draw_fire_sprite(surface, base_frames, frame_idx, center, size, alpha):
    s = max(1, int(size))
    a = clamp(int(alpha), 0, 255)
    s = (s // 2) * 2
    a = (a // 10) * 10

    key = (frame_idx, s, a)
    if key not in _fire_cache:
        img = pygame.transform.scale(base_frames[frame_idx], (s, s))
        img.set_alpha(a)
        _fire_cache[key] = img

    img = _fire_cache[key]
    surface.blit(img, (center[0] - s // 2, center[1] - s // 2), special_flags=pygame.BLEND_ADD)


# Классы системы частиц
class Particle:
    __slots__ = ['x', 'y', 'vx', 'vy', 'ax', 'ay', 'life', 'max_life', 'size', 'color', 'frame', 'alive']

    def __init__(self):
        self.x, self.y = 0.0, 0.0
        self.vx, self.vy = 0.0, 0.0
        self.ax, self.ay = 0.0, 0.0
        self.life, self.max_life = 1.0, 1.0
        self.size = 2.0
        self.color = (255, 255, 255, 255)
        self.frame = 0
        self.alive = False

    def update(self, dt):
        if not self.alive: return
        self.vx += self.ax * dt
        self.vy += self.ay * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        if self.life <= 0:
            self.alive = False

    def ratio(self):
        return clamp(self.life / self.max_life, 0.0, 1.0)


class Fireworks:
    def __init__(self, origin):
        self.parts = []
        self.origin = origin
        self.timer = 0.0
        self.interval = 1.4

        self.palettes = [
            [(255, 80, 60, 255), (255, 200, 80, 200), (255, 255, 180, 0)],
            [(60, 120, 255, 255), (130, 200, 255, 200), (220, 240, 255, 0)],
            [(80, 255, 80, 255), (180, 255, 160, 200), (230, 255, 220, 0)],
            [(255, 80, 220, 255), (255, 160, 200, 200), (255, 220, 230, 0)],
            [(255, 220, 50, 255), (255, 240, 160, 200), (255, 255, 210, 0)],
        ]

    def launch(self):
        n = rand_int(120, 220)
        ex = self.origin[0] + rand_float(-60, 60)
        ey = self.origin[1] + rand_float(-220, -80)

        for _ in range(n):
            p = Particle()
            p.x, p.y = ex, ey
            a = rand_float(0, 6.2832)
            s = rand_float(40, 220)
            p.vx = math.cos(a) * s
            p.vy = math.sin(a) * s
            p.ax, p.ay = 0.0, 140.0
            p.max_life = rand_float(1.0, 2.6)
            p.life = p.max_life
            p.size = rand_float(2.0, 5.0)
            p.frame = rand_int(0, len(self.palettes) - 1)
            p.alive = True
            self.parts.append(p)

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.interval:
            self.launch()
            self.timer = 0.0

        for p in self.parts:
            if not p.alive: continue
            p.update(dt)
            t = 1.0 - p.ratio()
            pal = self.palettes[p.frame % len(self.palettes)]

            if t < 0.5:
                p.color = lerp_color(pal[0], pal[1], t * 2.0)
            else:
                p.color = lerp_color(pal[1], pal[2], (t - 0.5) * 2.0)

        self.parts = [p for p in self.parts if p.alive]

    def draw(self, surface):
        for p in self.parts:
            draw_circle_alpha(surface, p.color, (p.x, p.y), p.size)


class WeatherSys:
    RAIN = 0
    SNOW = 1

    def __init__(self, w_type, win_size):
        self.parts = []
        self.type = w_type
        self.win_size = win_size
        self.accum = 0.0
        self.rate = 160.0 if self.type == self.RAIN else 90.0

    def toggle(self):
        self.type = self.SNOW if self.type == self.RAIN else self.RAIN
        self.rate = 160.0 if self.type == self.RAIN else 90.0
        self.parts.clear()

    def emit(self):
        p = Particle()
        p.x = rand_float(0, self.win_size[0])
        p.y = rand_float(-60, 0)

        if self.type == self.RAIN:
            p.vx, p.vy = rand_float(-15, 15), rand_float(250, 450)
            p.ax, p.ay = 0.0, 500.0
            p.size = rand_float(1.0, 2.0)
            p.color = (140, 175, 255, 190)
        else:
            p.vx, p.vy = rand_float(-25, 25), rand_float(20, 55)
            p.ax, p.ay = 0.0, 45.0
            p.size = rand_float(2.0, 4.5)
            p.color = (255, 255, 255, 210)

        p.max_life = 12.0
        p.life = 12.0
        p.alive = True
        self.parts.append(p)

    def update(self, dt):
        self.accum += dt
        inv = 1.0 / self.rate
        while self.accum >= inv:
            self.emit()
            self.accum -= inv

        for p in self.parts:
            if not p.alive: continue
            p.update(dt)
            if self.type == self.SNOW:
                p.vx = math.sin(p.y * 0.012) * 35.0
            if p.y > self.win_size[1] + 40:
                p.alive = False

        self.parts = [p for p in self.parts if p.alive]

    def draw(self, surface):
        if self.type == self.RAIN:
            for p in self.parts:
                tail_x = p.x - p.vx * 0.04
                tail_y = p.y - p.vy * 0.04
                pygame.draw.line(surface, p.color[:3], (p.x, p.y), (tail_x, tail_y), max(1, int(p.size)))
        else:
            for p in self.parts:
                draw_circle_alpha(surface, p.color, (p.x, p.y), p.size)


class FireSys:
    FS = 32
    FRAMES = 4

    def __init__(self, pos):
        self.parts = []
        self.emitter = pos
        self.rate = 55.0
        self.accum = 0.0
        self.fire_frames = self.build_atlas()

    def build_atlas(self):
        frames = []
        for f in range(self.FRAMES):
            surf = pygame.Surface((self.FS, self.FS), pygame.SRCALPHA)
            for y in range(self.FS):
                for x in range(self.FS):
                    dx = x - self.FS / 2.0
                    dy = y - self.FS / 2.0
                    d = math.sqrt(dx * dx + dy * dy) / (self.FS / 2.0) #Расстояние до центра.
                    I = max(0.0, 1.0 - d)
                    I *= 1.0 - f * 0.12
                    n = 0.8 + 0.2 * math.sin(x * 0.4 + f) * math.cos(y * 0.4 - f)#шум огня.
                    I *= n
                    a = clamp(int(I * 255), 0, 255)

                    if I > 0.7:
                        c = (255, 255, 210, a)
                    elif I > 0.4:
                        c = (255, 190, 20, a)
                    else:
                        c = (255, 100, 0, a)

                    surf.set_at((x, y), c)
            frames.append(surf)
        return frames

    def update(self, dt):
        self.accum += dt
        inv = 1.0 / self.rate
        while self.accum >= inv:
            p = Particle()
            p.x = self.emitter[0] + rand_float(-18, 18)
            p.y = self.emitter[1] + rand_float(-5, 5)
            p.vx = rand_float(-22, 22)
            p.vy = rand_float(-130, -55)
            p.ax, p.ay = 0.0, -25.0
            p.max_life = rand_float(0.9, 2.1)
            p.life = p.max_life
            p.size = rand_float(16.0, 32.0)
            p.alive = True
            self.parts.append(p)
            self.accum -= inv

        for p in self.parts:
            if not p.alive: continue
            p.update(dt)
            prog = 1.0 - p.ratio()
            p.frame = min(int(prog * self.FRAMES), self.FRAMES - 1)
            p.color = (*p.color[:3], int(p.ratio() * 255))

        self.parts = [p for p in self.parts if p.alive]

    def draw(self, surface):
        for p in self.parts:
            draw_fire_sprite(surface, self.fire_frames, p.frame, (p.x, p.y), p.size, p.color[3])


class Application:

    def task_a(self):
        pygame.init()
        window = pygame.display.set_mode((800, 800))
        pygame.display.set_caption("Task A - Fireworks")
        clock = pygame.time.Clock()

        fw = Fireworks((400, 700))

        print("SPACE - запуск фейерверка | ESC - выход")

        running = True
        while running:
            dt = clock.tick(60) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        fw.launch()

            fw.update(dt)

            window.fill((8, 8, 25))
            fw.draw(window)
            pygame.display.flip()

        pygame.quit()

    def task_b(self):
        pygame.init()
        window = pygame.display.set_mode((800, 800))
        pygame.display.set_caption("Task B - Rain/snowfall")
        clock = pygame.time.Clock()

        ws = WeatherSys(WeatherSys.RAIN, (800, 800))
        print("T - переключение дождь/снег | ESC - выход")


        running = True
        while running:
            dt = clock.tick(60) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_t:
                        ws.toggle()

            ws.update(dt)

            bg = (35, 45, 65) if ws.type == WeatherSys.RAIN else (190, 200, 220)
            window.fill(bg)
            ws.draw(window)
            pygame.display.flip()

        pygame.quit()

    def task_c(self):
        pygame.init()
        window = pygame.display.set_mode((800, 800))
        pygame.display.set_caption("Task C - Fire")
        clock = pygame.time.Clock()

        fire = FireSys((400, 700))


        print("ESC - выход")


        running = True
        while running:
            dt = clock.tick(60) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

            fire.update(dt)

            window.fill((10, 5, 5))
            fire.draw(window)
            pygame.display.flip()

        pygame.quit()

    def process_task(self):
        stop = False
        while not stop:
            print("1 - Фейерверк")
            print("2 - Дождь/снегопад")
            print("3 - Огонь")
            print("4 - Выход")


            answer = input("Введите ответ: ").strip()

            if answer == "1":
                self.task_a()
            elif answer == "2":
                self.task_b()
            elif answer == "3":
                self.task_c()
            elif answer == "4":
                stop = True
            else:
                print("НЕВЕРНЫЙ ВАРИАНТ ОТВЕТА")


if __name__ == "__main__":
    app = Application()
    app.process_task()