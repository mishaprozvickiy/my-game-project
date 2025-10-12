import pygame
import json
from random import randint
from math_functions import *
from sound import Sound
from raycasting import RayCasting
from color import Color
from player import Player
from hunter import Hunter
from map import Map


class Game:
    def __init__(self):
        self.cheats = False
        self.display = self.width, self.height = 1920, 1080
        self.center = self.width // 2, self.height // 2
        self.asset_names = "assets/floor.jpg", "assets/wall.jpg", "assets/dark_floor.jpg", \
                           "assets/dark_wall.jpg", "assets/player.png", "assets/hunter.png", "assets/key.png", \
                           "assets/energy_bar.png"
        self.assets = self.get_assets()
        self.sound = Sound()
        self.random_index = randint(1, 3)
        self.map = Map(f"maps/map{self.random_index}.txt")
        self.block_quantity = self.width // self.map.block_size + 2, self.height // self.map.block_size + 2
        self.half_block_quantity = self.block_quantity[0] // 2, self.block_quantity[1] // 2
        self.ray_casting = RayCasting()
        self.collected_keys = 0
        self.max_key_quantity = 0
        self.keys = self.get_keys()
        self.key = None
        self.mouse = pygame.mouse
        self.FPS = 60
        self.black = Color.BLACK
        self.green = Color.GREEN
        self.sc = pygame.display.set_mode(self.display)
        self.clock = pygame.time.Clock()
        self.player = Player(self.map.walls, self.map.block_size, self.map.player_position, self.cheats)
        self.hunter = Hunter(self.map, self.map.block_size)

    def get_assets(self):
        return tuple([pygame.image.load(image) for image in self.asset_names])

    def get_keys(self):
        with open(f"keys/keys.json", "r") as file:
            groups = json.load(file)[str(self.random_index)]

        keys = []

        for group in groups:
            self.max_key_quantity += group[-1]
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
            self.hunter.ray_cast(self.player.get_position())
            self.hunter.hunt()
            self.hunter.walk()
            self.player.set_visible_blocks(self.ray_casting, self.map)
            self.sound.change_sounds(self.hunter.get_start_hunt_flag(), self.hunter.get_end_hunt_flag())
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
                self.sound.new_sound()

    def draw_keys(self):
        for key in self.keys:
            if key in self.player.visible_blocks:
                keys_position_x = self.center[0] + key[0] - self.player.get_x()
                keys_position_y = self.center[1] + key[1] - self.player.get_y()
                position = keys_position_x, keys_position_y
                self.sc.blit(self.assets[6], position)

    def draw_player(self):
        angle = self.player.get_angle()
        bias = self.map.half_block_size + abs(abs(cos(angle + 45)) - abs(sin(angle + 45))) * 15
        position = self.center[0] - bias, self.center[1] - bias
        self.sc.blit(pygame.transform.rotate(self.assets[4], self.player.get_angle()), position)

    def draw_hunter(self):
        if self.cheats or self.hunter.get_edge_position() in self.player.visible_blocks:
            hunter_position_x = self.center[0] + self.hunter.get_x() - self.player.get_x() - self.map.half_block_size
            hunter_position_y = self.center[1] + self.hunter.get_y() - self.player.get_y() - self.map.half_block_size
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
        player_indexes = self.player.get_x() // self.map.block_size, self.player.get_y() // self.map.block_size
        first_width_index = player_indexes[0] - self.half_block_quantity[0]
        first_height_index = player_indexes[1] - self.half_block_quantity[1]
        last_width_index = player_indexes[0] + self.half_block_quantity[0]
        last_height_index = player_indexes[1] + self.half_block_quantity[1]
        player_bias = self.player.get_x() % self.map.block_size, self.player.get_y() % self.map.block_size
        first_limited_width_index = first_width_index * (not first_width_index < 0)
        first_limited_height_index = first_height_index * (not first_height_index < 0)
        width_index = last_width_index + 1 > self.map.width
        height_index = last_height_index + 1 > self.map.height
        last_limited_width_index = (last_width_index + 1, self.map.width)[width_index]
        last_limited_height_index = (last_height_index + 1, self.map.height)[height_index]

        for j in range(first_limited_height_index, last_limited_height_index):
            for i in range(first_limited_width_index, last_limited_width_index):
                width_bias = self.half_block_quantity[0] * self.map.block_size - self.width / 2
                height_bias = self.half_block_quantity[1] * self.map.block_size - self.height / 2
                width_position = i * self.map.block_size - first_width_index * self.map.block_size - player_bias[0] - width_bias
                height_position = j * self.map.block_size - first_height_index * self.map.block_size - player_bias[1] - height_bias
                block_position = i * self.map.block_size, j * self.map.block_size

                if block_position in self.map.walls and block_position in self.player.visible_blocks:
                    self.sc.blit(self.assets[1], (width_position, height_position))

                elif block_position in self.map.walls and block_position not in self.player.visible_blocks:
                    self.sc.blit(self.assets[3], (width_position, height_position))

                elif block_position in self.map.floors and block_position in self.player.visible_blocks:
                    self.sc.blit(self.assets[0], (width_position, height_position))

                elif block_position in self.map.floors and block_position not in self.player.visible_blocks:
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
                    key_position_x = position[0] + self.map.half_block_size
                    key_position_y = position[1] + self.map.half_block_size
                    distances_to_key = key_position_x - self.player.get_x(), key_position_y - self.player.get_y()

                    if get_length(distances_to_key[0], distances_to_key[1]) < 2 * self.player.get_radius():
                        self.keys.remove(position)
                        self.collected_keys += 1
                        return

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