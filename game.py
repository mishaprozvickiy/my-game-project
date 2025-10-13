import pygame
import json
from random import randint
from math_functions import *
from sound import Sound
from screen import Screen
from drawer import Drawer
from raycasting import RayCasting
from player import Player
from hunter import Hunter
from map import Map

# TODO: create files events.py, folder.py with Events and Folder classes


class Game:
    def __init__(self):
        self.cheats = False
        self.sound = Sound()
        self.random_index = randint(1, 3)
        self.map = Map(f"maps/map{self.random_index}.txt")
        self.screen = Screen(self.map.block_size)
        self.drawer = Drawer(self.screen)
        self.ray_casting = RayCasting()
        self.collected_keys = 0
        self.max_key_quantity = 0
        self.keys = self.get_keys()
        self.key = None
        self.mouse = pygame.mouse
        self.FPS = 60
        self.clock = pygame.time.Clock()
        self.player = Player(self.map.walls, self.map.block_size, self.map.player_position, self.cheats)
        self.hunter = Hunter(self.map, self.map.block_size)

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
            self.drawer.clear()
            self.events()
            self.player.movement(self.key)
            self.player.change_angle(self.mouse.get_pos(), self.screen.center)
            self.drawer.draw(self.player, self.hunter, self.map, self.keys, self.collected_keys, self.max_key_quantity, self.cheats)
            self.hunter.ray_cast(self.player.position)
            self.hunter.hunt()
            self.hunter.walk()
            self.player.set_visible_blocks(self.ray_casting, self.map)
            self.sound.change_sounds(self.hunter.start_hunt_flag, self.hunter.end_hunt_flag)
            self.clock.tick(self.FPS)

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

    def check_if_die(self):
        distance = get_length(self.player.x - self.hunter.x, self.player.y - self.hunter.y)

        if distance < 2 * self.player.radius:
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
                if position == self.player.get_edge_position(self.player.position):
                    key_position_x = position[0] + self.map.half_block_size
                    key_position_y = position[1] + self.map.half_block_size
                    distances_to_key = key_position_x - self.player.x, key_position_y - self.player.y

                    if get_length(distances_to_key[0], distances_to_key[1]) < 2 * self.player.radius:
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