from machine import Pin

# Initialize breadboard button
_btn1_pin = Pin(16, Pin.IN, Pin.PULL_UP) 

def read_escape_button():
    """Returns True if the breadboard button is currently pressed"""
    return not _btn1_pin.value()

