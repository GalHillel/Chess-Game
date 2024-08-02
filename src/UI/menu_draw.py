import pygame
import os
import sys
from constants import *
from UI.draw_utils import make_button_surface
import UI.piece_sprites as piece_sprites

# Constants
BUTTON_COLOR = pygame.Color("#C4A484")  # Brown color
BUTTON_HOVER_COLOR = pygame.Color("#5C3317")
BUTTON_TEXT_COLOR = pygame.Color("#FFFFFF")
PLAY_WITH_AI_TEXT = "Play With AI"
TWO_PLAYERS_TEXT = "Play With Friend"
AI_LEVEL_TEXT = "AI Level: Easy"  # Initial AI level text
QUIT_TEXT = "Exit"
BACKGROUND_IMAGE_PATH = os.path.join(ASSETS_FOLDER, "chess_background.png")
AI_LEVELS = ["Easy", "Medium", "Hard"]  # AI Levels


class MenuDrawer:
    button_font_size = 20  # Smaller font size for inscriptions

    def __init__(self, window):
        """
        Initializes the MenuDrawer class.

        Args:
            window (pygame.Surface): The window surface.
        """
        self.window = window
        self.button_font = pygame.font.SysFont("Arial", self.button_font_size)

        self.background_surface = pygame.image.load(BACKGROUND_IMAGE_PATH).convert()
        self.background_surface = pygame.transform.scale(
            self.background_surface, (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        self.play_with_ai_button = None
        self.play_with_ai_button_surface = None
        self.two_players_button = None
        self.two_players_button_surface = None
        self.ai_level_button = None
        self.ai_level_button_surface = None
        self.quit_button = None
        self.quit_button_surface = None

        self.selected_ai_level = 2  # Default AI level

        self.__make_buttons()

    def draw(self):
        """
        Draws the main menu screen.
        """
        self.window.blit(self.background_surface, (0, 0))

        self.window.blit(
            self.play_with_ai_button_surface, self.play_with_ai_button.topleft
        )
        self.window.blit(
            self.two_players_button_surface, self.two_players_button.topleft
        )
        self.window.blit(self.ai_level_button_surface, self.ai_level_button.topleft)
        self.window.blit(self.quit_button_surface, self.quit_button.topleft)

        pygame.display.update()

    def __make_buttons(self):
        """
        Creates the buttons for the main menu.
        """
        button_width = WINDOW_WIDTH // 6
        button_height = WINDOW_HEIGHT // 15
        total_buttons = 4
        spacing = (WINDOW_WIDTH - total_buttons * button_width) // (total_buttons + 1)
        y_position = WINDOW_HEIGHT - button_height - 30  # 30 pixels from the bottom

        x = spacing
        self.play_with_ai_button = pygame.Rect(
            x, y_position, button_width, button_height
        )
        self.play_with_ai_button_surface = self.__create_button_surface(
            self.play_with_ai_button, PLAY_WITH_AI_TEXT
        )

        x += button_width + spacing
        self.two_players_button = pygame.Rect(
            x, y_position, button_width, button_height
        )
        self.two_players_button_surface = self.__create_button_surface(
            self.two_players_button, TWO_PLAYERS_TEXT
        )

        x += button_width + spacing
        self.ai_level_button = pygame.Rect(x, y_position, button_width, button_height)
        self.__update_ai_level_button()

        x += button_width + spacing
        self.quit_button = pygame.Rect(x, y_position, button_width, button_height)
        self.quit_button_surface = self.__create_button_surface(
            self.quit_button, QUIT_TEXT
        )

    def __create_button_surface(self, rect, text):
        """
        Creates a surface for a button with rounded corners and a background color.

        Args:
            rect (pygame.Rect): The rectangle representing the button.
            text (str): The text to display on the button.

        Returns:
            pygame.Surface: The surface with the button.
        """
        surface = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(surface, BUTTON_COLOR, surface.get_rect(), border_radius=20)
        text_surface = self.button_font.render(text, True, BUTTON_TEXT_COLOR)
        text_rect = text_surface.get_rect(center=(rect.width // 2, rect.height // 2))
        surface.blit(text_surface, text_rect)
        return surface

    def __update_ai_level_button(self):
        """
        Updates the AI level button text.
        """
        ai_level_text = f"AI Level: {AI_LEVELS[self.selected_ai_level]}"
        self.ai_level_button_surface = self.__create_button_surface(
            self.ai_level_button, ai_level_text
        )

    def handle_event(self, event):
        """
        Handles events on the main menu screen.

        Args:
            event (pygame.event.Event): The event to handle.

        Returns:
            str: The next state of the game.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.play_with_ai_button.collidepoint(event.pos):
                return "start_game_with_ai"
            elif self.two_players_button.collidepoint(event.pos):
                return "start_game_two_players"
            elif self.ai_level_button.collidepoint(event.pos):
                self.selected_ai_level = (self.selected_ai_level + 1) % len(AI_LEVELS)
                self.__update_ai_level_button()
            elif self.quit_button.collidepoint(event.pos):
                pygame.quit()
                sys.exit()

        return "main_menu"
