import pygame
from constants import *
from Game.pieces import *
from UI.draw_utils import colored_rectangle_border
from Game.utils import BOARD_SIZE

# Arrays with 'fake pieces' used during pawn promotion
PROMOTION_ARRAY_WHITE = [
    Queen("w", 0, 0),
    Knight("w", 0, 1),
    Rook("w", 0, 2),
    Bishop("w", 0, 3),
]

PROMOTION_ARRAY_BLACK = [
    Bishop("b", 0, 4),
    Rook("b", 0, 5),
    Knight("b", 0, 6),
    Queen("b", 0, 7),
]

# Constants
BOARD_LIGHT_SQUARE_COLOR = pygame.Color("#946F51")
BOARD_DARK_SQUARE_COLOR = pygame.Color("#F0D9B5")
LINE_COLOR = pygame.Color("#000000")
LINE_THICKNESS = 2

# Coordinates
FONT_SIZE = int(SQUARE_SIZE * 0.27)
COORDINATE_MARGIN = SQUARE_SIZE * 0.075
LETTER_WIDTH = FONT_SIZE * 0.58  # This is just an estimate

# Special squares colors
POSITION_PREV_COLOR = pygame.Color("#FFFF3D")
POSITION_CURR_COLOR = pygame.Color("#FFD700")
SELECTED_PIECE_COLOR = pygame.Color("#2CBA41")
CHECK_COLOR = pygame.Color("#FF0000")

# Squares with colored outline
HIGHLIGHTED_BORDER_THICKNESS = 5
MOVE_COLOR = pygame.Color("#00FF00")
CAPTURE_COLOR = pygame.Color("#FF0000")

# Promotion window
PROMOTION_WINDOW_COLOR = pygame.Color("#FFFFFF")
PROMOTION_WINDOW_WIDTH = SQUARE_SIZE
PROMOTION_WINDOW_HEIGHT = SQUARE_SIZE * 4


def _prepare_empty_board_surface():
    """
    Returns a surface of an empty chessboard with alternating light/dark squares.

    Returns:
        pygame.Surface: The empty chessboard surface.
    """
    result = pygame.Surface(
        (BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA, 32
    )
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            x = i * SQUARE_SIZE
            y = j * SQUARE_SIZE
            color = (
                BOARD_DARK_SQUARE_COLOR
                if (i + j) % 2 == 0
                else BOARD_LIGHT_SQUARE_COLOR
            )
            pygame.draw.rect(
                result,
                color,
                pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE),
            )
    return result


def _prepare_coordinates_surface(font):
    """
    Returns a transparent surface with chessboard coordinates (letters for columns, numbers for rows).

    Args:
        font (pygame.font.Font): The font used for rendering coordinates.

    Returns:
        pygame.Surface: The coordinates surface.
    """
    result = pygame.Surface(
        (BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA, 32
    )
    for i in range(BOARD_SIZE):
        # Number
        x = int(COORDINATE_MARGIN)
        y = int(COORDINATE_MARGIN + i * SQUARE_SIZE)
        color = BOARD_LIGHT_SQUARE_COLOR if i % 2 == 0 else BOARD_DARK_SQUARE_COLOR
        surface = font.render(str(8 - i), True, color)
        result.blit(surface, (x, y))

        # Letter
        x = int(SQUARE_SIZE * (i + 1) - LETTER_WIDTH)
        y = int(BOARD_HEIGHT - FONT_SIZE - COORDINATE_MARGIN)
        color = BOARD_LIGHT_SQUARE_COLOR if i % 2 != 0 else BOARD_DARK_SQUARE_COLOR
        surface = font.render(chr(ord("a") + i), True, color)
        result.blit(surface, (x, y))

    return result


def _prepare_line_surface():
    """
    Returns a transparent surface with intersecting black lines.

    Returns:
        pygame.Surface: The line surface.
    """
    result = pygame.Surface(
        (BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA, 32
    )
    for i in range(BOARD_SIZE):
        length = i * SQUARE_SIZE - LINE_THICKNESS // 2
        vertical_line = pygame.Rect(length, 0, LINE_THICKNESS, BOARD_HEIGHT)
        horizontal_line = pygame.Rect(0, length, BOARD_WIDTH, LINE_THICKNESS)
        pygame.draw.rect(result, LINE_COLOR, vertical_line)
        pygame.draw.rect(result, LINE_COLOR, horizontal_line)
    return result


class GameDrawer:
    def __init__(self, board, window):
        """
        Initializes the GameDrawer class.

        Args:
            board (Board): The game board.
            window (pygame.Surface): The window surface.
        """
        self.board = board
        self.window = window
        self.coordinates_font = pygame.font.SysFont("Arial", FONT_SIZE)

        # Surfaces
        self.base_surface = pygame.Surface(
            (BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA, 32
        )
        self._coordinates_surface = _prepare_coordinates_surface(self.coordinates_font)
        self._empty_board_surface = _prepare_empty_board_surface()
        self._line_surface = _prepare_line_surface()

        # Cache
        self.cached_selected_piece = "default"  # Can't be initialized as None
        self.cached_turn_number = board.turn_number
        self.cached_board_surface = None
        self.cached_piece_to_promote = board.piece_to_promote

    def draw(
        self,
        selected_piece,
        moves,
        captures,
        dragged_piece,
        mouse_pos,
        piece_to_promote,
    ):
        """
        Draws the game state on the window.

        Args:
            selected_piece (Piece): The currently selected piece.
            moves (list): List of possible moves for the selected piece.
            captures (list): List of possible captures for the selected piece.
            dragged_piece (Piece): The piece being dragged by the mouse.
            mouse_pos (tuple): The current mouse position.
            piece_to_promote (Piece): The piece to be promoted.
        """
        # Refresh cache if needed
        if (
            selected_piece != self.cached_selected_piece
            or self.board.turn_number != self.cached_turn_number
            or self.cached_piece_to_promote != self.board.piece_to_promote
        ):
            self.__cache_full_board_surface(
                selected_piece, moves, captures, dragged_piece
            )

        self.window.blit(self.cached_board_surface, (0, 0))
        if dragged_piece is not None:
            self.__draw_dragged_piece(dragged_piece, mouse_pos)
        elif selected_piece is not None:
            x = selected_piece.x * SQUARE_SIZE
            y = selected_piece.y * SQUARE_SIZE
            self.window.blit(selected_piece.sprite, (x, y))
        if piece_to_promote is not None:
            self.draw_promotion_window(piece_to_promote)
        pygame.display.update()

    def draw_promotion_window(self, piece_to_promote):
        """
        Draws the pawn promotion window.

        Args:
            piece_to_promote (Piece): The pawn to be promoted.
        """
        if piece_to_promote.color == "w":
            x = piece_to_promote.x * SQUARE_SIZE
            y = piece_to_promote.y * SQUARE_SIZE
            pygame.draw.rect(
                self.window,
                PROMOTION_WINDOW_COLOR,
                pygame.Rect(x, y, PROMOTION_WINDOW_WIDTH, PROMOTION_WINDOW_HEIGHT),
            )
            for i, piece in enumerate(PROMOTION_ARRAY_WHITE):
                self.window.blit(piece.sprite, (x, i * SQUARE_SIZE))
                y_bottom = i * SQUARE_SIZE - LINE_THICKNESS // 2
                pygame.draw.rect(
                    self.window,
                    LINE_COLOR,
                    pygame.Rect(x, y_bottom, BOARD_WIDTH, LINE_THICKNESS),
                )
        else:
            x = piece_to_promote.x * SQUARE_SIZE
            y = (piece_to_promote.y - 3) * SQUARE_SIZE
            pygame.draw.rect(
                self.window,
                PROMOTION_WINDOW_COLOR,
                pygame.Rect(x, y, PROMOTION_WINDOW_WIDTH, PROMOTION_WINDOW_HEIGHT),
            )
            for i, piece in enumerate(PROMOTION_ARRAY_BLACK):
                self.window.blit(piece.sprite, (x, (i + 4) * SQUARE_SIZE))
                y_bottom = (i + 4) * SQUARE_SIZE - LINE_THICKNESS // 2
                pygame.draw.rect(
                    self.window,
                    LINE_COLOR,
                    pygame.Rect(x, y_bottom, BOARD_WIDTH, LINE_THICKNESS),
                )

    def __draw_dragged_piece(self, dragged_piece, mouse_pos):
        """
        Draws the piece being dragged by the mouse.

        Args:
            dragged_piece (Piece): The piece being dragged.
            mouse_pos (tuple): The current mouse position.
        """
        x = mouse_pos[0] - SQUARE_SIZE // 2
        y = mouse_pos[1] - SQUARE_SIZE // 2
        self.window.blit(dragged_piece.sprite, (x, y))

    def __cache_full_board_surface(
        self, selected_piece, moves, captures, dragged_piece
    ):
        """
        Creates a surface of a full chessboard and stores it into cache.

        Args:
            selected_piece (Piece): The currently selected piece.
            moves (list): List of possible moves for the selected piece.
            captures (list): List of possible captures for the selected piece.
            dragged_piece (Piece): The piece being dragged by the mouse.
        """
        result = self._empty_board_surface.copy()
        result.blit(
            self.__highlighted_squares_surface(selected_piece, moves, captures), (0, 0)
        )
        result.blit(self.__piece_sprites_surface(dragged_piece), (0, 0))
        result.blit(self._line_surface, (0, 0))
        result.blit(self._coordinates_surface, (0, 0))

        self.cached_board_surface = result
        self.cached_selected_piece = selected_piece
        self.cached_turn_number = self.board.turn_number
        self.cached_piece_to_promote = self.board.piece_to_promote

    def __piece_sprites_surface(self, dragged_piece):
        """
        Returns a transparent surface with all piece sprites, except for the dragged piece.

        Args:
            dragged_piece (Piece): The piece being dragged by the mouse.

        Returns:
            pygame.Surface: The piece sprites surface.
        """
        result = pygame.Surface(
            (BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA, 32
        )
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                x = i * SQUARE_SIZE
                y = j * SQUARE_SIZE
                piece = self.board.board_arr[i][j]
                if piece is not None and piece != dragged_piece:
                    result.blit(piece.sprite, (x, y))
        return result

    def __highlighted_squares_surface(self, selected_piece, moves, captures):
        """
        Returns a transparent surface with colored special squares.

        Args:
            selected_piece (Piece): The currently selected piece.
            moves (list): List of possible moves for the selected piece.
            captures (list): List of possible captures for the selected piece.

        Returns:
            pygame.Surface: The highlighted squares surface.
        """
        result = pygame.Surface(
            (BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA, 32
        )
        special_squares = []

        # Highlight last move positions
        last_move = self.board.last_move_positions()
        first = True
        for i, j in last_move:
            x = i * SQUARE_SIZE
            y = j * SQUARE_SIZE
            color = POSITION_PREV_COLOR if first else POSITION_CURR_COLOR
            square = pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE)
            special_squares.append((color, square))
            first = False

        # Highlight selected piece and possible moves/captures
        if selected_piece is not None:
            x = selected_piece.x * SQUARE_SIZE
            y = selected_piece.y * SQUARE_SIZE
            special_squares.append(
                (
                    SELECTED_PIECE_COLOR,
                    pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE),
                )
            )
            for move in moves:
                x = move[0] * SQUARE_SIZE
                y = move[1] * SQUARE_SIZE
                special_squares += colored_rectangle_border(
                    x,
                    y,
                    SQUARE_SIZE,
                    SQUARE_SIZE,
                    MOVE_COLOR,
                    HIGHLIGHTED_BORDER_THICKNESS,
                )
            for capture in captures:
                x = capture[0] * SQUARE_SIZE
                y = capture[1] * SQUARE_SIZE
                special_squares += colored_rectangle_border(
                    x,
                    y,
                    SQUARE_SIZE,
                    SQUARE_SIZE,
                    CAPTURE_COLOR,
                    HIGHLIGHTED_BORDER_THICKNESS,
                )

        # Highlight king in check
        king = None
        if self.board.check_white_king:
            king = self.board.white_king
        elif self.board.check_black_king:
            king = self.board.black_king

        if king is not None:
            square = pygame.Rect(
                king.x * SQUARE_SIZE,
                king.y * SQUARE_SIZE,
                SQUARE_SIZE,
                SQUARE_SIZE,
            )
            special_squares.append((CHECK_COLOR, square))

        for color, square in special_squares:
            pygame.draw.rect(result, color, square)

        return result
