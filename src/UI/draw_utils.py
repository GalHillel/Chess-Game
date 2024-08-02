import pygame
from constants import *

def colored_rectangle_border(x_start, y_start, width, height, color, thickness):
    """
    Creates a list of colored borders for a rectangle.

    Args:
        x_start (int): The x-coordinate of the top-left corner.
        y_start (int): The y-coordinate of the top-left corner.
        width (int): The width of the rectangle.
        height (int): The height of the rectangle.
        color (pygame.Color): The color of the borders.
        thickness (int): The thickness of the borders.

    Returns:
        list: A list of tuples containing the color and the border rectangle.
    """
    result = []

    y_end = y_start + height - thickness
    x_end = x_start + width - thickness

    # Append borders (top, left, bottom, right)
    result.append((color, pygame.Rect(x_start, y_start, width, thickness)))  # top
    result.append((color, pygame.Rect(x_start, y_start, thickness, height)))  # left
    result.append((color, pygame.Rect(x_start, y_end, width, thickness)))  # bottom
    result.append((color, pygame.Rect(x_end, y_start, thickness, height)))  # right

    return result


def make_button_surface(font, rect, text, color):
    surface = pygame.Surface(rect.size)
    surface.fill(color)
    text_surface = font.render(text, True, pygame.Color("white"))
    text_rect = text_surface.get_rect(center=(rect.width // 2, rect.height // 2))
    surface.blit(text_surface, text_rect)
    return surface


def make_gradient_background(color1, color2):
    width, height = WINDOW_WIDTH, WINDOW_HEIGHT
    background = pygame.Surface((width, height))
    for y in range(height):
        color = pygame.Color(
            (color1.r * (height - y) + color2.r * y) // height,
            (color1.g * (height - y) + color2.g * y) // height,
            (color1.b * (height - y) + color2.b * y) // height,
        )
        pygame.draw.line(background, color, (0, y), (width, y))
    return background
