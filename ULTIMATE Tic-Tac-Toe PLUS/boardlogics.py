from typing import List


class TicTacToeBoard:
    """Base board class"""

    def __init__(self) -> None:
        self.board: List[List[int]] = [[0, 0, 0] for _ in range(3)]

    def has_tic_tac_toe(self, player: int) -> bool:
        """Check win condition"""
        # Check rows and columns
        for x in range(3):
            # Horizontal
            if self.board[x][0] == player and \
                    self.board[x][0] == self.board[x][1] and self.board[x][0] == self.board[x][2]:
                return True
            # Vertical
            if self.board[0][x] == player and \
                    self.board[0][x] == self.board[1][x] and self.board[0][x] == self.board[2][x]:
                return True

        # Check diagonals
        if self.board[0][0] == player and self.board[0][0] == self.board[1][1] and self.board[0][0] == self.board[2][2]:
            return True

        if self.board[2][0] == player and self.board[2][0] == self.board[1][1] and self.board[2][0] == self.board[0][2]:
            return True

        return False

    def is_full(self) -> bool:
        """Check if board full"""
        return not any(0 in self.board[row] for row in range(3))


class LocalBoard(TicTacToeBoard):
    """Individual 3x3 board"""
    def __init__(self, index: int) -> None:
        TicTacToeBoard.__init__(self)
        self.focus: bool = True
        self.playable: bool = True
        self.index: int = index


class GlobalBoard(TicTacToeBoard):
    """Main 3x3 board of local boards"""
    def __init__(self) -> None:
        TicTacToeBoard.__init__(self)
        self.local_board_list: List[LocalBoard] = [LocalBoard(i) for i in range(9)]

    def print_board(self) -> None:
        """Console display"""
        print()
        print('-' * 35)
        print()

        # Print local boards
        for x in range(3):
            print(self.local_board_list[0].board[x], '\t', self.local_board_list[1].board[x], '\t',
                  self.local_board_list[2].board[x])
        print()
        for x in range(3):
            print(self.local_board_list[3].board[x], '\t', self.local_board_list[4].board[x], '\t',
                  self.local_board_list[5].board[x])
        print()
        for x in range(3):
            print(self.local_board_list[6].board[x], '\t', self.local_board_list[7].board[x], '\t',
                  self.local_board_list[8].board[x])

    def mark_global_board(self, local_board: LocalBoard, player: int) -> None:
        """Record local board win"""
        row = local_board.index // 3
        col = local_board.index % 3
        self.board[row][col] = player

    def update_focus(self, old_row: int, old_col: int) -> None:
        """Update active boards"""
        next_lb = self.local_board_list[old_row * 3 + old_col]

        # Focus on next board if playable
        if next_lb.playable:
            for local_board in self.local_board_list:
                local_board.focus = False
            next_lb.focus = True
        # Otherwise focus all playable boards
        else:
            for local_board in self.local_board_list:
                local_board.focus = local_board.playable