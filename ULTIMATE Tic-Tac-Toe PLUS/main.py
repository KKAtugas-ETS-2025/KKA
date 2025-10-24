import typing
from typing import Optional, Tuple
import random as rand
import sys
from boardlogics import GlobalBoard, LocalBoard
import minimax
import alpha_beta  # AI algorithms
from gui.pyg_init import * # pygame setup
from gui import pyg_util

# PyGame Setup
pygame.init()

# Main window
screen: pygame.display = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
pygame.display.set_caption("Ultimate Tic Tac Toe - ETS KKA")

# UI components
rules = pyg_util.RulesScreen()
textarea = pyg_util.TextArea()  # Turn display

rulesbutton = pyg_util.Button(  # Rules button
    (GLOBALBOARDSIZE + BOARDERSIZE, BOARDERSIZE + int(1.75 * SQUARESIZE)),
    'Show Rules',
    colorfamily=BLUE_FAMILY,
    textcolor=LIGHT_GRAY
)

newgamebutton = pyg_util.Button(  # Restart button
    (GLOBALBOARDSIZE + BOARDERSIZE, SCREENHEIGHT - BOARDERSIZE - int(2.75 * SQUARESIZE)),
    'New Game',
    colorfamily=GREEN_FAMILY
)

quitbutton = pyg_util.Button(  # Exit button
    (GLOBALBOARDSIZE + BOARDERSIZE, SCREENHEIGHT - BOARDERSIZE - int(1.25 * SQUARESIZE)),
    'Quit Game',
    colorfamily=RED_FAMILY
)
"""End PyGame Setup"""


class GlobalVariables:
    def __init__(self, p1_type: str, p2_type: str) -> None:
        self.global_board: GlobalBoard = GlobalBoard()
        self.player: int = 1  # Current player
        
        # Player types
        self.player1_type: str = p1_type  # "human", "minimax", "alpha"
        self.player2_type: str = p2_type

        self.game_over: bool = False
        self.reset: bool = False  # Return to menu


GLOBALS: GlobalVariables


def draw_menu() -> None:
    """Draw side menu"""
    pygame.draw.rect(screen, DARK_GRAY, MENUAREA)
    update_text()
    rulesbutton.draw(screen, False)
    newgamebutton.draw(screen, False)
    quitbutton.draw(screen, False)


def update_text() -> None:
    """Update turn display"""
    if not GLOBALS.game_over:
        current_player_type = GLOBALS.player1_type if GLOBALS.player == 1 else GLOBALS.player2_type
        
        if current_player_type == "human":
            if GLOBALS.player == 1:
                textarea.set_text("Player X:", "Make your move", screen, color=BLUE)
            else:
                textarea.set_text("Player O:", "Make your move", screen, color=RED)
        else:
            # AI turn
            player_name = "Player X (Minimax)" if GLOBALS.player == 1 and current_player_type == "minimax" else \
                          "Player X (Alpha-Beta)" if GLOBALS.player == 1 else \
                          "Player O (Minimax)" if GLOBALS.player == 2 and current_player_type == "minimax" else \
                          "Player O (Alpha-Beta)"
            textarea.set_text(player_name, "is thinking...", screen, color=ORANGE)
            
    else:
        # Game over text
        if GLOBALS.player == 0:
            textarea.set_text("The game is", "a draw.", screen)
        elif GLOBALS.player == 1:
            textarea.set_text("Player X", "has won!", screen, color=BLUE)
        else:
            textarea.set_text("Player O", "has won!", screen, color=RED)


def draw_board(update: bool = True) -> None:
    """Draw game board"""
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

            # Draw grid lines
            for i in range(4):
                start_x_v = board_origin_x + (SQUARESIZE * i)
                start_y_v = board_origin_y
                pygame.draw.line(screen, BLACK, (start_x_v, start_y_v), (start_x_v, start_y_v + LOCALBOARDSIZE))
                start_x_h = board_origin_x
                start_y_h = board_origin_y + (SQUARESIZE * i)
                pygame.draw.line(screen, BLACK, (start_x_h, start_y_h), (start_x_h + LOCALBOARDSIZE, start_y_h))

            # Draw X's and O's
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
    """Get board position from mouse click"""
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
    """Execute move and update game state"""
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
    """Main game loop"""
    while not GLOBALS.game_over:
        current_player_type = GLOBALS.player1_type if GLOBALS.player == 1 else GLOBALS.player2_type

        # Human player turn
        if current_player_type == "human":
            for event in pygame.event.get():
                mouse = pygame.mouse.get_pos()

                if newgamebutton.is_button_event(event, mouse):
                    newgamebutton.draw(screen)
                    if event.type == pygame.MOUSEBUTTONUP:
                        GLOBALS.reset = True
                        return

                elif rulesbutton.is_button_event(event, mouse):
                    rulesbutton.draw(screen)
                    if event.type == pygame.MOUSEBUTTONUP:
                        rules.show_rules(screen)
                        draw_board()
                        rulesbutton.mode = 'normal'
                        draw_menu()
                        pygame.display.flip()

                elif quitbutton.is_button_event(event, mouse):
                    quitbutton.draw(screen)
                    if event.type == pygame.MOUSEBUTTONUP:
                        pygame.quit()
                        sys.exit()
                elif event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                # Human move input
                elif event.type == pygame.MOUSEBUTTONUP:
                    params = get_inputs(mouse)
                    if params is not None:
                        lb, row, col = params
                        if lb.focus and lb.board[row][col] == 0:
                            make_move(lb, row, col)

                # Mouse hover effect
                elif event.type == pygame.MOUSEMOTION and mouse[0] < GLOBALBOARDSIZE:
                    draw_board(False)
                    if GLOBALS.player == 1:
                        draw_x(mouse, screen)
                    else:
                        pygame.draw.circle(screen, RED, mouse, DIFF, 4)
                    pygame.display.update(GLOBALBOARDAREA)
        
        # AI player turn
        else:
            # Handle quit events
            for event in pygame.event.get():
                mouse = pygame.mouse.get_pos()
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif newgamebutton.is_button_event(event, mouse):
                    if event.type == pygame.MOUSEBUTTONUP:
                        GLOBALS.reset = True
                        return
                elif quitbutton.is_button_event(event, mouse):
                    if event.type == pygame.MOUSEBUTTONUP:
                        pygame.quit()
                        sys.exit()

            # AI move selection
            if current_player_type == "minimax":
                lb, row, col = minimax.bot_turn(GLOBALS.global_board, GLOBALS.player)
            elif current_player_type == "alpha":
                lb, row, col = alpha_beta.bot_turn(GLOBALS.global_board, GLOBALS.player)
            
            make_move(lb, row, col)

            # Spectator mode delay
            if GLOBALS.player1_type != "human" and GLOBALS.player2_type != "human":
                pygame.time.wait(500)


def keep_alive() -> None:
    """Post-game waiting loop"""
    while not GLOBALS.reset:
        for event in pygame.event.get():
            mouse = pygame.mouse.get_pos()

            if newgamebutton.is_button_event(event, mouse):
                newgamebutton.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    GLOBALS.reset = True
                    return

            elif rulesbutton.is_button_event(event, mouse):
                rulesbutton.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    rules.show_rules(screen)
                    draw_board()
                    rulesbutton.mode = 'normal'
                    draw_menu()
                    pygame.display.flip()

            elif quitbutton.is_button_event(event, mouse):
                quitbutton.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    pygame.quit()
                    sys.exit()
            elif event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


def show_spectator_options() -> Tuple[str, str]:
    """AI vs AI selection screen"""
    p1_options = pyg_util.GameOptions(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE * 0.7), int(SCREENHEIGHT / 2 - SQUARESIZE * 2)),
        "Minimax",
        "Minimax",
        "Alpha-Beta"
    )
    
    p2_options = pyg_util.GameOptions(
        (int(SCREENWIDTH / 2 + LOCALBOARDSIZE * 0.2), int(SCREENHEIGHT / 2 - SQUARESIZE * 2)),
        "Alpha-Beta",
        "Minimax",
        "Alpha-Beta"
    )
    
    start_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 + SQUARESIZE)),
        'Start Spectate',
        colorfamily=GREEN_FAMILY
    )
    
    # UI text
    title_font = pygame.font.Font('freesansbold.ttf', 32)
    title_surf = title_font.render("Spectator Mode Setup", True, WHITE)
    title_rect = title_surf.get_rect(center=(SCREENWIDTH // 2, int(SCREENHEIGHT * 0.25)))
    
    p1_surf = FONT.render("Player 1 (X)", True, WHITE)
    p1_rect = p1_surf.get_rect(center=p1_options.rect.center)
    p1_rect.y -= SQUARESIZE
    
    p2_surf = FONT.render("Player 2 (O)", True, WHITE)
    p2_rect = p2_surf.get_rect(center=p2_options.rect.center)
    p2_rect.y -= SQUARESIZE
    
    vs_surf = FONT.render("VS", True, WHITE)
    vs_rect = vs_surf.get_rect(center=(SCREENWIDTH // 2, p1_options.rect.centery))

    while True:
        screen.fill(DARK_GRAY)
        screen.blit(title_surf, title_rect)
        screen.blit(p1_surf, p1_rect)
        screen.blit(p2_surf, p2_rect)
        screen.blit(vs_surf, vs_rect)
        
        p1_options.draw(screen)
        p2_options.draw(screen)
        start_button.draw(screen, False)

        for event in pygame.event.get():
            mouse = pygame.mouse.get_pos()

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            p1_options.is_event(event, mouse, screen)
            p2_options.is_event(event, mouse, screen)
            
            if start_button.is_button_event(event, mouse):
                start_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    p1_choice = "minimax" if p1_options.get_option() == "Minimax" else "alpha"
                    p2_choice = "minimax" if p2_options.get_option() == "Minimax" else "alpha"
                    return p1_choice, p2_choice
        
        pygame.display.flip()


def show_main_menu() -> Tuple[str, str]:
    """Main game mode selection"""
    vs_minimax_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 - SQUARESIZE * 2.5)),
        'Human (X) vs Minimax (O)',
        colorfamily=BLUE_FAMILY
    )
    vs_alpha_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 - SQUARESIZE * 1.0)),
        'Human (X) vs Alpha-Beta (O)',
        colorfamily=GREEN_FAMILY
    )
    spectator_button = pyg_util.Button(
        (int(SCREENWIDTH / 2 - LOCALBOARDSIZE / 2), int(SCREENHEIGHT / 2 + SQUARESIZE * 0.5)),
        'Spectator Mode (AI vs AI)',
        colorfamily=RED_FAMILY
    )
    
    title_font = pygame.font.Font('freesansbold.ttf', 48)
    title_surf = title_font.render("Ultimate Tic-Tac-Toe", True, WHITE)
    title_rect = title_surf.get_rect(center=(SCREENWIDTH // 2, int(SCREENHEIGHT * 0.25)))

    while True:
        screen.fill(DARK_GRAY)
        screen.blit(title_surf, title_rect)
        
        vs_minimax_button.draw(screen, False)
        vs_alpha_button.draw(screen, False)
        spectator_button.draw(screen, False)

        for event in pygame.event.get():
            mouse = pygame.mouse.get_pos()

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if vs_minimax_button.is_button_event(event, mouse):
                vs_minimax_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    return "human", "minimax"
            
            elif vs_alpha_button.is_button_event(event, mouse):
                vs_alpha_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    return "human", "alpha"
            
            elif spectator_button.is_button_event(event, mouse):
                spectator_button.draw(screen)
                if event.type == pygame.MOUSEBUTTONUP:
                    return show_spectator_options()
        
        pygame.display.flip()


if __name__ == '__main__':
    """Main program loop"""
    while True:
        # Game setup
        p1_type, p2_type = show_main_menu()
        GLOBALS = GlobalVariables(p1_type=p1_type, p2_type=p2_type)

        # Initial draw
        draw_board(update=False)
        draw_menu()
        pygame.display.flip()

        # Game execution
        main()
        
        # Post-game
        keep_alive()