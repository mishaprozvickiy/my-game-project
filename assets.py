import pygame


class Assets:
    def __init__(self):
        self.assets_folder = "assets/"

        self.asset_names = "floor.jpg", \
                           "wall.jpg", \
                           "dark_floor.jpg", \
                           "dark_wall.jpg", \
                           "player.png", \
                           "hunter.png", \
                           "key.png", \
                           "energy_bar.png"

        self.assets = self.get_assets()

    def get_assets(self):
        return {image[:-4]: pygame.image.load(self.assets_folder + image) for image in self.asset_names}