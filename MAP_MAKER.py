import pygame
from hunter import Hunter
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
        self.path = "maps/map1.txt"
        self.save_path = "maps/last_save_map1.txt"
        self.keys_path = "keys/keys1.json"
        self.hunter_map, self.map, self.map_blocks_resolution = self.get_map()
        self.save(self.save_path)
        self.sc = pygame.display.set_mode(self.display)
        self.clock = pygame.time.Clock()
        self.hunter = Hunter(self.hunter_map, self.block_size)
        self.indexes = 104, 30
        self.get_keys()
        self.hunter.shortcut()

    def exit(self):
        self.save(self.path)
        pygame.quit()
        exit()

    def get_map(self):
        height = 0
        list_hunter_map = [[], [], []]
        list_map = []

        with open(self.path, "r") as file:
            for j, line in enumerate(file.readlines()):
                height += 1

                if line[-1] == "\n":
                    line = line[:-1]

                for i, elem in enumerate(line):
                    hunter_map_position = i * self.block_size, j * self.block_size
                    map_position = i * self.size, j * self.size

                    if elem == "W":
                        list_hunter_map[0].append(hunter_map_position)
                        list_map.append(map_position)

                    else:
                        list_hunter_map[1].append(hunter_map_position)

                    list_hunter_map[2].append([hunter_map_position, 1])

        number_of_width_blocks = len(line)
        number_of_height_blocks = height
        set_hunter_map = set(list_hunter_map[0]), set(list_hunter_map[1]), list_hunter_map[2]
        set_map = set(list_map)
        return set_hunter_map, set_map, (number_of_width_blocks, number_of_height_blocks)

    def get_keys(self):
        with open("keys/keys1.json", "r") as file:
            self.keys = json.load(file)

    def save(self, path):
        # ФУНКЦИЯ СОХРАНЕНИЯ ИЗМЕНЕНИЙ В ФАЙЛ
        return
        with open(path, "w") as file:
            for j in range(self.map_blocks_resolution[1]):
                line = ""

                for i in range(self.map_blocks_resolution[0]):
                    if (i * self.size, j * self.size) in self.map:
                        symbol = "W"

                    else:
                        symbol = "."

                    line += symbol

                if j != self.map_blocks_resolution[1] - 1:
                    line += "\n"

                file.write(line)

    def draw_hunter_shortcut(self):
        path = self.hunter.get_shortcut_path()

        for position in path:
            position = list(position)
            position[0] = position[0] / self.block_size * self.size
            position[1] = position[1] / self.block_size * self.size
            pygame.draw.rect(self.sc, self.red, (position, (self.size, self.size)))

    def draw(self):
        for position in self.map:
            pygame.draw.rect(self.sc, self.black, (position, (self.size, self.size)))

        for group in self.keys:
            for key in group[:-1]:
                position = key[0] // self.block_size * self.size, key[1] // self.block_size * self.size
                pygame.draw.rect(self.sc, self.yellow, (position, (self.size, self.size)))

        if self.flag:
            pygame.draw.rect(self.sc, self.black, ((1700, 50), (150, 150)))

        else:
            pygame.draw.rect(self.sc, self.black, ((1700, 50), (150, 150)), 5)

        self.draw_hunter_shortcut()

    def change_blocks(self):
        mouse = self.mouse.get_pos()
        indexes = mouse[0] // self.size, mouse[1] // self.size
        position = mouse[0] // self.size * self.size, mouse[1] // self.size * self.size

        if indexes[0] < self.map_blocks_resolution[0] and indexes[1] < self.map_blocks_resolution[1]:
            if position not in self.map and self.flag:
                self.map.add(position)

            if position in self.map and not self.flag:
                self.map.remove(position)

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