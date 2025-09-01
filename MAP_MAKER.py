import pygame
from map import Map
import json
import os


class Editor:
    def __init__(self):
        self.display = self.width, self.height = 1920, 1080
        self.black = 0, 0, 0
        self.red = 255, 0, 0
        self.yellow = 255, 255, 0
        self.grey = 128, 128, 128
        self.white = 255, 255, 255
        self.size = 9
        self.block_size = 70
        self.FPS = 60
        self.key = None
        self.action_choose_position = 1800, 20
        self.action_index = 0  # wall floor empty
        self.is_clamped = False
        self.keys = None
        self.mouse = pygame.mouse
        self.map_number = 3
        self.new_map_resolution = 100, 80
        self.path = f"maps/created_map{self.map_number}.txt"
        self.keys_path = f"keys/keys{self.map_number}.json"
        self.sc = pygame.display.set_mode(self.display)
        self.clock = pygame.time.Clock()
        self.create_map()
        # self.get_keys()
        self.map = Map(self.path, self.size)

    def exit(self):
        self.save()
        pygame.quit()
        exit()

    def get_keys(self):
        with open("keys/keys1.json", "r") as file:
            self.keys = json.load(file)

    def save(self):
        with open(self.path, "w") as file:
            for j in range(self.map.height):
                line = ""

                for i in range(self.map.width):
                    position = i * self.size, j * self.size

                    if position in self.map.walls:
                        symbol = "W"

                    elif position in self.map.floors:
                        symbol = "."

                    else:
                        symbol = "-"

                    line += symbol

                if j != self.map.height - 1:
                    line += "\n"

                file.write(line)

    def draw_walls(self):
        for position in self.map.walls:
            pygame.draw.rect(self.sc, self.black, (position, (self.size, self.size)))

    def draw_floors(self):
        for position in self.map.floors:
            pygame.draw.rect(self.sc, self.grey, (position, (self.size, self.size)))

    def draw_keys(self):
        for group in self.keys:
            for key in group[:-1]:
                position = key[0] // self.block_size * self.size, key[1] // self.block_size * self.size
                pygame.draw.rect(self.sc, self.yellow, (position, (self.size, self.size)))

    def draw_action_choose(self):
        pygame.draw.rect(self.sc, self.red, ((self.action_choose_position[0] - 2, self.action_choose_position[1] + self.action_index * 120 - 2), (104, 104)), 2)

        pygame.draw.rect(self.sc, self.black, ((self.action_choose_position[0], self.action_choose_position[1]), (100, 100)))

        pygame.draw.rect(self.sc, self.black, ((self.action_choose_position[0], self.action_choose_position[1] + 120), (100, 100)), 1)
        pygame.draw.rect(self.sc, self.grey, ((self.action_choose_position[0], self.action_choose_position[1] + 120), (100, 100)))

        pygame.draw.rect(self.sc, self.black, ((self.action_choose_position[0], self.action_choose_position[1] + 240), (100, 100)), 1)

    def draw(self):
        self.draw_walls()
        self.draw_floors()
        # self.draw_keys()
        self.draw_action_choose()

    def change_blocks(self):
        mouse = self.mouse.get_pos()
        indexes = mouse[0] // self.size, mouse[1] // self.size
        position = mouse[0] // self.size * self.size, mouse[1] // self.size * self.size

        if indexes[0] < self.map.width and indexes[1] < self.map.height:
            if position not in self.map.walls and self.action_index == 0:
                self.map.walls.add(position)

                if position in self.map.floors:
                    self.map.floors.remove(position)

            if position not in self.map.floors and self.action_index == 1:
                self.map.floors.add(position)

                if position in self.map.walls:
                    self.map.walls.remove(position)

            if self.action_index == 2:
                if position in self.map.walls:
                    self.map.walls.remove(position)

                elif position in self.map.floors:
                    self.map.floors.remove(position)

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

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 4:
                self.action_index = (self.action_index - 1) % 3

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 5:
                self.action_index = (self.action_index + 1) % 3

        if self.is_clamped:
            self.change_blocks()

    def create_map(self):
        if not os.path.exists(self.path):
            with open(self.path, "w") as file:
                str_line = "." * self.new_map_resolution[0] + "\n"
                str_map = (str_line * self.new_map_resolution[1])[:-1]
                file.write(str_map)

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