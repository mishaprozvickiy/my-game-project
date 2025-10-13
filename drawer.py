import pygame
from math_functions import cos, sin
from color import Color
from assets import Assets


class Drawer:
    def __init__(self, screen):
        self.screen = screen
        self.assets = Assets()

    def draw_keys(self, keys, player):
        for key in keys:
            if key in player.visible_blocks:
                keys_position_x = self.screen.center[0] + key[0] - player.x
                keys_position_y = self.screen.center[1] + key[1] - player.y
                position = keys_position_x, keys_position_y
                self.screen.sc.blit(self.assets.assets["key"], position)

    def draw_player(self, player, map_):
        angle = player.angle
        bias = map_.half_block_size + abs(abs(cos(angle + 45)) - abs(sin(angle + 45))) * 15
        position = self.screen.center[0] - bias, self.screen.center[1] - bias
        self.screen.sc.blit(pygame.transform.rotate(self.assets.assets["player"], player.angle), position)

    def draw_hunter(self, hunter, player, map_, cheats):
        if cheats or hunter.get_edge_position() in player.visible_blocks:
            hunter_position_x = self.screen.center[0] + hunter.x - player.x - map_.half_block_size
            hunter_position_y = self.screen.center[1] + hunter.y - player.y - map_.half_block_size
            angle = hunter.angle
            bias = abs(abs(cos(angle + 45)) - abs(sin(angle + 45))) * 15
            position = hunter_position_x - bias, hunter_position_y - bias
            self.screen.sc.blit(pygame.transform.rotate(self.assets.assets["hunter"], hunter.angle), position)

    def draw_energy_bar(self, player):
        self.screen.sc.blit(self.assets.assets["energy_bar"], (0, 0))
        pygame.draw.rect(self.screen.sc, Color.GREEN, ((33, 24), (player.energy // 2, 20)))

    def draw_digit(self, digit, x, y):
        digit_image = pygame.image.load(f"assets/digits/{digit}.png")
        self.screen.sc.blit(digit_image, (x, y))

    def draw_key_information(self, collected_keys, max_key_quantity):
        for i, digit in enumerate(str(collected_keys)):
            self.draw_digit(digit, 1600 + 60 * i, 20)

        slash = pygame.image.load("assets/slash.png")
        self.screen.sc.blit(slash, (1730, 20))

        for i, digit in enumerate(str(max_key_quantity)):
            self.draw_digit(digit, 1800 + 60 * i, 20)

    def draw(self, player, hunter, map_, keys, collected_keys, max_key_quantity, cheats):
        player_indexes = player.x // map_.block_size, player.y // map_.block_size
        first_width_index = player_indexes[0] - self.screen.half_block_quantity[0]
        first_height_index = player_indexes[1] - self.screen.half_block_quantity[1]
        last_width_index = player_indexes[0] + self.screen.half_block_quantity[0]
        last_height_index = player_indexes[1] + self.screen.half_block_quantity[1]
        player_bias = player.x % map_.block_size, player.y % map_.block_size
        first_limited_width_index = first_width_index * (not first_width_index < 0)
        first_limited_height_index = first_height_index * (not first_height_index < 0)
        width_index = last_width_index + 1 > map_.width
        height_index = last_height_index + 1 > map_.height
        last_limited_width_index = (last_width_index + 1, map_.width)[width_index]
        last_limited_height_index = (last_height_index + 1, map_.height)[height_index]

        for j in range(first_limited_height_index, last_limited_height_index):
            for i in range(first_limited_width_index, last_limited_width_index):
                width_bias = self.screen.half_block_quantity[0] * map_.block_size - self.screen.width / 2
                height_bias = self.screen.half_block_quantity[1] * map_.block_size - self.screen.height / 2
                width_position = i * map_.block_size - first_width_index * map_.block_size - player_bias[0] - width_bias
                height_position = j * map_.block_size - first_height_index * map_.block_size - player_bias[1] - height_bias
                block_position = i * map_.block_size, j * map_.block_size

                if block_position in map_.walls and block_position in player.visible_blocks:
                    self.screen.sc.blit(self.assets.assets["wall"], (width_position, height_position))

                elif block_position in map_.walls and block_position not in player.visible_blocks:
                    self.screen.sc.blit(self.assets.assets["dark_wall"], (width_position, height_position))

                elif block_position in map_.floors and block_position in player.visible_blocks:
                    self.screen.sc.blit(self.assets.assets["floor"], (width_position, height_position))

                elif block_position in map_.floors and block_position not in player.visible_blocks:
                    self.screen.sc.blit(self.assets.assets["dark_floor"], (width_position, height_position))

        self.draw_keys(keys, player)
        self.draw_player(player, map_)
        self.draw_hunter(hunter, player, map_, cheats)
        self.draw_energy_bar(player)
        self.draw_key_information(collected_keys, max_key_quantity)
        pygame.display.flip()

    def clear(self):
        self.screen.sc.fill(Color.BLACK)