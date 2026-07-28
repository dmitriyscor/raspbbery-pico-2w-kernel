import st7789py as st7789
from machine import SPI, Pin

# ==========================================
# DISPLAY INITIALIZATION
# ==========================================
DISP_WIDTH, DISP_HEIGHT = 240, 320

disp_spi = SPI(
    1, 
    baudrate=60000000, 
    sck=Pin(10), 
    mosi=Pin(11), 
    miso=None
)

# This is the master display instance shared across the OS
display = st7789.ST7789(
    disp_spi, 
    DISP_WIDTH, 
    DISP_HEIGHT, 
    reset=None, 
    cs=Pin(13, Pin.OUT), 
    dc=Pin(12, Pin.OUT), 
    backlight=None
)

# ==========================================
# EXPORT GLOBAL OS COLOR PALETTE
# ==========================================
BLACK     = st7789.BLACK
WHITE     = st7789.WHITE

NAVBAR    = st7789.color565(40, 44, 52)   # Slate gray

MENU_BG   = st7789.color565(30, 30, 35)   # Dark dropdown background
MENU_BRD  = st7789.color565(70, 130, 180) # Steel blue border
SELECT_BG = st7789.color565(0, 120, 215)  # Electric blue highlight
UNSEL_TX  = st7789.color565(180, 180, 180)# Muted gray text

TITLE_TX  = st7789.color565(56, 80, 107)  # Dusk Blue




