import pygame
from math_functions import *


class Player:
    def __init__(self, walls, block_size, position, cheats):
        self.cheats = cheats
        self.position = self.x, self.y = position
        self.walls = walls
        self.block_size = block_size
        self.max_energy = 1500
        self.energy = self.max_energy
        self.normal_speed = 3 if not cheats else 10
        self.doubled_speed = self.normal_speed * 2
        self.speed = self.normal_speed
        self.angle = 0
        self.radius = 20
        self.functions = self.check_up, self.check_left, self.check_down, self.check_right
        self.flags = None
        self.is_moving = False
        self.visible_blocks = set()

    def set_visible_blocks(self, ray_casting, map_):
        self.visible_blocks = ray_casting.get_visible_blocks(self, map_)

    def reset_flags(self):
        self.flags = [1] * 4

    def get_edge_position(self, position = None):
        if position:
            return position[0] // self.block_size * self.block_size, position[1] // self.block_size * self.block_size

        return self.x // self.block_size * self.block_size, self.y // self.block_size * self.block_size

    def movement(self, key):
        if any(key):
            self.reset_flags()
            position = self.x + self.radius, self.y + self.radius
            edge_position = self.get_edge_position(position)

            if edge_position in self.walls:
                up_tracker = position[0], position[1] - 6
                left_tracker = position[0] - 6, position[1]
                up_tracker_edge_position = self.get_edge_position(up_tracker)
                left_tracker_edge_position = self.get_edge_position(left_tracker)

                if up_tracker_edge_position in self.walls and left_tracker_edge_position in self.walls:
                    self.flags[2] = 0
                    self.flags[3] = 0

                elif up_tracker_edge_position not in self.walls and left_tracker_edge_position in self.walls:
                    self.flags[2] = 0

                elif up_tracker_edge_position in self.walls and left_tracker_edge_position not in self.walls:
                    self.flags[3] = 0

            position = self.x - self.radius, self.y + self.radius
            edge_position = self.get_edge_position(position)

            if edge_position in self.walls:
                right_tracker = position[0] + 6, position[1]
                up_tracker = position[0], position[1] - 6
                right_tracker_edge_position = self.get_edge_position(right_tracker)
                up_tracker_edge_position = self.get_edge_position(up_tracker)

                if right_tracker_edge_position in self.walls and up_tracker_edge_position in self.walls:
                    self.flags[1] = 0
                    self.flags[2] = 0

                elif right_tracker_edge_position not in self.walls and up_tracker_edge_position in self.walls:
                    self.flags[1] = 0

                elif right_tracker_edge_position in self.walls and up_tracker_edge_position not in self.walls:
                    self.flags[2] = 0

            position = self.x - self.radius, self.y - self.radius
            edge_position = self.get_edge_position(position)

            if edge_position in self.walls:
                down_tracker = position[0], position[1] + 6
                right_tracker = position[0] + 6, position[1]
                down_tracker_edge_position = self.get_edge_position(down_tracker)
                right_tracker_edge_position = self.get_edge_position(right_tracker)

                if down_tracker_edge_position in self.walls and right_tracker_edge_position in self.walls:
                    self.flags[0] = 0
                    self.flags[1] = 0

                elif down_tracker_edge_position not in self.walls and right_tracker_edge_position in self.walls:
                    self.flags[0] = 0

                elif down_tracker_edge_position in self.walls and right_tracker_edge_position not in self.walls:
                    self.flags[1] = 0

            position = self.x + self.radius, self.y - self.radius
            edge_position = self.get_edge_position(position)

            if edge_position in self.walls:
                left_tracker = position[0] - 6, position[1]
                down_tracker = position[0], position[1] + 6
                left_tracker_edge_position = self.get_edge_position(left_tracker)
                down_tracker_edge_position = self.get_edge_position(down_tracker)

                if left_tracker_edge_position in self.walls and down_tracker_edge_position in self.walls:
                    self.flags[3] = 0
                    self.flags[0] = 0

                elif left_tracker_edge_position not in self.walls and down_tracker_edge_position in self.walls:
                    self.flags[3] = 0

                elif left_tracker_edge_position in self.walls and down_tracker_edge_position not in self.walls:
                    self.flags[0] = 0

            self.check_keys(key)

        if self.is_moving and key[pygame.K_LSHIFT] and self.energy >= 5:
            self.speed = self.doubled_speed
            self.decrease_energy()
            self.is_moving = False

        elif not key[pygame.K_LSHIFT] or self.energy >= 5:
            self.speed = self.normal_speed
            self.increase_energy()

        else:
            self.speed = self.normal_speed

    def check_keys(self, key):
        for i, flag in enumerate(self.flags):
            if flag:
                self.functions[i](key)

    def check_up(self, key):
        if key[pygame.K_w] or key[pygame.K_UP]:
            self.change_position(0, -self.speed)
            self.is_moving = True

    def check_left(self, key):
        if key[pygame.K_a] or key[pygame.K_LEFT]:
            self.change_position(-self.speed, 0)
            self.is_moving = True

    def check_down(self, key):
        if key[pygame.K_s] or key[pygame.K_DOWN]:
            self.change_position(0, self.speed)
            self.is_moving = True

    def check_right(self, key):
        if key[pygame.K_d] or key[pygame.K_RIGHT]:
            self.change_position(self.speed, 0)
            self.is_moving = True

    def change_position(self, dx, dy):
        self.position = self.x, self.y = self.x + dx, self.y + dy

    def change_angle(self, mouse_position, center):
        vector = mouse_position[0] - center[0], center[1] - mouse_position[1]
        self.angle = get_angle(vector[0], vector[1])

    def increase_energy(self):
        if self.energy < self.max_energy:
            self.energy += 1

    def decrease_energy(self):
        if self.energy >= 5 and not self.cheats:
            self.energy -= 5

    def get_position(self):
        return self.position

    def get_x(self):
        return self.x

    def get_y(self):
        return self.y

    def get_angle(self):
        return self.angle

    def get_energy(self):
        return self.energy

    def get_max_energy(self):
        return self.max_energy

    def get_speed(self):
        return self.speed

    def get_radius(self):
        return self.radius