# src/main.py
import pygame
from constants import *
from Game.controllers import Menu

# The main for running the game
def main():
    pygame.init()
    pygame.font.init()
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Chess")
    icon = pygame.transform.smoothscale(
        pygame.image.load(ICON_PATH), (ICON_SIZE, ICON_SIZE)
    )
    pygame.display.set_icon(icon)
    menu = Menu(window)
    menu.start()
    pygame.quit()


if __name__ == "__main__":
    main()
