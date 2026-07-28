from machine import ADC, Pin

# Initialize hardware pins
_btn = Pin(22, Pin.IN, Pin.PULL_UP) 
_x_axis = ADC(Pin(26))   # VRx
_y_axis = ADC(Pin(27))   # VRy

_TOLERANCE = 7000

def read_joystick():
    """Reads hardware sensors once and returns (state_string, click_boolean)"""
    x = _x_axis.read_u16()
    y = _y_axis.read_u16()
    
    joystick_state = "centered"
    
    if abs(x - 32000) <= _TOLERANCE and abs(y - 32000) <= _TOLERANCE:
        joystick_state = "centered"
    elif abs(x - 32000) <= _TOLERANCE and abs(y - 0) <= _TOLERANCE:
        joystick_state = "up"
    elif abs(x - 32000) <= _TOLERANCE and abs(y - 65359) <= _TOLERANCE:
        joystick_state = "down"
    elif abs(x - 0) <= _TOLERANCE and abs(y - 32000) <= _TOLERANCE:
        joystick_state = "left"
    elif abs(x - 65359) <= _TOLERANCE and abs(y - 32000) <= _TOLERANCE:
        joystick_state = "right"

    btn_state = not _btn.value()
    return joystick_state, btn_state

