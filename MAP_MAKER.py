import pygame
from map import Map
import json


class Editor:
    def __init__(self):
        self.display = self.width, self.height = 1920, 1080
        self.black = 0, 0, 0
        self.red = 255, 0, 0
        self.yellow = 255, 255, 0
        self.white = 255, 255, 255
        self.size = 9
        self.block_size = 70
        self.FPS = 60
        self.key = None
        self.flag = True
        self.is_clamped = False
        self.keys = None
        self.mouse = pygame.mouse
        self.prefix = "maps/"
        self.path = f"{self.prefix}map1.txt"
        self.save_path = f"{self.prefix}created_map1.txt"
        self.keys_path = "keys/keys1.json"
        self.sc = pygame.display.set_mode(self.display)
        self.clock = pygame.time.Clock()
        self.map = Map(self.path, self.size)
        self.get_keys()

    def exit(self):
        self.save()
        pygame.quit()
        exit()

    def get_keys(self):
        with open("keys/keys1.json", "r") as file:
            self.keys = json.load(file)

    def save(self):
        with open(self.save_path, "w") as file:
            for j in range(self.map.height):
                line = ""

                for i in range(self.map.width):
                    if (i * self.size, j * self.size) in self.map.walls:
                        symbol = "W"

                    else:
                        symbol = "."

                    line += symbol

                if j != self.map.height - 1:
                    line += "\n"

                file.write(line)

    def draw(self):
        for position in self.map.walls:
            pygame.draw.rect(self.sc, self.black, (position, (self.size, self.size)))

        for group in self.keys:
            for key in group[:-1]:
                position = key[0] // self.block_size * self.size, key[1] // self.block_size * self.size
                pygame.draw.rect(self.sc, self.yellow, (position, (self.size, self.size)))

        if self.flag:
            pygame.draw.rect(self.sc, self.black, ((1700, 50), (150, 150)))

        else:
            pygame.draw.rect(self.sc, self.black, ((1700, 50), (150, 150)), 5)

    def change_blocks(self):
        mouse = self.mouse.get_pos()
        indexes = mouse[0] // self.size, mouse[1] // self.size
        position = mouse[0] // self.size * self.size, mouse[1] // self.size * self.size

        if indexes[0] < self.map.width and indexes[1] < self.map.height:
            if position not in self.map.walls and self.flag:
                self.map.walls.add(position)
                self.map.floors.remove(position)

            if position in self.map.walls and not self.flag:
                self.map.walls.remove(position)
                self.map.floors.add(position)

    def events(self):
        self.key = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.exit()

            if self.key[pygame.K_ESCAPE]:
                self.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.is_clamped = True

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.is_clamped = False

            if event.type == pygame.MOUSEBUTTONUP and event.button == 3:
                self.flag = not self.flag

        if self.is_clamped:
            self.change_blocks()

    def run(self):
        while True:
            self.sc.fill(self.white)
            self.events()
            self.draw()
            self.clock.tick(self.FPS)
            pygame.display.flip()


if __name__ == "__main__":
    editor = Editor()
    editor.run()