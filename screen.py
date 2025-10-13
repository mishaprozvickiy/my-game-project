import pygame


class Screen:
    def __init__(self, map_block_size):
        self.display = self.width, self.height = 1920, 1080
        self.center = self.width // 2, self.height // 2
        self.block_quantity = self.width // map_block_size + 2, self.height // map_block_size + 2
        self.half_block_quantity = self.block_quantity[0] // 2, self.block_quantity[1] // 2
        self.sc = pygame.display.set_mode(self.display)