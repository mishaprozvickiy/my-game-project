import time

from math_functions import *
from random import randint, choices, choice
from timer import Timer
import networkx


class Hunter:
    def __init__(self, field_graph, set_map, block_size):
        self.position = self.x, self.y = 2940, 3360  # 4200, 4200
        self.field_graph = field_graph
        self.map1 = set_map[1]
        self.map = list(set_map[0]), set_map[2], set_map[0]
        self.all_map = list(set_map[0]) + list(set_map[1])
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
        self.probabilities = None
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
        self.start_hunt_flag = False
        angle = get_angle(player_position[0] - self.x, self.y - player_position[1])
        side_angle = angle + 90
        length_to_player = get_length(self.x - player_position[0], self.y - player_position[1])

        for bias in range(-self.small_radius, self.small_radius + 1, 2 * self.small_radius):
            ray_position = [self.x + bias * cos(side_angle), self.y + bias * sin(side_angle)]

            while True:
                edge_position = self.get_edge_position(ray_position)
                length_to_ray = get_length(self.x - ray_position[0], self.y - ray_position[1])

                if edge_position in self.map[2] or length_to_ray >= self.max_distance:
                    return

                if length_to_player <= length_to_ray or edge_position == self.get_edge_position(player_position):
                    break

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

    def shortcut(self):
        start = time.monotonic()
        if self.hunt_flag or self.walk_flag:
            return

        edge_position = self.get_edge_position()

        # print(self.map1, "!!!")
        target_position = choice(list(self.map1))
        # print("!!!")
        # print(len(self.field_graph.edges()))
        self.shortcut_path = networkx.shortest_path(self.field_graph, source=target_position, target=edge_position, weight="weight")
        # print(self.shortcut_path)
        self.walk_flag = True
        print(time.monotonic() - start)
        return

        current_blocks = [edge_position]
        past_blocks = {edge_position}
        self.target_positions = []
        self.lengths = [[edge_position], [1]]

        for _ in range(self.depth):
            new_blocks = []

            for block_position in current_blocks:
                new_blocks.extend(self.new_current_dots(block_position, past_blocks))

            current_blocks = new_blocks

        self.target_positions += current_blocks

        if edge_position in self.target_positions:
            self.target_positions.remove(edge_position)

        self.get_probabilities()
        block = self.get_random_block()
        self.shortcut_path = [block]

        while True:
            blocks = [(block[0] + self.block_size, block[1]),
                      (block[0], block[1] + self.block_size),
                      (block[0] - self.block_size, block[1]),
                      (block[0], block[1] - self.block_size),
                      (block[0] + self.block_size, block[1] + self.block_size),
                      (block[0] - self.block_size, block[1] + self.block_size),
                      (block[0] - self.block_size, block[1] - self.block_size),
                      (block[0] + self.block_size, block[1] - self.block_size)]

            minimal = math.inf
            minimal_index = 0

            for index, block_position in enumerate(blocks):
                try:
                    length_index = self.lengths[0].index(block_position)
                    length = self.lengths[1][length_index]

                    if length < minimal:
                        block = block_position
                        minimal_index = index
                        minimal = length

                except ValueError:
                    pass

            if minimal_index > 3:
                first_nearest_index = minimal_index - 4
                second_nearest_index = (first_nearest_index + 1) % 4

                try:
                    self.map[0].index(blocks[first_nearest_index])
                    self.shortcut_path.append(blocks[second_nearest_index])

                except ValueError:
                    pass

                try:
                    self.map[0].index(blocks[second_nearest_index])
                    self.shortcut_path.append(blocks[first_nearest_index])

                except ValueError:
                    pass

                if edge_position in blocks:
                    break

            self.shortcut_path.append(block)

            if block == edge_position:
                break

        self.walk_flag = True

    def new_current_dots(self, block, past_blocks):
        blocks = [(block[0] - self.block_size, block[1]),
                  (block[0] + self.block_size, block[1]),
                  (block[0], block[1] - self.block_size),
                  (block[0], block[1] + self.block_size),
                  (block[0] + self.block_size, block[1] + self.block_size),
                  (block[0] - self.block_size, block[1] + self.block_size),
                  (block[0] + self.block_size, block[1] - self.block_size),
                  (block[0] - self.block_size, block[1] - self.block_size)]

        new_blocks = []
        number_of_passes = 0

        for i, position in enumerate(blocks):
            if position in self.map[2]:
                if position not in past_blocks:
                    past_blocks.add(position)

            else:
                if position not in past_blocks:
                    new_blocks.append(position)
                    past_blocks.add(position)
                    self.lengths[0].append(position)
                    self.lengths[1].append(self.lengths[1][self.lengths[0].index(block)] + 1)

                if i < 4:
                    number_of_passes += 1

        if number_of_passes == 1 and block != self.position:
            self.target_positions.append(block)

        return new_blocks

    def get_edge_position(self, position = None):
        if position:
            return position[0] // self.block_size * self.block_size, \
                position[1] // self.block_size * self.block_size

        return self.position[0] // self.block_size * self.block_size, \
            self.position[1] // self.block_size * self.block_size

    def get_probabilities(self):
        self.probabilities = []

        for position in self.target_positions:
            length_index = self.lengths[0].index(position)
            probability = self.lengths[1][length_index]
            self.probabilities.append(probability)

    def get_random_block(self):
        return choices(self.target_positions, self.probabilities)[0]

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