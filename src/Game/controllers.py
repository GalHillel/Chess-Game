import os
import time
import pygame
from constants import *
from Game.board import Board
from UI.game_draw import GameDrawer
from UI.menu_draw import MenuDrawer
from UI.game_over_draw import GameoverDrawer
from Game.ai import AI


# Utility functions
def is_on_board(x, y):
    return 0 <= x < 8 and 0 <= y < 8


LEFT_CLICK = 1
RIGHT_CLICK = 3


# Game Class
class Game:
    def __init__(self, window, ai_level=AI_LEVEL):
        self.window = window
        self.board = Board()
        self.game_drawer = GameDrawer(self.board, self.window)
        self.selected = None
        self.selected_move_arr = None
        self.selected_capture_arr = None
        self.selected_piece_original_position = None
        self.dragged = None
        self.mouse_pos = None
        self.converted_pos = None
        self.not_gameover = True
        self.can_be_dropped = False
        self.move_sound = pygame.mixer.Sound(
            os.path.join(ASSETS_FOLDER, "sounds/Move.ogg")
        )
        self.capture_sound = pygame.mixer.Sound(
            os.path.join(ASSETS_FOLDER, "sounds/Capture.ogg")
        )

        self.clock = pygame.time.Clock()
        self.opponent = AI(self.board, ai_level)

    def start_multiplayer(self):
        pygame.event.clear()
        while self.not_gameover:
            self.redraw()

            self.clock.tick(FPS)
            self.__set_mouse_pos()

            self.__handle_events()

            self.__check_if_game_over()

    def start_against_ai(self):
        pygame.event.clear()
        while self.not_gameover:
            self.redraw()

            self.clock.tick(FPS)
            self.__set_mouse_pos()

            self.__automatic_move("b")
            self.__check_if_game_over()

            if self.not_gameover:
                self.__handle_events()
                self.__check_if_game_over()

    def __handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.not_gameover = False
                pygame.event.post(pygame.event.Event(pygame.QUIT))  # propagate event up
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == LEFT_CLICK:
                    self.__handle_lmb_pressed()
                elif event.button == RIGHT_CLICK:
                    self.__drop_piece()
            elif event.type == pygame.MOUSEBUTTONUP and event.button == LEFT_CLICK:
                self.__handle_lmb_up()
            elif event.type == pygame.KEYUP and event.key == pygame.K_ESCAPE:
                self.board.resign()
                self.not_gameover = False

    def redraw(self):
        self.game_drawer.draw(
            self.selected,
            self.selected_move_arr,
            self.selected_capture_arr,
            self.dragged,
            self.mouse_pos,
            self.board.piece_to_promote,
        )

    def __set_mouse_pos(self):
        self.mouse_pos = pygame.mouse.get_pos()
        self.converted_pos = [a // SQUARE_SIZE for a in self.mouse_pos]
        self.converted_pos = [int(a) for a in self.converted_pos]


    def __handle_lmb_pressed(self):
        # clicking during promotion
        if (
            self.board.piece_to_promote is not None
            and self.converted_pos[0] == self.board.piece_to_promote.x
        ):
            choice = self.converted_pos[1]
            if choice <= 3 and self.board.current_player == "w":
                self.board.promote_pawn(self.board.piece_to_promote, choice)
                self.redraw()
            elif choice > 3 and self.board.current_player == "b":
                self.board.promote_pawn(self.board.piece_to_promote, 7 - choice)
                self.redraw()
        else:
            if is_on_board(*self.converted_pos):
                piece = self.board.get_piece_at_position(self.converted_pos)
                if self.selected == piece:
                    self.dragged = piece
                else:
                    self.__select_piece(piece)

    def __handle_lmb_up(self):
        self.dragged = None  # Stop dragging the piece upon releasing mouse button
        if self.selected is not None:
            # Try to move selected piece to target location
            if self.selected_piece_original_position != self.converted_pos:
                if self.converted_pos in self.selected_capture_arr:
                    self.board.move(self.selected, self.converted_pos)
                    self.capture_sound.play()
                elif self.converted_pos in self.selected_move_arr:
                    self.board.move(self.selected, self.converted_pos)
                    self.move_sound.play()
                self.__drop_piece()  # drop after attempting move, regardless of outcome

            elif (
                self.can_be_dropped
            ):  # protects from dropping instantly after selecting
                self.__drop_piece()
            else:
                self.can_be_dropped = True

    def __select_piece(self, piece):
        if piece is not None and piece.color == self.board.current_player:
            self.selected = self.dragged = piece
            self.selected_move_arr, self.selected_capture_arr = (
                self.board.get_legal_moves(self.selected)
            )
            self.selected_piece_original_position = self.converted_pos
            self.can_be_dropped = False

    def __drop_piece(self):
        self.selected = None
        self.dragged = None
        self.selected_move_arr = None
        self.selected_capture_arr = None
        self.piece_original_position = None

    def __automatic_move(self, player):
        if self.board.current_player == player:
            piece_, best_move = self.opponent.mini_max_first_move(0)

            if self.board.get_piece_at_position(best_move) is not None:
                self.capture_sound.play()
            else:
                self.move_sound.play()

            self.board.move(piece_, best_move)
            if self.board.piece_to_promote is not None:
                self.board.promote_pawn(self.board.piece_to_promote, 0)

    def __check_if_game_over(self):
        if self.board.winner is not None:
            self.not_gameover = False
            self.redraw()
            game_over = Gameover(self.window, self.board.winner)
            time.sleep(2)
            game_over.start()


# Game - Over Class
class Gameover:
    def __init__(self, window, winner):
        self.window = window
        self.winner = winner

        if winner == "b":
            self.gameover_drawer = GameoverDrawer(self.window, "Black won!")
        elif winner == "w":
            self.gameover_drawer = GameoverDrawer(self.window, "White won!")
        else:
            self.gameover_drawer = GameoverDrawer(self.window, "Draw!")

        self.running = True

        self.clock = pygame.time.Clock()

    def start(self):
        self.gameover_drawer.draw()
        pygame.event.clear()
        time.sleep(1)
        while self.running:
            self.gameover_drawer.draw()
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    pygame.event.post(
                        pygame.event.Event(pygame.QUIT)
                    )  # propagate event up
                elif event.type == pygame.MOUSEBUTTONUP and event.button == LEFT_CLICK:
                    self.running = False


# Menu Class
class Menu:
    def __init__(self, window):
        self.window = window
        self.menu_drawer = MenuDrawer(self.window)

        self.singleplayer_button = self.menu_drawer.play_with_ai_button
        self.multiplayer_button = self.menu_drawer.two_players_button
        self.quit_button = self.menu_drawer.quit_button

        self.running = True

        self.clock = pygame.time.Clock()

    def start(self):
        while self.running:
            self.menu_drawer.draw()

            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONUP and event.button == LEFT_CLICK:
                    self.__handle_lmb_up()

    def __handle_lmb_up(self):
        game = Game(self.window)
        mouse_pos = pygame.mouse.get_pos()
        if self.singleplayer_button.collidepoint(mouse_pos):
            game.start_against_ai()
        if self.multiplayer_button.collidepoint(mouse_pos):
            game.start_multiplayer()
        if self.quit_button.collidepoint(mouse_pos):
            self.running = False
