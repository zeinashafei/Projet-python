WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

CAR_ACCELERATION = 0.05
CAR_WIDTH = 30
CAR_HEIGHT = 50


class GameState:
    MENU = "menu"
    CIRCUIT_SELECT = "circuit_select"
    RACING = "racing"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

# --- Effects duration ---
BOOST_BLOCK_DURATION = 0.8

# --- Effects ---
EFFECT_BOOST = "boost"
LOCK_STEERING = "steering"
LOCK_BRAKES = "brakes"
LOCK_ENGINE = "engine"
LOCK_INVERTED = "inverted"