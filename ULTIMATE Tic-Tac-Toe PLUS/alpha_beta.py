import typing
from typing import Tuple, List, Optional
from math import inf
from random import choice
from copy import deepcopy
from boardlogics import TicTacToeBoard, LocalBoard, GlobalBoard

# Helper functions
def get_empty_cells(board: TicTacToeBoard) -> List[Tuple[int, int]]:
    """Get all empty cells"""
    cells = []
    for r in range(3):
        for c in range(3):
            if board.board[r][c] == 0:
                cells.append((r, c))
    return cells

# Alpha-Beta algorithm
def minimax(board: TicTacToeBoard, depth: int, alpha: float, beta: float, is_maximizing_player: bool, bot_player: int) -> Tuple[int, Optional[Tuple[int, int]]]:
    """Alpha-Beta pruning algorithm"""
    
    opponent_player = (bot_player % 2) + 1
    
    # Terminal conditions
    if board.has_tic_tac_toe(opponent_player):
        return -10 * (depth + 1), None
        
    if board.has_tic_tac_toe(bot_player):
        return 10 * (depth + 1), None
        
    if depth == 0 or board.is_full():
        return 0, None

    # Recursive evaluation
    possible_moves = get_empty_cells(board)
    
    # Maximizing player (AI)
    if is_maximizing_player:
        best_score = -inf
        best_move: Optional[Tuple[int, int]] = None
        
        for (r, c) in possible_moves:
            board.board[r][c] = bot_player
            
            # Recursive call
            score, _ = minimax(board, depth - 1, alpha, beta, False, bot_player)
            
            board.board[r][c] = 0
            
            # Update best score
            if score > best_score:
                best_score = score
                best_move = (r, c)
                
            elif score == best_score:
                if choice([True, False]):
                    best_move = (r, c)
            
            # Alpha pruning
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
                
        return best_score, best_move
    
    # Minimizing player (opponent)
    else:
        best_score = +inf
        best_move: Optional[Tuple[int, int]] = None
        
        for (r, c) in possible_moves:
            board.board[r][c] = opponent_player
            
            # Recursive call
            score, _ = minimax(board, depth - 1, alpha, beta, True, bot_player)
            
            board.board[r][c] = 0
            
            # Update best score
            if score < best_score:
                best_score = score
                best_move = (r, c)
                
            elif score == best_score:
                if choice([True, False]):
                    best_move = (r, c)
            
            # Beta pruning
            beta = min(beta, best_score)
            if beta <= alpha:
                break
                
        return best_score, best_move

# Main bot function
def bot_turn(global_board: GlobalBoard, bot_player: int) -> Tuple[LocalBoard, int, int]:
    """AI decision maker"""
    
    # Get active boards
    active_boards: List[LocalBoard] = []
    for lb in global_board.local_board_list:
        if lb.focus:
            active_boards.append(lb)

    local_board_to_play: LocalBoard
    
    # Multiple active boards
    if len(active_boards) > 1:
        # Global board evaluation
        global_board_copy = TicTacToeBoard()
        global_board_copy.board = deepcopy(global_board.board)
        depth = len(get_empty_cells(global_board_copy))
        
        # Find best local board
        score, best_board_move = minimax(global_board_copy, depth, -inf, +inf, True, bot_player)
        
        if best_board_move:
            board_r, board_c = best_board_move
            local_board_to_play = global_board.local_board_list[board_r * 3 + board_c]
            # Validate board choice
            if not local_board_to_play.playable or not local_board_to_play.focus:
                 local_board_to_play = choice(active_boards)
        else:
            local_board_to_play = choice(active_boards)

    # Single active board
    else:
        local_board_to_play = active_boards[0]

    # Evaluate chosen local board
    local_board_copy = TicTacToeBoard()
    local_board_copy.board = deepcopy(local_board_to_play.board)
    depth = len(get_empty_cells(local_board_copy))
    
    # Find best move
    score, best_move = minimax(local_board_copy, depth, -inf, +inf, True, bot_player)
    
    if best_move:
        move_r, move_c = best_move
        return local_board_to_play, move_r, move_c
    else:
        # Fallback random move
        empty_cells = get_empty_cells(local_board_to_play)
        if not empty_cells:
            # Emergency: find any playable board
            for lb in active_boards:
                empty_cells = get_empty_cells(lb)
                if empty_cells:
                    return lb, empty_cells[0][0], empty_cells[0][1]
        
        if not empty_cells:
            return global_board.local_board_list[0], 0, 0 

        final_move = choice(empty_cells)
        return local_board_to_play, final_move[0], final_move[1]