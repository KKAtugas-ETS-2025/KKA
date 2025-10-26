# File: alpha_beta_v2.py
import typing
from typing import Tuple, List, Optional
from math import inf
from random import choice
from copy import deepcopy
from boardlogics import TicTacToeBoard, LocalBoard, GlobalBoard

# Search depth setting
MAX_DEPTH = 3 

def get_all_possible_moves(global_board: GlobalBoard) -> List[Tuple[LocalBoard, int, int]]:
    """Get all legal moves"""
    moves = []
    for lb in global_board.local_board_list:
        if lb.focus and lb.playable:
            for r in range(3):
                for c in range(3):
                    if lb.board[r][c] == 0:
                        moves.append((lb, r, c))
    return moves

def evaluate_window(window: List[int], player: int) -> int:
    """Evaluate 3-cell window"""
    score = 0
    opponent = (player % 2) + 1
    p_count = window.count(player)
    o_count = window.count(opponent)
    e_count = window.count(0)

    if p_count == 3: score += 100
    elif p_count == 2 and e_count == 1: score += 10
    elif p_count == 1 and e_count == 2: score += 1
        
    if o_count == 3: score -= 100
    elif o_count == 2 and e_count == 1: score -= 10
    elif o_count == 1 and e_count == 2: score -= 1
    return score

def heuristic_evaluation(global_board: GlobalBoard, player: int) -> int:
    """Strategic heuristic evaluation"""
    total_score = 0
    
    # Global board evaluation
    for r in range(3):
        window = [global_board.board[r][c] for c in range(3)]
        total_score += evaluate_window(window, player) * 500
    for c in range(3):
        window = [global_board.board[r][c] for r in range(3)]
        total_score += evaluate_window(window, player) * 500
    diag1 = [global_board.board[i][i] for i in range(3)]
    diag2 = [global_board.board[i][2-i] for i in range(3)]
    total_score += evaluate_window(diag1, player) * 500
    total_score += evaluate_window(diag2, player) * 500

    # Local boards evaluation
    for lb in global_board.local_board_list:
        if lb.playable:
            for r in range(3):
                window = [lb.board[r][c] for c in range(3)]
                total_score += evaluate_window(window, player)
            for c in range(3):
                window = [lb.board[r][c] for r in range(3)]
                total_score += evaluate_window(window, player)
            diag1 = [lb.board[i][i] for i in range(3)]
            diag2 = [lb.board[i][2-i] for i in range(3)]
            total_score += evaluate_window(diag1, player)
            total_score += evaluate_window(diag2, player)
            
    if global_board.local_board_list[4].board[1][1] == player:
        total_score += 5
    return total_score

def minimax(current_board: GlobalBoard, depth: int, alpha: float, beta: float, is_maximizing_player: bool, bot_player: int) -> Tuple[int, Optional[Tuple[LocalBoard, int, int]]]:
    """Strategic alpha-beta algorithm"""
    opponent_player = (bot_player % 2) + 1

    # Terminal conditions
    if current_board.has_tic_tac_toe(bot_player):
        return inf, None
    if current_board.has_tic_tac_toe(opponent_player):
        return -inf, None
    if current_board.is_full():
        return 0, None
    if depth == 0:
        score = heuristic_evaluation(current_board, bot_player)
        return score, None

    # Recursive evaluation
    possible_moves = get_all_possible_moves(current_board)
    if not possible_moves:
        return 0, None
    
    # Maximizing player (AI)
    if is_maximizing_player:
        best_score = -inf
        best_move: Optional[Tuple[LocalBoard, int, int]] = choice(possible_moves)
        
        for (lb, r, c) in possible_moves:
            board_copy = deepcopy(current_board)
            move_lb = board_copy.local_board_list[lb.index]
            
            move_lb.board[r][c] = bot_player
            if move_lb.has_tic_tac_toe(bot_player):
                move_lb.playable = False
                board_copy.mark_global_board(move_lb, bot_player)
            elif move_lb.is_full():
                move_lb.playable = False
                board_copy.mark_global_board(move_lb, -1)
            board_copy.update_focus(r, c)
            
            score, _ = minimax(board_copy, depth - 1, alpha, beta, False, bot_player)
            
            if score > best_score:
                best_score = score
                best_move = (lb, r, c)
            elif score == best_score:
                if choice([True, False]):
                    best_move = (lb, r, c)
            
            # Alpha pruning
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
                
        return best_score, best_move
    
    # Minimizing player (opponent)
    else:
        best_score = +inf
        best_move: Optional[Tuple[LocalBoard, int, int]] = choice(possible_moves)
        
        for (lb, r, c) in possible_moves:
            board_copy = deepcopy(current_board)
            move_lb = board_copy.local_board_list[lb.index]
            
            move_lb.board[r][c] = opponent_player
            if move_lb.has_tic_tac_toe(opponent_player):
                move_lb.playable = False
                board_copy.mark_global_board(move_lb, opponent_player)
            elif move_lb.is_full():
                move_lb.playable = False
                board_copy.mark_global_board(move_lb, -1)
            board_copy.update_focus(r, c)
            
            score, _ = minimax(board_copy, depth - 1, alpha, beta, True, bot_player)

            if score < best_score:
                best_score = score
                best_move = (lb, r, c)
            elif score == best_score:
                if choice([True, False]):
                    best_move = (lb, r, c)
            
            # Beta pruning
            beta = min(beta, best_score)
            if beta <= alpha:
                break
                
        return best_score, best_move

def bot_turn(global_board: GlobalBoard, bot_player: int) -> Tuple[LocalBoard, int, int]:
    """AI decision maker"""
    
    score, best_move = minimax(global_board, MAX_DEPTH, -inf, +inf, True, bot_player)
    
    if best_move:
        lb, r, c = best_move
        original_lb = global_board.local_board_list[lb.index]
        return original_lb, r, c
    else:
        # Fallback random move
        possible_moves = get_all_possible_moves(global_board)
        if not possible_moves:
            return global_board.local_board_list[0], 0, 0
        
        final_move = choice(possible_moves)
        return final_move[0], final_move[1], final_move[2]