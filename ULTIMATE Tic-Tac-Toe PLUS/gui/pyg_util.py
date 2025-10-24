from typing import List
from gui.pyg_init import *
import sys

class Button:
    """Interactive button"""
    def __init__(self, pos: Tuple[int, int], text: str, width: int = LOCALBOARDSIZE, height: int = SQUARESIZE,
                 colorfamily: ColorFamily = GRAY_FAMILY, textcolor: RGBColor = BLACK) -> None:
        # Button states
        self.NORMAL = 0
        self.PRESSED = 1
        self.HOVER = 2

        self.rect: pygame.Rect = pygame.Rect(pos[0], pos[1], width, height)
        self.text: str = text
        self.colorfamily: ColorFamily = colorfamily
        self.textcolor: RGBColor = textcolor
        self.mode: int = self.NORMAL

        # Button surfaces
        self.normal_surface: pygame.Surface = pygame.Surface(self.rect.size)
        self.pressed_surface: pygame.Surface = pygame.Surface(self.rect.size)
        self.hover_surface: pygame.Surface = pygame.Surface(self.rect.size)
        self.update()

    def update(self) -> None:
        """Update button appearance"""
        w = self.rect.width
        h = self.rect.height

        # Background colors
        self.normal_surface.fill(self.colorfamily[1])
        self.pressed_surface.fill(self.colorfamily[0])
        self.hover_surface.fill(self.colorfamily[0])

        # Button text
        caption_surface = FONT.render(self.text, True, self.textcolor)
        caption_rect = caption_surface.get_rect()
        caption_rect.center = w // 2, h // 2
        self.normal_surface.blit(caption_surface, caption_rect)
        self.pressed_surface.blit(caption_surface, caption_rect)
        self.hover_surface.blit(caption_surface, caption_rect)

        # Button borders
        pygame.draw.rect(self.normal_surface, BLACK, pygame.Rect((0, 0, w, h)), 1)
        pygame.draw.line(self.normal_surface, WHITE, (1, 1), (w - 2, 1))
        pygame.draw.line(self.normal_surface, WHITE, (1, 1), (1, h - 2))
        pygame.draw.line(self.normal_surface, DARK_GRAY, (1, h - 1), (w - 1, h - 1))
        pygame.draw.line(self.normal_surface, DARK_GRAY, (w - 1, 1), (w - 1, h - 1))

    def draw(self, surface: pygame.Surface, update: bool = True) -> None:
        """Draw button"""
        if self.mode == self.NORMAL:
            surface.blit(self.normal_surface, self.rect)
        elif self.mode == self.PRESSED:
            surface.blit(self.pressed_surface, self.rect)
        elif self.mode == self.HOVER:
            surface.blit(self.hover_surface, self.rect)

        if update:
            pygame.display.update(self.rect)

    def is_button_event(self, event: pygame.event, mouse: Tuple[int, int]) -> bool:
        """Handle button events"""
        if self.rect.collidepoint(mouse[0], mouse[1]):
            if (event.type == pygame.MOUSEMOTION or event.type == pygame.MOUSEBUTTONUP) and self.mode != self.HOVER:
                self.mode = self.HOVER
                return True
            elif event.type == pygame.MOUSEBUTTONDOWN and self.mode != self.PRESSED:
                self.mode = self.PRESSED
                return True
        elif self.mode != self.NORMAL:
            self.mode = self.NORMAL
            return True
        return False

class GameOptionButton(Button):
    """Option selection button"""
    def __init__(self, pos: Tuple[int, int], text: str) -> None:
        Button.__init__(self, pos, text, width=int(.45 * LOCALBOARDSIZE), height=int(.75 * SQUARESIZE))
        self.selected: bool = False
        self.selected_surface: pygame.Surface = pygame.Surface(self.rect.size)
        self.update_surfaces()

    def update_surfaces(self) -> None:
        """Update option surfaces"""
        self.update()
        # Selected surface
        self.selected_surface.fill(MEDIUM_BLUE)
        w = self.rect.width
        h = self.rect.height
        caption_surface = FONT.render(self.text, True, LIGHT_GRAY)
        caption_rect = caption_surface.get_rect()
        caption_rect.center = w // 2, h // 2
        self.selected_surface.blit(caption_surface, caption_rect)
        pygame.draw.rect(self.selected_surface, BLACK, pygame.Rect((0, 0, w, h)), 1)

    def draw_option(self, surface: pygame.Surface, update: bool = True) -> None:
        """Draw option button"""
        if self.selected:
            surface.blit(self.selected_surface, self.rect)
        else:
            self.draw(surface, update=False)
        if update:
            pygame.display.update(self.rect)

class GameOptions:
    """Option selection group"""
    def __init__(self, pos: Tuple[int, int], default: str, *options: str) -> None:
        self.rect: pygame.Rect = pygame.Rect(pos, (int(.45 * LOCALBOARDSIZE), int(.75 * SQUARESIZE)))
        self.current_option: GameOptionButton
        self.options: List[GameOptionButton] = []
        for i in range(len(options)):
            left = pos[0]
            top = pos[1] + (i * .75 * SQUARESIZE)
            self.options.append(GameOptionButton((left, top), options[i]))
            if options[i] == default:
                self.current_option = self.options[i]
                self.current_option.selected = True

    def is_event(self, event: pygame.event, mouse: Tuple[int, int], surface: pygame.Surface) -> bool:
        """Handle option events"""
        for button in self.options:
            if button.is_button_event(event, mouse):
                if event.type == pygame.MOUSEBUTTONUP and not button.selected:
                    self.current_option.selected = False
                    self.current_option.draw_option(surface)
                    button.selected = True
                    self.current_option = button
                button.draw_option(surface)
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        """Draw options"""
        for button in self.options:
            button.draw_option(surface, False)

    def get_option(self) -> str:
        """Get selected option"""
        return self.current_option.text

class TextArea:
    """Text display area"""
    def __init__(self) -> None:
        self.rect: pygame.Rect = pygame.Rect(GLOBALBOARDSIZE + BOARDERSIZE, BOARDERSIZE + int(0.25 * SQUARESIZE),
                                             LOCALBOARDSIZE, SQUARESIZE)
        # Top section
        self.top_rect: pygame.Rect = pygame.Rect(GLOBALBOARDSIZE + BOARDERSIZE, BOARDERSIZE + int(0.25 * SQUARESIZE),
                                                 LOCALBOARDSIZE, SQUARESIZE // 2)
        self.top_surface: pygame.Surface = pygame.Surface(self.top_rect.size)
        # Bottom section
        self.bot_rect: pygame.Rect = pygame.Rect(GLOBALBOARDSIZE + BOARDERSIZE,
                                                 BOARDERSIZE + (SQUARESIZE // 4) + (SQUARESIZE // 2),
                                                 LOCALBOARDSIZE, SQUARESIZE // 2)
        self.bot_surface: pygame.Surface = pygame.Surface(self.bot_rect.size)

    def set_text(self, top_text: str, bot_text: str, surface: pygame.Surface, color: RGBColor = BLACK) -> None:
        """Update text display"""
        self.top_surface.fill(WHITE)
        self.bot_surface.fill(WHITE)

        # Top text
        top_text_surface = FONT.render(top_text, True, color)
        top_text_rect = top_text_surface.get_rect()
        top_text_rect.center = self.top_rect.width // 2, self.top_rect.height // 2
        self.top_surface.blit(top_text_surface, top_text_rect)
        surface.blit(self.top_surface, self.top_rect)

        # Bottom text
        bot_text_surface = FONT.render(bot_text, True, color)
        bot_text_rect = bot_text_surface.get_rect()
        bot_text_rect.center = self.bot_rect.width // 2, self.bot_rect.height // 2
        self.bot_surface.blit(bot_text_surface, bot_text_rect)
        surface.blit(self.bot_surface, self.bot_rect)

        pygame.display.update(self.rect)

class RulesScreen:
    """Game rules display"""
    def __init__(self) -> None:
        self.offset: Tuple[int, int] = (SQUARESIZE, SQUARESIZE)
        self.rect: pygame.Rect = pygame.Rect(self.offset[0], self.offset[1], GLOBALBOARDSIZE - 2 * SQUARESIZE,
                                             GLOBALBOARDSIZE - 2 * SQUARESIZE)
        self.surface: pygame.Surface = pygame.Surface(self.rect.size)
        self.ok_button: Button = Button((self.rect.centerx - (LOCALBOARDSIZE // 2) - self.offset[0],
                                         GLOBALBOARDSIZE - int(2.5 * SQUARESIZE) - self.offset[1]), 'OK')

        # Load rules text
        with open("gui/rules.txt", 'r') as file:
            self.lines_of_text: List[str] = file.readlines()

        self.write_rules()
        self.ok_button.draw(self.surface, False)

    def write_rules(self) -> None:
        """Render rules text"""
        for i in range(len(self.lines_of_text)):
            line = self.lines_of_text[i]
            text_surface = FONT.render('> ' + line[:-1], True, GREEN)
            text_rect = text_surface.get_rect()
            text_rect.topleft = (8, 8 + 24 * i)
            self.surface.blit(text_surface, text_rect)

    def show_rules(self, screen: pygame.display) -> None:
        """Display rules screen"""
        screen.blit(self.surface, self.rect)
        pygame.display.update(self.rect)

        # Wait for user input
        while True:
            for event in pygame.event.get():
                mouse = pygame.mouse.get_pos()
                mouse = (mouse[0] - self.offset[0], mouse[1] - self.offset[1])

                if self.ok_button.is_button_event(event, mouse):
                    self.ok_button.draw(self.surface, False)
                    screen.blit(self.surface, self.rect)
                    pygame.display.update(self.ok_button.rect)
                    if event.type == pygame.MOUSEBUTTONUP:
                        return
                elif event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()