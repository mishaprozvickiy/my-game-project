import pygame
from game import Game


if __name__ == "__main__":
    pygame.init()
    pygame.mixer.init()
    pygame.mixer.music.set_endevent(pygame.USEREVENT + 1)
    pygame.display.set_caption("Wandering in the dark")
    pygame.display.set_icon(pygame.image.load("assets/icon.png"))
    game = Game()
    game.run()