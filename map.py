import networkx


class Map:
    def __init__(self, map_file, block_size):
        self.block_size = block_size
        self.str_walls = "WS"
        self.str_floors = ".,-"
        self.width, self.height, self.walls, self.floors, self.field_graph = self.get_map(map_file)

    def get_map(self, map_file):
        walls = set()
        floors = set()
        field_graph = networkx.Graph()
        height = 0

        with open(map_file, "r") as file:
            for j, line in enumerate(file.readlines()):
                height += 1
                line = line.replace("\n", "")

                for i, elem in enumerate(line):
                    position = i * self.block_size, j * self.block_size

                    if elem in self.str_walls:
                        walls.add(position)

                    else:
                        floors.add(position)

        width = len(line)

        for position in floors:
            for k in range(-1, 2):
                for l in range(-1, 2):
                    if not k and not l:
                        continue

                    neighbour = position[0] + k * self.block_size, position[1] + l * self.block_size

                    if neighbour in floors:
                        if (k + l) % 2:
                            weight = 1

                        else:
                            weight = 1.1

                        field_graph.add_edge(position, neighbour, weight=weight)

        return width, height, walls, floors, field_graph