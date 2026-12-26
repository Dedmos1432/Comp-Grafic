import pygame
import math
import sys

WIDTH, HEIGHT = 1000, 800
FPS = 60
BG_COLOR = (25, 25, 30)
LINE_COLOR = (50, 200, 255)
INTERSECT_COLOR = (255, 50, 50)
TEXT_COLOR = (220, 220, 220)

def generate_spiral_polygon(center, num_points, growth_rate, tightness):
    points = []
    cx, cy = center
    max_theta = num_points * (math.pi * 2 / tightness)

    for i in range(num_points):
        theta = (i / num_points) * max_theta
        radius = 10 + growth_rate * theta
        x = cx + radius * math.cos(theta)
        y = cy + radius * math.sin(theta)
        points.append((x, y))
    return points

def generate_butterfly_polygon(center, num_points, amplitude):
    points = []
    cx, cy = center

    for i in range(num_points):
        t = (i / num_points) * (2 * math.pi)
        x = cx + amplitude * math.cos(t)
        y = cy + amplitude * math.sin(t) * math.cos(t) * 1.2
        points.append((x, y))
    return points

def intersect_segments(s1_p1, s1_p2, s2_p1, s2_p2):
    x1, y1 = s1_p1
    x2, y2 = s1_p2
    x3, y3 = s2_p1
    x4, y4 = s2_p2
    denom = (y4 - y3) * (x2 - x1) - (x4 - x3) * (y2 - y1)
    if denom == 0:
        return None

    ua = ((x4 - x3) * (y1 - y3) - (y4 - y3) * (x1 - x3)) / denom
    ub = ((x2 - x1) * (y1 - y3) - (y2 - y1) * (x1 - x3)) / denom
    if 0 <= ua <= 1 and 0 <= ub <= 1:
        intersect_x = x1 + ua * (x2 - x1)
        intersect_y = y1 + ua * (y2 - y1)
        return (intersect_x, intersect_y)
    return None

def find_all_intersections(points):
    intersections = []
    n = len(points)
    segments = []
    for i in range(n):
        p1 = points[i]
        p2 = points[(i + 1) % n]  # Замыкание
        segments.append((p1, p2))
    num_segments = len(segments)

    for i in range(num_segments):
        for j in range(i + 2, num_segments):
            if i == 0 and j == num_segments - 1:
                continue

            p_int = intersect_segments(segments[i][0], segments[i][1],segments[j][0], segments[j][1])
            if p_int:
                intersections.append(p_int)
    return intersections

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Сложные полигоны: Спираль и Бабочка")
    clock = pygame.time.Clock()
    center = (WIDTH // 2, HEIGHT // 2)
    current_mode = "spiral"
    points_count = 150
    spiral_growth = 2.5
    spiral_tightness = 15
    butterfly_amp = 300
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: current_mode = "spiral"
                if event.key == pygame.K_2: current_mode = "butterfly"
                if event.key == pygame.K_SPACE:
                    points_count = 50 + (pygame.time.get_ticks() % 200)
                    spiral_growth = 1 + (pygame.time.get_ticks() % 50) / 10
                    butterfly_amp = 150 + (pygame.time.get_ticks() % 200)
        if current_mode == "spiral":
            points = generate_spiral_polygon(center, points_count, spiral_growth, spiral_tightness)
        else:
            points = generate_butterfly_polygon(center, points_count, butterfly_amp)

        intersections = find_all_intersections(points)
        screen.fill(BG_COLOR)

        if len(points) > 2:
            pygame.draw.polygon(screen, LINE_COLOR, points, 2)
        for p in intersections:
            pygame.draw.circle(screen, INTERSECT_COLOR, (int(p[0]), int(p[1])), 5)
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()
    sys.exit()
if __name__ == "__main__":
    main()