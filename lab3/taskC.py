import pygame
import math
import sys

# Настройки
WIDTH, HEIGHT = 1000, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("L-Systems: Куст и Папоротник")

# Цвета
WHITE = (255, 255, 255)
BROWN = (60, 40, 20)
GREEN = (34, 139, 34)

BUSH = {
    "axiom": "X",
    "rules": {"X": "F[+X][-X]FX", "F": "FF"},
    "angle": 25,
    "iterations": 6,
    "len": 5
}

def apply_rules(axiom, rules, iters):
    current = axiom
    for _ in range(iters):
        result = ""
        for char in current:
            result += rules.get(char, char)
        current = result
    return current


def draw_l_system(surface, instructions, angle_step, step_len, start_pos):
    stack = []
    x, y = start_pos
    angle = 90

    for i, char in enumerate(instructions):
        if char == "F":
            rad = math.radians(angle)
            nx = x + step_len * math.cos(rad)
            ny = y - step_len * math.sin(rad)

            pygame.draw.line(surface, BROWN, (x, y), (nx, ny), 2)
            is_leaf = True

            if i + 1 < len(instructions):
                if instructions[i + 1] in ("F", "["):
                    is_leaf = False

            if is_leaf:
                pygame.draw.circle(surface, GREEN, (int(nx), int(ny)), 4)

            x, y = nx, ny

        elif char == "+":
            angle += angle_step
        elif char == "-":
            angle -= angle_step
        elif char == "[":
            stack.append((x, y, angle))
        elif char == "]":
            x, y, angle = stack.pop()


def main():
    config = BUSH
    commands = apply_rules(config["axiom"], config["rules"], config["iterations"])
    print(f"Длина строки: {len(commands)}")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill(WHITE)

        draw_l_system(screen, commands, config["angle"], config["len"], (WIDTH // 2, HEIGHT - 20))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()