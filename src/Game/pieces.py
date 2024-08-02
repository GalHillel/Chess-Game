from Game.utils import is_on_board
import Game.position_points as pp
import UI.piece_sprites as ps


class Piece:
    def __init__(self, color, x, y):
        self.color = color
        self.x = x
        self.y = y
        self.symbol = None
        self.sprite = None
        self.last_move = None

    def get_position(self):
        return [self.x, self.y]

    def change_position(self, position):
        self.x = position[0]
        self.y = position[1]

    def generate_moves(self, board, offsets):
        move_arr = []
        capture_arr = []

        for i in offsets:
            temp_move_arr, temp_capture_arr = self.move_generator(i[0], i[1], board)
            move_arr = move_arr + temp_move_arr
            capture_arr = capture_arr + temp_capture_arr

        return move_arr, capture_arr

    def move_generator(self, change_x, change_y, board):
        move_arr = []
        capture_arr = []
        new_x = self.x + change_x
        new_y = self.y + change_y

        while is_on_board(new_x, new_y) and board.board_arr[new_x][new_y] is None:
            move_arr.append([new_x, new_y])
            new_x += change_x
            new_y += change_y
        if (
            is_on_board(new_x, new_y)
            and board.board_arr[new_x][new_y] is not None
            and board.board_arr[new_x][new_y].color != self.color
        ):
            capture_arr.append([new_x, new_y])

        return move_arr, capture_arr


class Pawn(Piece):
    def __init__(self, color, x, y):
        super().__init__(color, x, y)
        self.symbol = "p"
        self.sprite = ps.piece_sprites(self)
        self.points = 10 if self.color == "w" else -10
        self.position_points = pp.get_position_points(self)

    def get_possible_moves(self, board):
        if self.color == "w":
            position_change = -1
        else:
            position_change = 1

        move_arr = []
        capture_arr = []
        new_y = self.y + position_change

        # normal moves
        if is_on_board(self.x, new_y) and board.board_arr[self.x][new_y] is None:
            move_arr.append([self.x, new_y])
            if self.last_move is None:
                new_y = new_y + position_change
                if board.board_arr[self.x][new_y] is None:
                    move_arr.append([self.x, new_y])

        # captures
        new_y = self.y + position_change
        for i in (-1, 1):
            new_x = self.x + i
            if is_on_board(new_x, new_y) and board.board_arr[new_x][new_y] is not None:
                if board.board_arr[new_x][new_y].color != self.color:
                    capture_arr.append([new_x, new_y])

        en_passant_arr = self.en_passant(board, position_change)
        capture_arr += en_passant_arr
        return move_arr, capture_arr

    def en_passant(self, board, position_change):
        en_passant_arr = []
        for i in (-1, 1):
            if is_on_board(self.x + i, self.y):
                possible_target = board.board_arr[self.x + i][self.y]
                if (
                    type(possible_target) == Pawn
                    and self.color != possible_target.color
                ):
                    last_move = board.last_move()
                    if (
                        last_move is not None
                        and last_move[2] == self.symbol
                        and last_move[4][0] == self.x + i
                        and abs(last_move[4][1] - last_move[3][1]) == 2
                    ):
                        en_passant_arr.append([self.x + i, self.y + position_change])

        return en_passant_arr


class Knight(Piece):
    def __init__(self, color, x, y):
        super().__init__(color, x, y)
        self.symbol = "n"
        self.sprite = ps.piece_sprites(self)
        self.points = 30 if self.color == "w" else -30
        self.position_points = pp.get_position_points(self)

    def get_possible_moves(self, board):
        move_arr = []
        capture_arr = []

        for i in (-2, -1, 1, 2):
            for j in (-2, -1, 1, 2):
                new_x = self.x + i
                new_y = self.y + j
                if abs(i) != abs(j) and is_on_board(new_x, new_y):
                    if board.board_arr[new_x][new_y] is None:
                        move_arr.append([new_x, new_y])
                    else:
                        if board.board_arr[new_x][new_y].color != self.color:
                            capture_arr.append([new_x, new_y])

        return move_arr, capture_arr


def can_castle(rook):
    return (rook is not None) and (rook.last_move is None)


class King(Piece):
    def __init__(self, color, x, y):
        super().__init__(color, x, y)
        self.symbol = "k"
        self.sprite = ps.piece_sprites(self)
        self.points = 900 if self.color == "w" else -900
        self.position_points = pp.get_position_points(self)

    def get_possible_moves(self, board):
        move_arr = []
        capture_arr = []
        castle_move_array = self.castle(board.board_arr)

        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                new_x = self.x + i
                new_y = self.y + j
                if (i != 0 or j != 0) and is_on_board(new_x, new_y):
                    if board.board_arr[new_x][new_y] is None:
                        move_arr.append([new_x, new_y])
                    else:
                        if board.board_arr[new_x][new_y].color != self.color:
                            capture_arr.append([new_x, new_y])

        move_arr += castle_move_array
        return move_arr, capture_arr

    def castle(self, board_arr):
        castle_move_arr = []
        left_rook = board_arr[0][self.y]
        right_rook = board_arr[7][self.y]

        if self.last_move is None:
            if can_castle(left_rook) and (
                board_arr[1][self.y] is None
                and board_arr[2][self.y] is None
                and board_arr[3][self.y] is None
            ):
                castle_move_arr.append([2, self.y])
            if can_castle(right_rook) and (
                board_arr[5][self.y] is None and board_arr[6][self.y] is None
            ):
                castle_move_arr.append([6, self.y])

        return castle_move_arr


class Bishop(Piece):
    def __init__(self, color, x, y):
        super().__init__(color, x, y)
        self.symbol = "b"
        self.sprite = ps.piece_sprites(self)
        self.points = 30 if self.color == "w" else -30
        self.position_points = pp.get_position_points(self)

    def get_possible_moves(self, board):
        move_arr, capture_arr = self.bishop_move(board)
        return move_arr, capture_arr

    def bishop_move(self, board):
        offsets = ((-1, -1), (1, 1), (1, -1), (-1, 1))
        move_arr, capture_arr = self.generate_moves(board, offsets)
        return move_arr, capture_arr


class Rook(Piece):
    def __init__(self, color, x, y):
        super().__init__(color, x, y)
        self.symbol = "r"
        self.sprite = ps.piece_sprites(self)
        self.points = 50 if self.color == "w" else -50
        self.position_points = pp.get_position_points(self)

    def get_possible_moves(self, board):
        move_arr, capture_arr = self.rook_move(board)
        return move_arr, capture_arr

    def rook_move(self, board):
        offsets = ((-1, 0), (1, 0), (0, -1), (0, 1))
        move_arr, capture_arr = self.generate_moves(board, offsets)
        return move_arr, capture_arr


class Queen(Rook, Bishop, Piece):
    def __init__(self, color, x, y):
        super().__init__(color, x, y)
        self.symbol = "q"
        self.sprite = ps.piece_sprites(self)
        self.points = 90 if self.color == "w" else -90
        self.position_points = pp.get_position_points(self)

    def get_possible_moves(self, board):
        move_arr_rook, capture_arr_rook = self.rook_move(board)
        move_arr_bishop, capture_arr_bishop = self.bishop_move(board)
        move_arr = move_arr_bishop + move_arr_rook
        capture_arr = capture_arr_bishop + capture_arr_rook
        return move_arr, capture_arr
