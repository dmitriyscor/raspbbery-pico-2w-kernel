# kernel/apps/snake.py
import time
import random
from collections import deque

WIDTH = 192
HEIGHT = 192
GRID_SIZE = 4
MAX_SNAKE_LEN = (WIDTH // GRID_SIZE) * (HEIGHT // GRID_SIZE)

SNAKE_COLOR = 0x9EAE
FOOD_COLOR = 0xE2AA
BG_COLOR = 0x0000
TEXT_COLOR = 0xFFFF
GAME_OVER_COLOR = 0xF800

snake = None
snake_set = None
direction_x = GRID_SIZE
direction_y = 0

food_x = 0
food_y = 0
score = 0

fname = "snake-save.txt"
best_score = 0

game_over = False
last_tick_time = 0
frame_delay_ms = 40

_disp = None
_font = None
_last_score_drawn = -1


def start(display_device, font):
    """Called once by the kernel when the user opens the game."""
    global best_score, _disp, _font, game_over, last_tick_time

    try:
        with open(fname, "r") as f:
            content = f.read().strip()
            best_score = int(content) if content else 0
    except (OSError, ValueError):
        best_score = 0
        try:
            with open(fname, "w") as f:
                f.write("0")
        except OSError:
            pass

    _disp = display_device
    _font = font

    _disp.fill_rect(0, 0, 240, 295, BG_COLOR)
    _disp.text(_font, "SNAKE GAME", 70, 100, TEXT_COLOR, BG_COLOR)

    reset_game()
    game_over = True
    last_tick_time = time.ticks_ms()


def update(joystick_direction, button_clicked):
    """Called continuously by the master kernel loop."""
    global game_over, last_tick_time

    handle_input(joystick_direction, button_clicked)

    if game_over:
        if button_clicked:
            reset_game()
            draw_arena()
        return

    current_time = time.ticks_ms()
    if time.ticks_diff(current_time, last_tick_time) >= frame_delay_ms:
        last_tick_time = current_time
        handle_game()


def close():
    """Called by the kernel when exiting."""
    print("SNAKE: Cleaning up...")


def reset_game():
    """Initializes or resets all game states using bit-packed coordinates."""
    global snake, snake_set, direction_x, direction_y, score, game_over
    global _last_score_drawn, last_tick_time

    initial = [(40 << 8) | 32, (36 << 8) | 32, (32 << 8) | 32]
    snake = deque(initial, MAX_SNAKE_LEN)
    snake_set = set(initial)

    direction_x = GRID_SIZE
    direction_y = 0
    score = 0
    game_over = False
    _last_score_drawn = -1
    last_tick_time = time.ticks_ms()
    spawn_fruit()


def draw_arena():
    """Clears the canvas and draws the initial frame state."""
    _disp.fill_rect(0, 0, 240, 295, BG_COLOR)
    _disp.rect(0, 0, WIDTH + 2, HEIGHT + 2, TEXT_COLOR)

    _disp.fill_rect(food_x + 1, food_y + 1, GRID_SIZE, GRID_SIZE, FOOD_COLOR)

    for packed in snake:
        sx = packed >> 8
        sy = packed & 0xFF
        _disp.fill_rect(sx + 1, sy + 1, GRID_SIZE, GRID_SIZE, SNAKE_COLOR)

    draw_score()
    draw_best_score()


def draw_score():
    """Renders the current score counter, only if it changed."""
    global _last_score_drawn

    if score == _last_score_drawn:
        return

    _last_score_drawn = score
    _disp.fill_rect(0, HEIGHT + 10, 240, 20, BG_COLOR)
    _disp.text(_font, "SCORE: {}".format(score), 10, HEIGHT + 10, TEXT_COLOR, BG_COLOR)


def draw_best_score():
    _disp.text(_font, "BEST: {}".format(best_score), 120, HEIGHT + 10, TEXT_COLOR, BG_COLOR)


def handle_input(joystick_direction, button_clicked):
    """Updates direction variables while blocking 180-degree self-collisions."""
    global direction_x, direction_y

    if joystick_direction == "up" and direction_y == 0:
        direction_x, direction_y = 0, -GRID_SIZE
    elif joystick_direction == "down" and direction_y == 0:
        direction_x, direction_y = 0, GRID_SIZE
    elif joystick_direction == "left" and direction_x == 0:
        direction_x, direction_y = -GRID_SIZE, 0
    elif joystick_direction == "right" and direction_x == 0:
        direction_x, direction_y = GRID_SIZE, 0


def handle_game():
    """Calculates single tick game logic (movement, eating, dying)."""
    global score

    head_packed = snake[0]
    hx = (head_packed >> 8) + direction_x
    hy = (head_packed & 0xFF) + direction_y

    if hx < 0 or hx >= WIDTH or hy < 0 or hy >= HEIGHT:
        trigger_game_over()
        return

    new_head_packed = (hx << 8) | hy
    ate_food = (hx == food_x and hy == food_y)
    tail_packed = snake[-1]

    if new_head_packed in snake_set and (ate_food or new_head_packed != tail_packed):
        trigger_game_over()
        return

    snake.appendleft(new_head_packed)
    snake_set.add(new_head_packed)
    _disp.fill_rect(hx + 1, hy + 1, GRID_SIZE, GRID_SIZE, SNAKE_COLOR)

    if ate_food:
        score += 1
        draw_score()
        spawn_fruit()
        _disp.fill_rect(food_x + 1, food_y + 1, GRID_SIZE, GRID_SIZE, FOOD_COLOR)
    else:
        tail_packed = snake.pop()
        snake_set.discard(tail_packed)
        tx = tail_packed >> 8
        ty = tail_packed & 0xFF
        _disp.fill_rect(tx + 1, ty + 1, GRID_SIZE, GRID_SIZE, BG_COLOR)


def spawn_fruit():
    """Finds a random free tile to place the fruit, O(1) collision check."""
    global food_x, food_y

    while True:
        fx = random.randint(0, (WIDTH // GRID_SIZE) - 1) * GRID_SIZE
        fy = random.randint(0, (HEIGHT // GRID_SIZE) - 1) * GRID_SIZE
        packed = (fx << 8) | fy
        if packed not in snake_set:
            food_x, food_y = fx, fy
            return


def trigger_game_over():
    """Triggers game over state and draws end text."""
    global game_over, best_score

    game_over = True

    if score > best_score:
        best_score = score
        try:
            with open(fname, "w") as f:
                f.write(str(best_score))
        except OSError:
            print("Error saving high score!")

    draw_best_score()
    _disp.text(_font, "GAME OVER", 75, 80, GAME_OVER_COLOR, BG_COLOR)
    _disp.text(_font, "Press Button to Restart", 35, 110, TEXT_COLOR, BG_COLOR)