import pygame
import json
import networkx
from random import randint, choices
from player import Player
from hunter import Hunter
from math_functions import *


class Game:
    def __init__(self):
        self.display = self.width, self.height = 1920, 1080
        self.center = self.width // 2, self.height // 2
        self.walls = "WS"
        self.floors = ".,-"
        self.asset_names = "assets/floor.jpg", "assets/wall.jpg", "assets/dark_floor.jpg", \
                           "assets/dark_wall.jpg", "assets/player.png", "assets/hunter.png", "assets/key.png", \
                           "assets/energy_bar.png"
        self.assets = self.get_assets()
        self.sounds = self.get_sounds()
        self.hunt_sound = "sounds/hunt.mp3"
        self.start_hunt_sound = pygame.mixer.Sound("sounds/start_hunt.mp3")
        self.sound_index = 2
        self.sounds_number = len(self.sounds)
        self.sound_cooldown = 0
        self.cooldown = 100
        self.size = 70
        self.half_block_size = self.size // 2
        self.block_quantity = self.width // self.size + 2, self.height // self.size + 2
        self.half_block_quantity = self.block_quantity[0] // 2, self.block_quantity[1] // 2
        self.random_index = randint(1, 1)
        self.map, self.str_map, self.map_blocks_resolution, self.field_graph = self.get_map()
        self.visible_blocks = set()
        self.keys = self.get_keys()
        self.key = None
        self.mouse = pygame.mouse
        self.collected_keys = 0
        self.max_key_quantity = 50
        self.FPS = 60
        self.black = 0, 0, 0
        self.red = 255, 0, 0
        self.green = 0, 255, 0
        self.dark_grey = 90, 90, 90
        self.grey = 128, 128, 128
        self.dark_white = 220, 220, 220
        self.white = 255, 255, 255
        self.sc = pygame.display.set_mode(self.display)
        self.clock = pygame.time.Clock()
        self.player = Player(self.map[0], self.size)
        self.hunter = Hunter(self.field_graph, self.map, self.size)
        pygame.mixer.music.load(self.sounds[0])
        pygame.mixer.music.queue(self.sounds[1])
        pygame.mixer.music.play()

        # ray casting

        self.number_of_rays = 300
        self.FOV = 40
        self.half_FOV = self.FOV // 2
        self.delta_angle = self.FOV / (self.number_of_rays - 1)
        self.max_distance = 450

    def get_assets(self):
        return tuple([pygame.image.load(image) for image in self.asset_names])

    def get_edge_position(self, position):
        return position[0] // self.size * self.size, position[1] // self.size * self.size

    def ray_casting(self):
        self.visible_blocks = set()
        first_angle = self.player.get_angle() - self.half_FOV

        for ray_index in range(self.number_of_rays):
            ray_angle = first_angle + ray_index * self.delta_angle
            ray_position = list(self.player.get_position())

            while (bias_ray_position := self.get_edge_position(ray_position)) not in self.map[0]:
                if bias_ray_position not in self.visible_blocks:
                    self.visible_blocks.add(bias_ray_position)

                if cos(ray_angle) > 0:
                    x1 = ray_position[0] // self.size * self.size + self.size - ray_position[0]
                    y1 = -x1 * tg(ray_angle)

                else:
                    x1 = ray_position[0] // self.size * self.size - ray_position[0]
                    y1 = x1 * tg(180 - ray_angle)

                vertical_line = get_length(x1, y1)

                if sin(ray_angle) > 0:
                    y2 = ray_position[1] // self.size * self.size - ray_position[1]
                    x2 = -y2 * tg(90 - ray_angle)

                else:
                    y2 = ray_position[1] // self.size * self.size + self.size - ray_position[1]
                    x2 = -y2 * tg(270 - ray_angle)

                horizontal_line = get_length(x2, y2)

                if vertical_line < horizontal_line:
                    ray_bias = x1 + cos(ray_angle), y1 - sin(ray_angle)

                else:
                    ray_bias = x2 + cos(ray_angle), y2 - sin(ray_angle)

                width_distance = self.player.get_x() - ray_position[0] - ray_bias[0]
                height_distance = self.player.get_y() - ray_position[1] - ray_bias[1]

                if get_length(width_distance, height_distance) >= self.max_distance:
                    width_ray_position = self.player.get_x() + cos(ray_angle) * self.max_distance
                    height_ray_position = self.player.get_y() - sin(ray_angle) * self.max_distance
                    ray_position = width_ray_position, height_ray_position
                    break

                ray_position[0] += ray_bias[0]
                ray_position[1] += ray_bias[1]

            bias_ray_position = self.get_edge_position(ray_position)

            if bias_ray_position not in self.visible_blocks:
                self.visible_blocks.add(bias_ray_position)

            # ray_vector = ray_position[0] - self.player.get_x(), ray_position[1] - self.player.get_y()
            # screen_ray_position = self.center[0] + ray_vector[0], self.center[1] + ray_vector[1]
            # pygame.draw.line(self.sc, self.green, self.center, screen_ray_position)

    def get_map(self):
        list_map = [[], [], []]
        str_map = []
        field_graph = networkx.Graph()

        with open(f"maps/map{self.random_index}.txt", "r") as file:
            for j, line in enumerate(file.readlines()):
                if line[-1] == "\n":
                    line = line[:-1]

                str_map.append(line)

                for i, elem in enumerate(line):
                    index = elem in self.floors
                    position = i * self.size, j * self.size
                    list_map[index].append(position)
                    list_map[2].append([position, 1])

        number_of_width_blocks = len(str_map[0])
        number_of_height_blocks = len(str_map)
        set_map = set(list_map[0]), set(list_map[1]), list_map[2]

        for position in set_map[1]:
            for k in range(-1, 2):
                for l in range(-1, 2):
                    if not k and not l:
                        continue

                    neighbour = position[0] + k * self.size, position[1] + l * self.size

                    if neighbour in set_map[1]:
                        if (k + l) % 2:
                            weight = 1

                        else:
                            weight = 1.1

                        field_graph.add_edge(position, neighbour, weight=weight)

        # print(field_graph.edges())
        return set_map, tuple(str_map), (number_of_width_blocks, number_of_height_blocks), field_graph

    def get_keys(self):
        with open(f"keys/keys{self.random_index}.json", "r") as file:
            groups = json.load(file)

        keys = []

        for group in groups:
            keys += self.get_random_keys(group)

        return set(keys)

    def run(self):
        while True:
            self.hunter.shortcut()
            self.sc.fill(self.black)
            self.events()
            self.player.movement(self.key)
            self.player.change_angle(self.mouse.get_pos(), self.center)
            self.draw()
            # self.hunter.ray_cast(self.player.get_position())
            self.hunter.hunt()
            self.hunter.walk()
            self.ray_casting()
            self.change_sounds()
            self.clock.tick(self.FPS)
            pygame.display.flip()

    def events(self):
        self.check_game_end()
        self.check_if_took_key()
        self.key = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.end_game()

            if self.key[pygame.K_ESCAPE]:
                self.end_game()

            if event.type == pygame.USEREVENT + 1:
                pygame.mixer.music.queue(self.sounds[self.sound_index])
                self.sound_index = (self.sound_index + 1) % self.sounds_number

    def draw_keys(self):
        for key in self.keys:
            if key in self.visible_blocks:
                keys_position_x = self.center[0] + key[0] - self.player.get_x()
                keys_position_y = self.center[1] + key[1] - self.player.get_y()
                position = keys_position_x, keys_position_y
                self.sc.blit(self.assets[6], position)

    def draw_player(self):
        angle = self.player.get_angle()
        bias = self.half_block_size + abs(abs(cos(angle + 45)) - abs(sin(angle + 45))) * 15
        position = self.center[0] - bias, self.center[1] - bias
        self.sc.blit(pygame.transform.rotate(self.assets[4], self.player.get_angle()), position)

    def draw_hunter(self):
        # if self.hunter.get_edge_position() in self.visible_blocks:
        if True:
            hunter_position_x = self.center[0] + self.hunter.get_x() - self.player.get_x() - self.half_block_size
            hunter_position_y = self.center[1] + self.hunter.get_y() - self.player.get_y() - self.half_block_size
            angle = self.hunter.get_angle()
            bias = abs(abs(cos(angle + 45)) - abs(sin(angle + 45))) * 15
            position = hunter_position_x - bias, hunter_position_y - bias
            self.sc.blit(pygame.transform.rotate(self.assets[5], self.hunter.get_angle()), position)

    def draw_energy_bar(self):
        self.sc.blit(self.assets[7], (0, 0))
        pygame.draw.rect(self.sc, self.green, ((33, 24), (self.player.get_energy() // 2, 20)))

    def draw_digit(self, digit, x, y):
        digit_image = pygame.image.load(f"assets/digits/{digit}.png")
        self.sc.blit(digit_image, (x, y))

    def draw_key_information(self):
        for i, digit in enumerate(str(self.collected_keys)):
            self.draw_digit(digit, 1600 + 60 * i, 20)

        slash = pygame.image.load("assets/slash.png")
        self.sc.blit(slash, (1730, 20))

        for i, digit in enumerate(str(self.max_key_quantity)):
            self.draw_digit(digit, 1800 + 60 * i, 20)

    def draw(self):
        player_indexes = self.player.get_x() // self.size, self.player.get_y() // self.size
        first_width_index = player_indexes[0] - self.half_block_quantity[0]
        first_height_index = player_indexes[1] - self.half_block_quantity[1]
        last_width_index = player_indexes[0] + self.half_block_quantity[0]
        last_height_index = player_indexes[1] + self.half_block_quantity[1]
        player_bias = self.player.get_x() % self.size, self.player.get_y() % self.size
        first_limited_width_index = first_width_index * (not first_width_index < 0)
        first_limited_height_index = first_height_index * (not first_height_index < 0)
        width_index = last_width_index + 1 > self.map_blocks_resolution[0]
        height_index = last_height_index + 1 > self.map_blocks_resolution[1]
        last_limited_width_index = (last_width_index + 1, self.map_blocks_resolution[0])[width_index]
        last_limited_height_index = (last_height_index + 1, self.map_blocks_resolution[1])[height_index]

        for j in range(first_limited_height_index, last_limited_height_index):
            for i in range(first_limited_width_index, last_limited_width_index):
                width_bias = self.half_block_quantity[0] * self.size - self.width / 2
                height_bias = self.half_block_quantity[1] * self.size - self.height / 2
                width_position = i * self.size - first_width_index * self.size - player_bias[0] - width_bias
                height_position = j * self.size - first_height_index * self.size - player_bias[1] - height_bias
                block_position = i * self.size, j * self.size

                if block_position in self.map[0] and block_position in self.visible_blocks:
                    self.sc.blit(self.assets[1], (width_position, height_position))

                elif block_position in self.map[0] and block_position not in self.visible_blocks:
                    self.sc.blit(self.assets[3], (width_position, height_position))

                elif block_position in self.map[1] and block_position in self.visible_blocks:
                    self.sc.blit(self.assets[0], (width_position, height_position))

                elif block_position in self.map[1] and block_position not in self.visible_blocks:
                    self.sc.blit(self.assets[2], (width_position, height_position))

        self.draw_keys()
        self.draw_player()
        self.draw_hunter()
        self.draw_energy_bar()
        self.draw_key_information()

    def check_if_die(self):
        distance = get_length(self.player.get_x() - self.hunter.get_x(), self.player.get_y() - self.hunter.get_y())

        if distance < 2 * self.player.get_radius():
            print("YOU LOSE!")
            self.end_game()

    def check_if_win(self):
        pass

    def check_game_end(self):
        self.check_if_die()
        self.check_if_win()

    def check_if_took_key(self):
        if self.player.get_edge_position() in self.keys:
            for position in self.keys:
                if position == self.player.get_edge_position(self.player.get_position()):
                    key_position_x = position[0] + self.half_block_size
                    key_position_y = position[1] + self.half_block_size
                    distances_to_key = key_position_x - self.player.get_x(), key_position_y - self.player.get_y()

                    if get_length(distances_to_key[0], distances_to_key[1]) < 2 * self.player.get_radius():
                        self.keys.remove(position)
                        self.collected_keys += 1
                        return

    def change_sounds(self):
        if self.sound_cooldown:
            self.sound_cooldown -= 1

            if self.hunter.get_start_hunt_flag():
                pygame.mixer.music.load(self.hunt_sound)
                pygame.mixer.music.play()

        else:
            if self.hunter.get_start_hunt_flag():
                pygame.mixer.Channel(0).play(self.start_hunt_sound)
                pygame.mixer.music.load(self.hunt_sound)
                pygame.mixer.music.play()
                self.sound_cooldown = self.cooldown

        if self.hunter.get_end_hunt_flag():
            self.sound_index = 2
            pygame.mixer.music.load(self.sounds[0])
            pygame.mixer.music.queue(self.sounds[1])
            pygame.mixer.music.play()
            self.sound_cooldown = self.cooldown

    @staticmethod
    def get_sounds():
        sounds = []

        for i in range(1, 6):
            sounds.append(f"sounds/sound{i}.mp3")

        return sounds

    @staticmethod
    def get_random_keys(group):
        quantity = group[-1]
        group = group[:-1]
        keys = []

        for _ in range(quantity):
            index = randint(0, len(group) - 1)
            keys.append(tuple(group[index]))
            group.pop(index)

        return keys

    @staticmethod
    def end_game():
        pygame.quit()
        exit()


if __name__ == "__main__":
    pygame.init()
    pygame.mixer.init()
    pygame.mixer.music.set_endevent(pygame.USEREVENT + 1)
    pygame.display.set_caption("Wandering in the dark")
    pygame.display.set_icon(pygame.image.load("assets/icon.png"))
    game = Game()
    game.run()