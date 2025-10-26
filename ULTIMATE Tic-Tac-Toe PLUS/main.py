# File: main.py
import typing
from typing import Optional, Tuple
import random as rand
import sys
from boardlogics import GlobalBoard, LocalBoard
import minimax_v1
import alpha_beta_v1
import minimax_v2
import alpha_beta_v2
from gui.pyg_init import *
from gui import pyg_util

pygame.init()

screen: pygame.display = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
pygame.display.set_caption("Ultimate Tic Tac Toe - ETS KKA (vFinal)")

rules = pyg_util.RulesScreen()
textarea = pyg_util.TextArea()

rulesbutton = pyg_util.Button(
    (GLOBALBOARDSIZE + BOARDERSIZE, BOARDERSIZE + int(1.75 * SQUARESIZE)),
    'Show Rules', colorfamily=BLUE_FAMILY, textcolor=LIGHT_GRAY
)

newgamebutton = pyg_util.Button(
    (GLOBALBOARDSIZE + BOARDERSIZE, SCREENHEIGHT - BOARDERSIZE - int(2.75 * SQUARESIZE)),
    'New Game', colorfamily=GREEN_FAMILY
)

quitbutton = pyg_util.Button(
    (GLOBALBOARDSIZE + BOARDERSIZE, SCREENHEIGHT - BOARDERSIZE - int(1.25 * SQUARESIZE)),
    'Quit Game', colorfamily=RED_FAMILY
)

class GlobalVariables:
    def __init__(self, p1_type: str, p2_type: str, p1_diff: str, p2_diff: str) -> None:
        self.global_board: GlobalBoard = GlobalBoard()
        self.player: int = 1
        
        self.player1_type: str = p1_type
        self.player2_type: str = p2_type
        
        self.player1_difficulty: str = p1_diff
        self.player2_difficulty: str = p2_diff

        self.game_over: bool = False
        self.reset: bool = False

GLOBALS: GlobalVariables

def draw_menu() -> None:
    pygame.draw.rect(screen, DARK_GRAY, MENUAREA)
    update_text()
    rulesbutton.draw(screen, False)
    newgamebutton.draw(screen, False)
    quitbutton.draw(screen, False)

def update_text() -> None:
    if not GLOBALS.game_over:
        current_player_type = GLOBALS.player1_type if GLOBALS.player == 1 else GLOBALS.player2_type
        current_player_diff = GLOBALS.player1_difficulty if GLOBALS.player == 1 else GLOBALS.player2_difficulty
        
        if current_player_type == "human":
            player_char = "X" if GLOBALS.player == 1 else "O"
            textarea.set_text(f"Player {player_char} (You):", "Your turn", screen, color=BLUE if GLOBALS.player == 1 else RED)
        else:
            ai_name = "Minimax" if current_player_type == "minimax" else "Alpha-Beta"
            player_char = "X" if GLOBALS.player == 1 else "O"
            diff_text = f"({current_player_diff.title()})"
            textarea.set_text(f"Player {player_char} ({ai_name})", f"{diff_text} is thinking...", screen, color=ORANGE)
            
    else:
        if GLOBALS.player == 0:
            textarea.set_text("The game is", "a draw.", screen)
        elif GLOBALS.player == 1:
            winner_type = GLOBALS.player1_type
            winner_diff = GLOBALS.player1_difficulty
            if winner_type == "human":
                textarea.set_text("Congratulations!", "You won!", screen, color=BLUE)
            else:
                ai_name = "Minimax" if winner_type == "minimax" else "Alpha-Beta"
                diff_text = f"({winner_diff.title()})"
                textarea.set_text(f"{ai_name} {diff_text}", "has won!", screen, color=BLUE)
        else:
            winner_type = GLOBALS.player2_type
            winner_diff = GLOBALS.player2_difficulty
            if winner_type == "human":
                textarea.set_text("Congratulations!", "You won!", screen, color=RED)
            else:
                ai_name = "Minimax" if winner_type == "minimax" else "Alpha-Beta"
                diff_text = f"({winner_diff.title()})"
                textarea.set_text(f"{ai_name} {diff_text}", "has won!", screen, color=RED)

def draw_board(update: bool = True) -> None:
    pygame.draw.rect(screen, LIGHT_GRAY, GLOBALBOARDAREA)
    for outer_x in range(3):
        for outer_y in range(3):
            local_board = GLOBALS.global_board.local_board_list[outer_y * 3 + outer_x]
            board_origin_x = BOARDERSIZE + ((LOCALBOARDSIZE + WHITESPACE) * outer_x)
            board_origin_y = BOARDERSIZE + ((LOCALBOARDSIZE + WHITESPACE) * outer_y)
            if local_board.focus and not GLOBALS.game_over:
                pygame.draw.rect(screen, WHITE, (board_origin_x, board_origin_y, LOCALBOARDSIZE, LOCALBOARDSIZE))
            elif GLOBALS.global_board.board[outer_y][outer_x] == 1:
                pygame.draw.rect(screen, LIGHT_BLUE, (board_origin_x, board_origin_y, LOCALBOARDSIZE, LOCALBOARDSIZE))
            elif GLOBALS.global_board.board[outer_y][outer_x] == 2:
                pygame.draw.rect(screen, LIGHT_RED, (board_origin_x, board_origin_y, LOCALBOARDSIZE, LOCALBOARDSIZE))
            for i in range(4):
                start_x_v = board_origin_x + (SQUARESIZE * i); start_y_v = board_origin_y
                pygame.draw.line(screen, BLACK, (start_x_v, start_y_v), (start_x_v, start_y_v + LOCALBOARDSIZE))
                start_x_h = board_origin_x; start_y_h = board_origin_y + (SQUARESIZE * i)
                pygame.draw.line(screen, BLACK, (start_x_h, start_y_h), (start_x_h + LOCALBOARDSIZE, start_y_h))
            for inner_x in range(3):
                for inner_y in range(3):
                    center_x = board_origin_x + (SQUARESIZE * inner_x) + SQUARESIZE // 2
                    center_y = board_origin_y + (SQUARESIZE * inner_y) + SQUARESIZE // 2
                    center = (center_x, center_y)
                    if local_board.board[inner_y][inner_x] == 1:
                        draw_x(center, screen)
                    elif local_board.board[inner_y][inner_x] == 2:
                        pygame.draw.circle(screen, RED, center, DIFF, 4)
    if update:
        pygame.display.update(GLOBALBOARDAREA)

def get_inputs(mouse: Tuple[int, int]) -> Optional[Tuple[LocalBoard, int, int]]:
    x_pos, y_pos = mouse
    for x in range(3):
        for y in range(3):
            board_origin_x = BOARDERSIZE + ((LOCALBOARDSIZE + WHITESPACE) * x)
            board_origin_y = BOARDERSIZE + ((LOCALBOARDSIZE + WHITESPACE) * y)
            if 0 < x_pos - board_origin_x < LOCALBOARDSIZE and 0 < y_pos - board_origin_y < LOCALBOARDSIZE:
                local_board = GLOBALS.global_board.local_board_list[y * 3 + x]
                row = (y_pos - board_origin_y) // SQUARESIZE
                col = (x_pos - board_origin_x) // SQUARESIZE
                return local_board, row, col
    return None

def make_move(local_board: LocalBoard, row: int, col: int) -> None:
    local_board.board[row][col] = GLOBALS.player
    if local_board.has_tic_tac_toe(GLOBALS.player):
        local_board.playable = False
        GLOBALS.global_board.mark_global_board(local_board, GLOBALS.player)
        if GLOBALS.global_board.has_tic_tac_toe(GLOBALS.player):
            GLOBALS.game_over = True
        elif GLOBALS.global_board.is_full():
            GLOBALS.game_over = True
            GLOBALS.player = 0
    elif local_board.is_full():
        local_board.playable = False
        GLOBALS.global_board.mark_global_board(local_board, -1)
        if GLOBALS.global_board.is_full():
            GLOBALS.game_over = True
    GLOBALS.global_board.update_focus(row, col)
    if not GLOBALS.game_over:
        GLOBALS.player = (GLOBALS.player % 2) + 1
    draw_board()
    update_text()

def main() -> None:
    while not GLOBALS.game_over:
        current_player_type = GLOBALS.player1_type if GLOBALS.player == 1 else GLOBALS.player2_type

        if current_player_type == "human":
            for event in pygame.event.get():
                mouse = pygame.mouse.get_pos()
                if newgamebutton.is_button_event(event, mouse):
                    newgamebutton.draw(screen)
                    if event.type == pygame.MOUSEBUTTONUP:
                        GLOBALS.reset = True; return
                elif rulesbutton.is_button_event(event, mouse):
                    rulesbutton.draw(screen)
                    if event.type == pygame.MOUSEBUTTONUP:
                        rules.show_rules(screen); draw_board(); rulesbutton.mode = 'normal'; draw_menu(); pygame.display.flip()
                elif quitbutton.is_button_event(event, mouse):
                    quitbutton.draw(screen)
                    if event.type == pygame.MOUSEBUTTONUP:
                        pygame.quit(); sys.exit()
                elif event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                elif event.type == pygame.MOUSEBUTTONUP:
                    params = get_inputs(mouse)
                    if params is not None:
                        lb, row, col = params
                        if lb.focus and lb.board[row][col] == 0:
                            make_move(lb, row, col)
                elif event.type == pygame.MOUSEMOTION and mouse[0] < GLOBALBOARDSIZE:
                    draw_board(False);
                    if GLOBALS.player == 1: draw_x(mouse, screen)
                    else: pygame.draw.circle(screen, RED, mouse, DIFF, 4)
                    pygame.display.update(GLOBALBOARDAREA)
        else:
            for event in pygame.event.get():
                mouse = pygame.mouse.get_pos()
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                elif newgamebutton.is_button_event(event, mouse):
                    if event.type == pygame.MOUSEBUTTONUP: GLOBALS.reset = True; return
                elif quitbutton.is_button_event(event, mouse):
                    if event.type == pygame.MOUSEBUTTONUP: pygame.quit(); sys.exit()

            current_player_diff = GLOBALS.player1_difficulty if GLOBALS.player == 1 else GLOBALS.player2_difficulty
            
            ai_module = None
            if current_player_type == "minimax":
                if current_player_diff == "easy":
                    ai_module = minimax_v1
                else:
                    ai_module = minimax_v2
            elif current_player_type == "alpha":
                if current_player_diff == "easy":
                    ai_module = alpha_beta_v1
                else:
                    ai_module = alpha_beta_v2
            
            lb, row, col = ai_module.bot_turn(GLOBALS.global_board, GLOBALS.player)
            
            make_move(lb, row, col)

            if GLOBALS.player1_type != "human" and GLOBALS.player2_type != "human":
                pygame.time.wait(500)

def keep_alive() -> None:
    while not GLOBALS.reset:
        for event in pygame.event.get():
            mouse = pygame.mouse.get_pos()
            if newgamebutton.is_button_event(event, mouse):
                newgamebutton.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    GLOBALS.reset = True; return
            elif rulesbutton.is_button_event(event, mouse):
                rulesbutton.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    rules.show_rules(screen); draw_board(); rulesbutton.mode = 'normal'; draw_menu(); pygame.display.flip()
            elif quitbutton.is_button_event(event, mouse):
                quitbutton.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    pygame.quit(); sys.exit()
            elif event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

def show_difficulty_menu(mode_text: str) -> str:
    easy_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 - SQUARESIZE * 1.5)),
        'Easy (v1.0)', colorfamily=GREEN_FAMILY
    )
    hard_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2)),
        'Hard (v2.0)', colorfamily=RED_FAMILY
    )
    
    title_font = pygame.font.Font('freesansbold.ttf', 32)
    title_surf = title_font.render(f"Pilih Kesulitan untuk {mode_text}", True, WHITE)
    title_rect = title_surf.get_rect(center=(SCREENWIDTH // 2, int(SCREENHEIGHT * 0.25)))
    
    while True:
        screen.fill(DARK_GRAY)
        screen.blit(title_surf, title_rect)
        
        easy_button.draw(screen, False)
        hard_button.draw(screen, False)

        for event in pygame.event.get():
            mouse = pygame.mouse.get_pos()
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if easy_button.is_button_event(event, mouse):
                easy_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    return "easy"
            elif hard_button.is_button_event(event, mouse):
                hard_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    return "hard"
        pygame.display.flip()

def show_spectator_options(difficulty: str) -> Tuple[str, str]:
    p1_options = pyg_util.GameOptions(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE * 0.7), int(SCREENHEIGHT / 2 - SQUARESIZE * 2)),
        "Minimax", "Minimax", "Alpha-Beta"
    )
    p2_options = pyg_util.GameOptions(
        (int(SCREENWIDTH / 2 + LOCALBOARDSIZE * 0.2), int(SCREENHEIGHT / 2 - SQUARESIZE * 2)),
        "Alpha-Beta", "Minimax", "Alpha-Beta"
    )
    start_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 + SQUARESIZE)),
        'Start Spectate', colorfamily=GREEN_FAMILY
    )
    
    title_font = pygame.font.Font('freesansbold.ttf', 32)
    title_surf = title_font.render(f"Spectator Mode ({difficulty.title()})", True, WHITE)
    title_rect = title_surf.get_rect(center=(SCREENWIDTH // 2, int(SCREENHEIGHT * 0.25)))
    
    p1_surf = FONT.render("Player 1 (X)", True, WHITE)
    p1_rect = p1_surf.get_rect(center=p1_options.rect.center); p1_rect.y -= SQUARESIZE
    p2_surf = FONT.render("Player 2 (O)", True, WHITE)
    p2_rect = p2_surf.get_rect(center=p2_options.rect.center); p2_rect.y -= SQUARESIZE
    vs_surf = FONT.render("VS", True, WHITE)
    vs_rect = vs_surf.get_rect(center=(SCREENWIDTH // 2, p1_options.rect.centery))

    while True:
        screen.fill(DARK_GRAY)
        screen.blit(title_surf, title_rect); screen.blit(p1_surf, p1_rect); screen.blit(p2_surf, p2_rect); screen.blit(vs_surf, vs_rect)
        p1_options.draw(screen); p2_options.draw(screen); start_button.draw(screen, False)

        for event in pygame.event.get():
            mouse = pygame.mouse.get_pos()
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()

            p1_options.is_event(event, mouse, screen)
            p2_options.is_event(event, mouse, screen)
            
            if start_button.is_button_event(event, mouse):
                start_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    p1_choice = "minimax" if p1_options.get_option() == "Minimax" else "alpha"
                    p2_choice = "minimax" if p2_options.get_option() == "Minimax" else "alpha"
                    return p1_choice, p2_choice
        pygame.display.flip()

def show_main_menu() -> Tuple[str, str, str, str]:
    MENU_BUTTON_WIDTH = 240
    vs_minimax_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 - SQUARESIZE * 2.5)),
        'Human (X) vs Minimax (O)', width=MENU_BUTTON_WIDTH, colorfamily=BLUE_FAMILY
    )
    vs_alpha_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 - SQUARESIZE * 1.0)),
        'Human (X) vs Alpha-Beta (O)', width=MENU_BUTTON_WIDTH, colorfamily=GREEN_FAMILY
    )
    spectator_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 + SQUARESIZE * 0.5)),
        'Spectator Mode (AI vs AI)', width=MENU_BUTTON_WIDTH, colorfamily=RED_FAMILY
    )
    title_font = pygame.font.Font('freesansbold.ttf', 48)
    title_surf = title_font.render("Ultimate Tic-Tac-Toe", True, WHITE)
    title_rect = title_surf.get_rect(center=(SCREENWIDTH // 2, int(SCREENHEIGHT * 0.25)))

    while True:
        screen.fill(DARK_GRAY)
        screen.blit(title_surf, title_rect)
        vs_minimax_button.draw(screen, False); vs_alpha_button.draw(screen, False); spectator_button.draw(screen, False)

        for event in pygame.event.get():
            mouse = pygame.mouse.get_pos()
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()

            if vs_minimax_button.is_button_event(event, mouse):
                vs_minimax_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    diff = show_difficulty_menu("vs Minimax")
                    return "human", "minimax", "n/a", diff
            elif vs_alpha_button.is_button_event(event, mouse):
                vs_alpha_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    diff = show_difficulty_menu("vs Alpha-Beta")
                    return "human", "alpha", "n/a", diff
            elif spectator_button.is_button_event(event, mouse):
                spectator_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    diff = show_difficulty_menu("Spectator")
                    p1_ai, p2_ai = show_spectator_options(diff)
                    return p1_ai, p2_ai, diff, diff
        pygame.display.flip()

if __name__ == '__main__':
    while True:
        p1_type, p2_type, p1_diff, p2_diff = show_main_menu()
        GLOBALS = GlobalVariables(p1_type=p1_type, p2_type=p2_type, p1_diff=p1_diff, p2_diff=p2_diff)
        draw_board(update=False)
        draw_menu()
        pygame.display.flip()
        main()
        keep_alive()