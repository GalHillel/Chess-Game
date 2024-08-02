import pygame
import os
from constants import *

# Constants
TEXT_COLOR = pygame.Color("#000000")  # Black color for text
FONT_SIZE = 90
GAME_OVER_IMAGE_PATH = os.path.join(ASSETS_FOLDER, "game_over.png")


class GameoverDrawer:
    def __init__(self, window, top_text):
        """
        Initializes the GameoverDrawer class.

        Args:
            window (pygame.Surface): The window surface.
            top_text (str): The text to be displayed at the top.
        """
        self.window = window
        self.top_text = top_text

        # Initialize the font
        self.font = pygame.font.SysFont("Arial", FONT_SIZE, bold=True)

        # Load the background image
        self.background_surface = pygame.image.load(GAME_OVER_IMAGE_PATH).convert()
        self.background_surface = pygame.transform.scale(
            self.background_surface, (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        # Create the text surface
        self.text_surface = self.__make_text_surface()

    def draw(self):
        """
        Draws the game over screen on the window.
        """
        # Blit the background and text surfaces onto the window
        self.window.blit(self.background_surface, (0, 0))
        self.window.blit(
            self.text_surface,
            (
                WINDOW_WIDTH // 2 - self.text_surface.get_width() // 2,
                50,  # Positioning the text 50 pixels from the top
            ),
        )

        # Update the display
        pygame.display.update()

    def __make_text_surface(self):
        """
        Creates a surface with the game over text centered on it.

        Returns:
            pygame.Surface: The surface with the game over text.
        """
        # Create a transparent surface for the text
        result = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA, 32)

        # Render the text
        text_surface = self.font.render(self.top_text, True, TEXT_COLOR)

        # Center the text on the surface horizontally, but position it near the top
        text_rect = text_surface.get_rect()
        text_rect.centerx = WINDOW_WIDTH // 2
        text_rect.y = 50  # Positioning the text 50 pixels from the top

        # Blit the text onto the surface
        result.blit(text_surface, text_rect)
        return result
