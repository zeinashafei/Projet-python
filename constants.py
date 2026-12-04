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
    PAUSED = "paused"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_DIM = (150, 150, 170)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

# --- Effects duration ---
BOOST_BLOCK_DURATION = 0.8
# Distance (pixels) under which a car runs over a banana peel.
BANANA_RADIUS = 20
# Distance (pixels) under which a car is caught by an explosion.
BOMB_RADIUS = 80
# Time (seconds) before a bomb explodes.
PLANTED_BOMB_DELAY = 2.0
FALLING_BOMB_DELAY = 0.6


# --- Effects ---
EFFECT_BOOST = "boost"
LOCK_STEERING = "steering"
LOCK_BRAKES = "brakes"
LOCK_ENGINE = "engine"
LOCK_INVERTED = "inverted"


BANANA_COLOR = (250, 215, 40)
BANANA_EDGE = (120, 90, 10)
BOMB_COLOR = (25, 25, 30)
FUSE_COLOR = (255, 90, 30)
SHADOW_COLOR = (0, 0, 0, 90)
# A falling bomb starts this many pixels above the ground.
FALL_HEIGHT = 160


COMMENT_PREFIX = "#"
TERRAIN_TITLE = "terrain:"
BLOCKS_TITLE = "blocks:"
EMPTY_BLOCK = "."



COUNTDOWN_SECONDS = 3
# vue que les ordi stocke les nombre en virgule le clacul ne tombe pas juste
TIME_EPSILON = 1e-9


PANEL_WIDTH = 250
PANEL_HEIGHT = 56
MARGIN = 6
# "GO !" stays on screen this long (seconds) after the countdown.
GO_DURATION = 1.0
EFFECT_COLOR = (255, 120, 60)



CAR_COLORS = ((255, 60, 0), (0, 120, 255))
# Half the size of the square used to test if a car touches a wall.
CAR_HIT_RADIUS = CAR_WIDTH // 2
# Share of the speed kept (and reversed) when a car bounces off a wall.
WALL_BOUNCE = 0.5