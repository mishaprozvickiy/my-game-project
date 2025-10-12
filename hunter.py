from math_functions import *
from random import choice
from timer import Timer
import networkx


class Hunter:
    def __init__(self, class_map, block_size):
        self.position = self.x, self.y = class_map.hunter_position
        self.map = class_map
        self.block_size = block_size
        self.half_block_size = block_size // 2
        self.normal_speed = 3
        self.hunt_speed = 5
        self.speed = self.normal_speed
        self.angle = 0
        self.radius = 20
        self.small_radius = int(0.6 * self.radius)
        self.depth = 50
        self.max_distance = 900
        self.hunt_flag = False
        self.start_hunt_flag = False
        self.end_hunt_flag = False
        self.walk_flag = False
        self.target_position = None
        self.lengths = None
        self.target_positions = None
        self.shortcut_path = None
        self.timer = Timer()

    def hunt(self):
        self.end_hunt_flag = False

        if self.hunt_flag:
            self.change_position(self.speed * cos(self.angle), -self.speed * sin(self.angle))
            distance = get_length(self.x - self.target_position[0], self.y - self.target_position[1])

            if distance < self.radius:
                self.end_hunt_flag = True
                self.hunt_flag = False
                self.target_position = None
                self.speed = self.normal_speed

    def walk(self):
        if self.walk_flag and self.timer.check_timer():
            position = self.shortcut_path[-1]
            position = position[0] + self.half_block_size, position[1] + self.half_block_size
            self.angle = get_angle(position[0] - self.x, self.y - position[1])
            self.change_position(self.speed * cos(self.angle), -self.speed * sin(self.angle))
            distance = get_length(self.x - position[0], self.y - position[1])

            if distance <= 2 * self.normal_speed:
                self.shortcut_path.pop()

                if not self.shortcut_path:
                    self.walk_flag = False
                    self.timer.create_timer(2)

    def change_position(self, dx, dy):
        self.position = self.x, self.y = self.x + dx, self.y + dy

    def ray_cast(self, player_position):
        # TODO: пофиксить баг с срезанием углов
        self.start_hunt_flag = False
        angle = get_angle(player_position[0] - self.x, self.y - player_position[1])
        side_angle = angle + 90
        length_to_player = get_length(self.x - player_position[0], self.y - player_position[1])

        for bias in range(-self.small_radius, self.small_radius + 1, 2 * self.small_radius):
            ray_position = [self.x + bias * cos(side_angle), self.y + bias * sin(side_angle)]

            while True:
                edge_position = self.get_edge_position(ray_position)
                length_to_ray = get_length(self.x - ray_position[0], self.y - ray_position[1])

                if edge_position in self.map.walls or length_to_ray >= self.max_distance:
                    return  # TODO: return -> counter += 1, if counter == 2: return

                if length_to_player <= length_to_ray or edge_position == self.get_edge_position(player_position):
                    break  # TODO: break -> function for hunt on player (100% starting hunt there)

                if cos(angle) > 0:
                    x1 = ray_position[0] // self.block_size * self.block_size + self.block_size - ray_position[0]
                    y1 = -x1 * tg(angle)

                else:
                    x1 = ray_position[0] // self.block_size * self.block_size - ray_position[0]
                    y1 = x1 * tg(180 - angle)

                vertical_line = get_length(x1, y1)

                if sin(angle) > 0:
                    y2 = ray_position[1] // self.block_size * self.block_size - ray_position[1]
                    x2 = -y2 * tg(90 - angle)

                else:
                    y2 = ray_position[1] // self.block_size * self.block_size + self.block_size - ray_position[1]
                    x2 = -y2 * tg(270 - angle)

                horizontal_line = get_length(x2, y2)

                if vertical_line < horizontal_line:
                    ray_bias = x1 + cos(angle), y1 - sin(angle)

                else:
                    ray_bias = x2 + cos(angle), y2 - sin(angle)

                ray_position[0] += ray_bias[0]
                ray_position[1] += ray_bias[1]

        if not self.hunt_flag:
            self.start_hunt_flag = True

        self.angle = angle
        self.hunt_flag = True
        self.walk_flag = False
        self.target_position = player_position
        self.speed = self.hunt_speed

    def fix_shortcut(self):
        path = self.shortcut_path.copy()
        index = 1

        for i in range(len(path) - 1):
            j = i + 1
            block1 = path[i][0], path[j][1]
            block2 = path[j][0], path[i][1]

            if block1 in self.map.walls:
                self.shortcut_path.insert(index, block2)
                index += 1

            elif block2 in self.map.walls:
                self.shortcut_path.insert(index, block1)
                index += 1

            index += 1

    def shortcut(self):
        if self.hunt_flag or self.walk_flag:
            return

        edge_position = self.get_edge_position()
        target_position = choice(list(self.map.floors))
        self.shortcut_path = networkx.shortest_path(self.map.field_graph, source=target_position,
                                                    target=edge_position, weight="weight")
        self.fix_shortcut()
        self.walk_flag = True

    def get_edge_position(self, position = None):
        if position:
            return position[0] // self.block_size * self.block_size, \
                position[1] // self.block_size * self.block_size

        return self.position[0] // self.block_size * self.block_size, \
            self.position[1] // self.block_size * self.block_size

    def get_position(self):
        return self.position

    def get_x(self):
        return self.x

    def get_y(self):
        return self.y

    def get_radius(self):
        return self.radius

    def get_angle(self):
        return self.angle

    def get_shortcut_path(self):
        return self.shortcut_path

    def get_start_hunt_flag(self):
        return self.start_hunt_flag

    def get_end_hunt_flag(self):
        return self.end_hunt_flag