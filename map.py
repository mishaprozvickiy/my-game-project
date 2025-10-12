import networkx


class Map:
    def __init__(self, map_file):
        self.block_size = 70
        self.half_block_size = self.block_size // 2
        self.player_position = None
        self.hunter_position = None
        self.player_edge_position = None
        self.hunter_edge_position = None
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

                    if elem == "W":
                        walls.add(position)

                    elif elem == ".":
                        floors.add(position)

                    elif elem == "P":
                        floors.add(position)
                        self.player_position = position[0] + self.block_size // 2, position[1] + self.block_size // 2
                        self.player_edge_position = position

                    elif elem == "H":
                        floors.add(position)
                        self.hunter_position = position[0] + self.block_size // 2, position[1] + self.block_size // 2
                        self.hunter_edge_position = position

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

    def get_block_edge_position(self, position):
        return position[0] // self.block_size * self.block_size, position[1] // self.block_size * self.block_size