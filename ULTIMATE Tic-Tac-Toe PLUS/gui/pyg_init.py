from typing import Tuple
import pygame

# Dimensions
SQUARESIZE = 64
WHITESPACE = 64
BOARDERSIZE = WHITESPACE // 2
LOCALBOARDSIZE = SQUARESIZE * 3
GLOBALBOARDSIZE = SQUARESIZE * 9 + WHITESPACE * 3
MENUWIDTH = LOCALBOARDSIZE + 2 * BOARDERSIZE
DIFF = int(SQUARESIZE * 0.4)

# Colors
RGBColor = Tuple[int, int, int]

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

LIGHT_GRAY = (200, 200, 200)
MEDIUM_GRAY = (150, 150, 150)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

LIGHT_RED = (255, 150, 150)
MEDIUM_RED = (225, 50, 50)
RED = (200, 0, 0)

LIGHT_GREEN = (150, 255, 150)
MEDIUM_GREEN = (50, 225, 50)
GREEN = (0, 200, 0)

LIGHT_BLUE = (150, 150, 255)
MEDIUM_BLUE = (50, 50, 225)
BLUE = (0, 0, 200)

ORANGE = (255, 165, 0)

# Color families
ColorFamily = Tuple[RGBColor, RGBColor]

GRAY_FAMILY = (LIGHT_BLUE, MEDIUM_GRAY)
RED_FAMILY = (MEDIUM_RED, RED)
GREEN_FAMILY = (MEDIUM_GREEN, GREEN)
BLUE_FAMILY = (MEDIUM_BLUE, BLUE)

# Screen dimensions
SCREENWIDTH = GLOBALBOARDSIZE + MENUWIDTH
SCREENHEIGHT = GLOBALBOARDSIZE

# Screen areas
GLOBALBOARDAREA = pygame.Rect(0, 0, GLOBALBOARDSIZE, GLOBALBOARDSIZE)
MENUAREA = pygame.Rect(GLOBALBOARDSIZE, 0, MENUWIDTH, SCREENHEIGHT)

# Font
pygame.font.init()
FONT = pygame.font.Font('freesansbold.ttf', 16)

def draw_x(center: Tuple[int, int], surface: pygame.Surface):
    """Draw X symbol"""
    pygame.draw.line(surface, BLUE, center, (center[0] + DIFF, center[1] + DIFF), 5)
    pygame.draw.line(surface, BLUE, center, (center[0] - DIFF, center[1] + DIFF), 5)
    pygame.draw.line(surface, BLUE, center, (center[0] + DIFF, center[1] - DIFF), 5)
    pygame.draw.line(surface, BLUE, center, (center[0] - DIFF, center[1] - DIFF), 5)