import pygame
from lab2 import *
from lab02_clipping import Lab02


class App:
    labs = {
        2: Lab02,
    }
    active_lab = None
    __instance = None
    __initialized = False

    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            cls.__instance = super(App, cls).__new__(cls)

        return cls.__instance

    def __init__(self, width=800, height=600):
        if not self.__initialized:
            self.width = width
            self.height = height

        self.__initialized = True

    def run(self):
        pygame.init()
        screen = pygame.display.set_mode((self.width, self.height))
        clock = pygame.time.Clock()
        running = True
        delta_time = 0
        while running:
            for event in pygame.event.get():
                self.handle_input(event)

                if event.type == pygame.QUIT:
                    running = False

                if self.active_lab:
                    self.active_lab.handle_event(event)

            screen.fill("black")

            if self.active_lab:
                self.active_lab.update(delta_time)
                self.active_lab.draw(screen)

            pygame.display.flip()

            delta_time = clock.tick(60) / 1000

        pygame.quit()

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            match event.key:
                case pygame.K_1:
                    self.active_lab = self.labs[1]()
                case pygame.K_2:
                    self.active_lab = self.labs[2]()