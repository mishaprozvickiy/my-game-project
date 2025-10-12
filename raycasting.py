# player ray casting
from math_functions import cos, sin, tg, get_length


class RayCasting:
    number_of_rays = 300
    FOV = 40
    half_FOV = FOV // 2
    delta_angle = FOV / (number_of_rays - 1)
    max_distance = 450

    def get_visible_blocks(self, player, map_):
        visible_blocks = set()
        first_angle = player.get_angle() - self.half_FOV

        for ray_index in range(self.number_of_rays):
            ray_angle = first_angle + ray_index * self.delta_angle
            ray_position = list(player.get_position())

            while (bias_ray_position := map_.get_block_edge_position(ray_position)) not in map_.walls:
                visible_blocks.add(bias_ray_position)

                if cos(ray_angle) > 0:
                    x1 = ray_position[0] // map_.block_size * map_.block_size + map_.block_size - ray_position[0]
                    y1 = -x1 * tg(ray_angle)

                else:
                    x1 = ray_position[0] // map_.block_size * map_.block_size - ray_position[0]
                    y1 = x1 * tg(180 - ray_angle)

                vertical_line = get_length(x1, y1)

                if sin(ray_angle) > 0:
                    y2 = ray_position[1] // map_.block_size * map_.block_size - ray_position[1]
                    x2 = -y2 * tg(90 - ray_angle)

                else:
                    y2 = ray_position[1] // map_.block_size * map_.block_size + map_.block_size - ray_position[1]
                    x2 = -y2 * tg(270 - ray_angle)

                horizontal_line = get_length(x2, y2)

                if vertical_line < horizontal_line:
                    ray_bias = x1 + cos(ray_angle), y1 - sin(ray_angle)

                else:
                    ray_bias = x2 + cos(ray_angle), y2 - sin(ray_angle)

                width_distance = player.get_x() - ray_position[0] - ray_bias[0]
                height_distance = player.get_y() - ray_position[1] - ray_bias[1]

                if get_length(width_distance, height_distance) >= self.max_distance:
                    width_ray_position = player.get_x() + cos(ray_angle) * self.max_distance
                    height_ray_position = player.get_y() - sin(ray_angle) * self.max_distance
                    ray_position = width_ray_position, height_ray_position
                    break

                ray_position[0] += ray_bias[0]
                ray_position[1] += ray_bias[1]

            bias_ray_position = map_.get_block_edge_position(ray_position)
            visible_blocks.add(bias_ray_position)

        return visible_blocks