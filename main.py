import os
import sys
import time
import machine
from machine import RTC
from st7789.fonts import small_txt as font

# speed test
# import micropython
# micropython.mem_info(1)

import kernel.drivers.joystick_driver as joystick
import kernel.drivers.buttons_driver as buttons
import kernel.drivers.screen_driver_6pins as screen

rtc = RTC()
rtc.datetime((2026, 7, 22, 2, 19, 45, 0, 0))



machine.freq(250_000_000)

current_state = "HOME" # app that is currectly running
active_app_module = None

menu_open = False
selected_app_idx = 0


# Frame Change Memory Registers
last_second = -1
last_menu_open = False
last_selected_idx = -1

last_joystick_state = "centered"
last_btn_value = False

MENU_X, MENU_Y, MENU_W, ITEM_H = 20, 30, 200, 25

last_garbage_collect_time = 0

# ==========================================

# ============= Find apps on the device ====================
apps = []
try:
    # Scan everything inside the target apps directory
    all_files = os.listdir("kernel/apps")
    
    # Filter out non-code artifacts and extract python files
    for filename in all_files:
        if filename.endswith(".py") and filename != "__init__.py":
            clean_name = filename.replace(".py", "")
            display_title = clean_name.upper()
            
            apps.append(display_title)
            
    # Fallback default if directory exists but is completely empty
    if not apps:
        apps = ["NO APPS FOUND"]
except OSError:
    # Fail-safe backup structure if folder path doesn't exist on flash yet
    print("Warning: 'kernel/apps' directory missing!")
    apps = ["DIR ERROR"]

apps.sort()

# ==============================================================

# Initial single setup wipe
screen.display.fill(screen.BLACK)

# ======================= FUNCTIONS =======================

def update_clock_display():
    """Only updates the clock if the current second has advanced."""
    global last_second
    year, month, day, _, hour, minute, second, _ = rtc.datetime()
    
    if second != last_second:
        last_second = second
        time_str = "{:02d}:{:02d}:{:02d}".format(hour, minute, second)
        date_str = "{:04d}-{:02d}-{:02d}".format(year, month, day)
        
        # Only rewrite the navbar slice
        screen.display.fill_rect(0, 0, screen.DISP_WIDTH, 24, screen.NAVBAR)
        screen.display.text(font, date_str, 8, 4, screen.WHITE, screen.NAVBAR)
        screen.display.text(font, time_str, 165, 4, screen.WHITE, screen.NAVBAR)

def update_menu_display():
    """Only draws the menu when it opens, closes, or a new item is highlighted."""
    global last_menu_open, last_selected_idx
    
    # Condition A: Menu was closed and remains closed -> Do nothing
    if not menu_open and not last_menu_open:
        return
        
    # Condition B: Menu just closed -> Clear artifacts once
    if not menu_open and last_menu_open:
        screen.display.fill_rect(0, 25, screen.DISP_WIDTH, screen.DISP_HEIGHT - 25, screen.BLACK)
        last_menu_open = False
        return

    # Condition C: Menu is open -> Redraw only if it just opened or selection moved
    if menu_open and (not last_menu_open or selected_app_idx != last_selected_idx):
        last_menu_open = True
        last_selected_idx = selected_app_idx
        
        menu_h = (len(apps) * ITEM_H) + 10
        screen.display.fill_rect(MENU_X, MENU_Y, MENU_W, menu_h, screen.MENU_BG)
        screen.display.rect(MENU_X, MENU_Y, MENU_W, menu_h, screen.MENU_BRD)
        
        for index, app_name in enumerate(apps):
            item_y = MENU_Y + 5 + (index * ITEM_H)
            if index == selected_app_idx:
                screen.display.fill_rect(MENU_X + 5, item_y, MENU_W - 10, ITEM_H - 2, screen.SELECT_BG)
                screen.display.text(font, app_name, MENU_X + 15, item_y + 4, screen.WHITE, screen.SELECT_BG)
            else:
                screen.display.text(font, app_name, MENU_X + 15, item_y + 4, screen.UNSEL_TX, screen.MENU_BG)
       
                
 # ================ Launch Applications ===================               
                
def launch_application(app_title):
    """Dynamically loads and starts an application from kernel/apps."""
    global current_state, active_app_module, menu_open
    
    file_name = app_title.lower()
    module_path = "kernel.apps.{}".format(file_name)
    print("Kernel: Launching {}...".format(module_path))
    
    try:
        # Dynamically import the python module
        imported_module = __import__(module_path, globals(), locals(), ['*'])
        active_app_module = imported_module
        
        # Clean up the screen canvas
        menu_open = False
        clear_menu_area()
        
        current_state = "APP_RUNNING"
        
        # Fire the application's unique initialization boot hook       
        active_app_module.start(screen.display, font)
        
    except ImportError as e:
        print("Kernel Error: Failed to open app file!", e)
        current_state = "HOME"
    
    
def exit_application():
    """Closes the running application and returns cleanly to the HOME screen."""
    global current_state, active_app_module, menu_open
    
    if active_app_module is not None:
        print("Kernel: Exiting app...")
        
        # Trigger the app's internal close clean-up routine
        try:
            active_app_module.close()
        except AttributeError:
            pass # Skip if the app doesn't have a close() function
            
        # Get the lower-case file name to remove it from memory
        file_name = apps[selected_app_idx].lower()
        module_path = "kernel.apps.{}".format(file_name)
        
        # Unload the module from MicroPython's RAM cache
        if module_path in sys.modules:
            sys.modules.pop(module_path)
            
    # Reset OS parameters and completely clear the screen canvas
    active_app_module = None
    menu_open = False
    screen.display.fill(screen.BLACK) 
    
    # Force the clock memory state register to redraw on the next frame tick
    global last_second
    last_second = -1 
    
    current_state = "HOME"
    print("Kernel: Returned to HOME screen.")

def clear_menu_area():
    screen.display.fill_rect(0, 25, 240, 295, 0)               

# ==========================================
# MASTER RUNTIME LOOP
# ==========================================
print("Booting Smooth Mini OS...")

while True:
    # Read Hardware Driver Sensors Instantly
    # t0 = time.ticks_ms()
    joystick_state, btn_state = joystick.read_joystick()
    # t1 = time.ticks_ms()
    # print("joystick:", time.ticks_diff(t1, t0))
    escape_pressed = buttons.read_escape_button()
    
    # ==========================================
    # STATE A: HOME & MENU NAVIGATION
    # ==========================================
    if current_state == "HOME":
        # Keep time counters ticking over smoothly
        update_clock_display()
        update_menu_display()
        
        # Reset our safety launch lock once the user releases the button
        if not btn_state:
            app_just_launched = False
        
        # 1. Toggle drop-down menu open/closed on joystick click ONLY
        if btn_state and not last_btn_value:
            menu_open = not menu_open
            # If we are closing the menu, clean up the screen artifacts
            if not menu_open:
                clear_menu_area()
                
        # 2. Process scrolling and launching ONLY when the joystick state shifts
        if joystick_state != last_joystick_state:
            if menu_open:
                if joystick_state == "down":
                    selected_app_idx = (selected_app_idx + 1) % len(apps)
                elif joystick_state == "up":
                    selected_app_idx = (selected_app_idx - 1) % len(apps)
                    
                # 3. NEW LAUNCH TRIGGER: Push joystick RIGHT to start the app
                elif joystick_state == "right" and not app_just_launched:
                    if apps[selected_app_idx] not in ["NO APPS FOUND", "DIR ERROR"]:
                        app_just_launched = True # Engage safety lock
                        launch_application(apps[selected_app_idx])

    # ==========================================
    # STATE B: APPLICATION ACTIVELY EXECUTING
    # ==========================================
    elif current_state == "APP_RUNNING":
        # Check if the breadboard escape button (Button 2) is being pressed
        if escape_pressed:
            exit_application()
        else:
            # If not exiting, pass inputs straight into the app's update tick
            if active_app_module is not None:
                active_app_module.update(joystick_state, btn_state)
                
    # Garbage Collector
    import gc
    # t0 = time.ticks_ms()
    gc.threshold(gc.mem_free() // 4 + gc.mem_alloc())
    # t1 = time.ticks_ms()
    # print("gc:", time.ticks_diff(t1, t0))
        
       
    last_joystick_state = joystick_state
    last_btn_value = btn_state
    
    time.sleep_ms(10)

