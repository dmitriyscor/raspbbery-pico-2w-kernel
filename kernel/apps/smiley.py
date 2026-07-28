# kernel/apps/smiley.py
import time

YELLOW = 0xFCE0
BLACK  = 0x0000

def start(display_device, font):
    """Called once by the kernel when the user opens the game."""
    print("Smiley")
    display_device.fill_rect(0, 0, 240, 295, 0)
    draw_smiley(display_device, YELLOW, BLACK)
    
    display_device.text(font, "Smile!", 100, 100, 0xFFFF, 0)

def update(joystick_direction, button_clicked):
    """Called continuously by the master kernel loop."""
    if joystick_direction != "centered":
        print("Steering Input ->", joystick_direction)

def close():
    """Called by the kernel when exiting."""
    print("SMILEY: Cleaning up...")
    
    
def draw_smiley(display, color_1, color_2):
    cx = 120
    cy = 170
    
    display.fill_rect(cx - 30, cy - 30, 60, 60, color_1)
    display.fill_rect(cx - 15, cy - 15, 4, 8, color_2)
    display.fill_rect(cx + 11, cy - 15, 4, 8, color_2)
    display.fill_rect(cx - 10, cy + 12, 20, 4, color_2)
    display.fill_rect(cx - 14, cy + 8, 4, 4, color_2)
    display.fill_rect(cx + 10, cy + 8, 4, 4, color_2)

