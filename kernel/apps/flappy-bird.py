# kernel/apps/flappy-bird.py
import time

def start(display_device, font):
    """Called once by the kernel when the user opens the game."""
    print("FLAPPY-BIRD: Game Initialized")
    
    # Clear the game arena area with pure black
    display_device.fill_rect(0, 0, 240, 295, 0) 
    
    # Pass the font object as the first parameter (using White text on Black background)
    display_device.text(font, "FLAPPY-BIRD", 80, 100, 0xFFFF, 0)

def update(joystick_direction, button_clicked):
    """Called continuously by the master kernel loop."""
    if joystick_direction != "centered":
        print("FLAPPY-BIRD: Steering Input ->", joystick_direction)

def close():
    """Called by the kernel when exiting."""
    print("FLAPPY-BIRD: Cleaning up...")

