## kernel/apps/sys-monitor.py
import os
import gc
import time
import machine

display_dev = None
sys_font = None

last_update_time = 0


def start(display_device, font):
    """Called once by the kernel when the user opens the game."""
    
    global display_dev, sys_font
    print("System Monitor Initialized")
    
    
    display_dev = display_device
    sys_font = font
    
    # Clear the game arena area with pure black
    display_dev.fill_rect(0, 0, 240, 295, 0) 
    
    # Pass the font object as the first parameter (using White text on Black background)
    display_dev.text(sys_font, "System Monitor", 20, 20, 0xFFFF, 0)

def update(joystick_direction, button_clicked):
    """Called continuously by the master kernel loop."""
    
    global last_update_time
    current_time = time.ticks_ms()
        
    if time.ticks_diff(current_time, last_update_time) >= 500:
        last_update_time = current_time
        
        cpu_mhz = int(machine.freq() / 1_000_000)
        
        
        ram_free = gc.mem_free()
        ram_alloc = gc.mem_alloc()
        ram_total = ram_free + ram_alloc
        ram_usage_percent = int((ram_alloc / ram_total) * 100)
        
        
        fs_info = os.statvfs('/')
        block_size = fs_info[0]
        total_space = (fs_info[2] * block_size) / 1024 # KB
        free_space = (fs_info[3] * block_size) / 1024  # KB
        used_space_kb = total_space - free_space
        storage_percent = int((used_space_kb / total_space) * 100)
    
    
        # display the data and update every 0.5 seconds
        update_stats(cpu_mhz, ram_usage_percent, ram_free, storage_percent)
    
    
def close():
    """Called by the kernel when exiting."""
    print("System Monitor: Cleaning up...")
    
    

def update_stats(cpu_f, ram_p, ram_f, stor_p):
    """Clears and prints the changing system metrics safely using string formatting."""
    
    # Format texts using safe string structures to avoid concatenation crashes
    cpu_str   = "CPU Freq: {} MHz".format(cpu_f)
    ram_str   = "RAM Used: {}%".format(ram_p)
    ram_f_str = "RAM Free: {} KB".format(int(ram_f / 1024))
    stor_str  = "Disk Used: {}%".format(stor_p)
    
    # Render the data items separated vertically inside our frame line rows
    # The text background color is explicitly set to 0 (Black) to auto-erase old digits
    display_dev.text(sys_font, cpu_str,   35, 80,  0xFFFF, 0)
    display_dev.text(sys_font, ram_str,   35, 120, 0xFFFF, 0)
    display_dev.text(sys_font, ram_f_str, 35, 150, 0xAAAA, 0) # Muted gray color
    display_dev.text(sys_font, stor_str,  35, 190, 0xFFFF, 0)    

