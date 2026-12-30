
import pygame
import random
import time
import ast
import operator

pygame.init()

SCREEN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
SW, SH = SCREEN.get_size()

W = 480
H = int(W * SH / SW)
canvas = pygame.Surface((W, H))

pygame.display.set_caption("German Hulk Edition")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 15)
SMALL = pygame.font.SysFont("arial", 12)
TITLE = pygame.font.SysFont("arial", 19, bold=True)
BIG = pygame.font.SysFont("arial", 27, bold=True)

BLUE = (0, 80, 180)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (190, 190, 190)
GREEN = (40, 180, 70)
RED = (210, 50, 50)
YELLOW = (255, 220, 70)

# ==========================================
# HERMINTEL BURGER i7
# ==========================================

hermintel_base = random.randint(50, 60)
hermintel_fps = hermintel_base

GPU_PROTECTION = 4

last_activity = time.perf_counter()
next_recovery = last_activity + 2


def register_load(amount):
    global hermintel_fps
    global last_activity, next_recovery

    if amount > 4:
        amount -= GPU_PROTECTION

    hermintel_fps = max(1, hermintel_fps - amount)

    last_activity = time.perf_counter()
    next_recovery = last_activity + 2


def normal_action():
    register_load(1)


def fast_action():
    register_load(3)


def update_performance():
    global hermintel_fps, next_recovery

    now = time.perf_counter()

    if now >= next_recovery:
        elapsed = int(now - next_recovery) + 1

        hermintel_fps = min(
            hermintel_base,
            hermintel_fps + elapsed * 5
        )

        next_recovery += elapsed


# ==========================================
# DESKTOP
# ==========================================

TASKBAR_H = 44
TASKBAR_Y = H - TASKBAR_H

desktop_color = (60, 120, 190)

desktop_icons = [
    ("My Computer", 20, 45),
    ("Hermintel", 135, 45),
    ("Burger Clicker", 20, 155),
    ("About", 135, 155),
    ("Calculator", 20, 265),
    ("Internet", 135, 265),
    ("Settings", 20, 375),
    ("Recycle Bin", 135, 375)
]

windows = []
buttons = []
start_menu = False

burger_score = 0
calculator_text = ""

last_input_source = None
last_input_time = 0
last_input_pos = (0, 0)


# ==========================================
# HELPERS
# ==========================================

def draw_text(text, x, y, color=BLACK, font=FONT):
    img = font.render(str(text), True, color)
    canvas.blit(img, (x, y))


def draw_button(rect, text, color=GRAY):
    pygame.draw.rect(canvas, color, rect)
    pygame.draw.rect(canvas, (80, 80, 80), rect, 2)

    img = SMALL.render(text, True, BLACK)

    canvas.blit(
        img,
        (
            rect.centerx - img.get_width() // 2,
            rect.centery - img.get_height() // 2
        )
    )


def to_logical(pos):
    return (
        int(pos[0] * W / SW),
        int(pos[1] * H / SH)
    )


def add_button(rect, action, win=None):
    buttons.append({
        "rect": rect,
        "action": action,
        "window": win
    })


# ==========================================
# WINDOWS
# ==========================================

def open_window(name):
    normal_action()

    for win in windows:
        if win["name"] == name:
            win["minimized"] = False
            windows.remove(win)
            windows.append(win)
            return

    win_w = W - 30
    win_h = min(420, H - 130)

    windows.append({
        "name": name,
        "x": 15,
        "y": max(45, int((TASKBAR_Y - win_h) / 2)),
        "w": win_w,
        "h": win_h,
        "minimized": False
    })


def close_window(win):
    if win in windows:
        windows.remove(win)


# ==========================================
# CALCULATOR
# ==========================================

def safe_calculate(expression):

    allowed = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def solve(node):

        if isinstance(node, ast.Expression):
            return solve(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError()

        if isinstance(node, ast.BinOp):
            op = type(node.op)

            if op not in allowed:
                raise ValueError()

            left = solve(node.left)
            right = solve(node.right)

            if op == ast.Pow and abs(right) > 10:
                raise ValueError()

            return allowed[op](left, right)

        if isinstance(node, ast.UnaryOp):
            op = type(node.op)

            if op not in allowed:
                raise ValueError()

            return allowed[op](solve(node.operand))

        raise ValueError()

    return solve(ast.parse(expression, mode="eval"))


# ==========================================
# APPLICATION CONTENT
# ==========================================

def draw_window_content(win):

    global buttons

    x = win["x"]
    y = win["y"]
    cy = y + 45
    name = win["name"]

    if name == "My Computer":

        draw_text("SYSTEM INFORMATION", x+15, cy, BLUE, TITLE)
        draw_text("Processor: Hermintel Burger i7", x+15, cy+45)
        draw_text("Graphics: Ahulk Burgeon", x+15, cy+75)
        draw_text("OS: German Hulk Edition", x+15, cy+105)
        draw_text("RAM: Burger RAM", x+15, cy+135)

    elif name == "Hermintel":

        draw_text("HERMINTEL BURGER i7", x+15, cy, BLUE, TITLE)
        draw_text("Performance monitor", x+15, cy+45)

        draw_text(
            "Current FPS: " + str(hermintel_fps),
            x+15, cy+90, GREEN, TITLE
        )

        draw_text(
            "Base FPS: " + str(hermintel_base),
            x+15, cy+125
        )

        draw_text("GPU: Ahulk Burgeon", x+15, cy+155)
        draw_text("GPU protection: 4 load points", x+15, cy+185)

        r = pygame.Rect(x+15, cy+235, 150, 40)
        draw_button(r, "STRESS TEST", (255, 180, 100))
        add_button(r, "stress", win)

    elif name == "Burger Clicker":

        draw_text("BURGER CLICKER", x+15, cy, BLUE, TITLE)

        draw_text(
            "Burgers: " + str(burger_score),
            x+15, cy+50, BLACK, BIG
        )

        r = pygame.Rect(x+65, cy+125, 280, 90)
        draw_button(r, "EAT BURGER", (230, 160, 70))
        add_button(r, "burger", win)

        draw_text(
            "Burger clicking is free!",
            x+30, cy+235, GREEN, SMALL
        )

    elif name == "Calculator":

        draw_text("CALCULATOR", x+15, cy, BLUE, TITLE)

        draw_text(
            calculator_text[-25:],
            x+15, cy+40, BLACK, TITLE
        )

        keys = [
            "7", "8", "9", "/",
            "4", "5", "6", "*",
            "1", "2", "3", "-",
            "0", ".", "=", "+"
        ]

        for i, key in enumerate(keys):
            bx = x+15+(i % 4)*55
            by = cy+95+(i // 4)*48

            r = pygame.Rect(bx, by, 48, 40)
            draw_button(r, key)
            add_button(r, "calc_"+key, win)

        r = pygame.Rect(x+15, cy+295, 100, 35)
        draw_button(r, "CLEAR")
        add_button(r, "calc_clear", win)

    elif name == "Internet":

        draw_text("BURGER INTERNET", x+15, cy, BLUE, TITLE)
        draw_text("Welcome to Burger Internet!", x+15, cy+55)
        draw_text("No internet connection detected.", x+15, cy+95)
        draw_text("ERROR 404: BURGER NOT FOUND", x+15, cy+145, RED)

    elif name == "Settings":

        draw_text("SETTINGS", x+15, cy, BLUE, TITLE)
        draw_text("Theme: Windows XP Burger Edition", x+15, cy+55)
        draw_text("Wallpaper settings", x+15, cy+90)

        r = pygame.Rect(x+15, cy+130, 180, 40)
        draw_button(r, "CHANGE WALLPAPER")
        add_button(r, "wallpaper", win)

    elif name == "Recycle Bin":

        draw_text("RECYCLE BIN", x+15, cy, BLUE, TITLE)
        draw_text("Recycle Bin is empty.", x+15, cy+55)

    elif name == "About":

        draw_text("GERMAN HULK EDITION", x+15, cy, BLUE, TITLE)
        draw_text("Burger OS v4.9", x+15, cy+55)
        draw_text("Powered by Hermintel Burger i7", x+15, cy+90)
        draw_text("Graphics by Ahulk Burgeon", x+15, cy+125)


# ==========================================
# DESKTOP DRAWING
# ==========================================

def draw_desktop():

    global buttons

    canvas.fill(desktop_color)
    buttons = []

    # Desktop icons
    for name, x, y in desktop_icons:

        icon = pygame.Rect(x+8, y, 35, 35)

        pygame.draw.rect(canvas, (150, 110, 40), icon)
        pygame.draw.rect(
            canvas,
            (235, 195, 85),
            icon.inflate(-7, -7)
        )

        draw_text(name, x, y+42, WHITE, SMALL)

    # Windows: later windows are drawn on top
    for win in windows:

        if win["minimized"]:
            continue

        x, y = win["x"], win["y"]
        w, h = win["w"], win["h"]

        pygame.draw.rect(canvas, (225, 225, 225), (x, y, w, h))
        pygame.draw.rect(canvas, BLUE, (x, y, w, 32))
        pygame.draw.rect(canvas, BLACK, (x, y, w, h), 2)

        draw_text(win["name"], x+10, y+8, WHITE)

        close_rect = pygame.Rect(x+w-30, y+4, 24, 24)
        draw_button(close_rect, "X", (220, 70, 70))
        add_button(close_rect, "close", win)

        draw_window_content(win)

    # Taskbar
    pygame.draw.rect(
        canvas,
        (30, 70, 150),
        (0, TASKBAR_Y, W, TASKBAR_H)
    )

    start_rect = pygame.Rect(0, TASKBAR_Y, 95, TASKBAR_H)
    draw_button(start_rect, "START", (50, 150, 60))
    add_button(start_rect, "toggle_start")

    if hermintel_fps < 30:
        fps_color = RED
    elif hermintel_fps < 45:
        fps_color = YELLOW
    else:
        fps_color = GREEN

    fps_rect = pygame.Rect(W-155, TASKBAR_Y+5, 150, 32)

    pygame.draw.rect(canvas, (20, 45, 100), fps_rect)

    draw_text(
        "HERMINTEL: " + str(hermintel_fps) + " FPS",
        fps_rect.x+7,
        fps_rect.y+9,
        fps_color,
        SMALL
    )

    # Start menu
    if start_menu:

        menu_h = 275
        menu = pygame.Rect(0, TASKBAR_Y-menu_h, 250, menu_h)

        pygame.draw.rect(canvas, (215, 225, 240), menu)
        pygame.draw.rect(canvas, BLUE, menu, 3)

        draw_text("GERMAN HULK MENU", 12, menu.y+12, BLUE, TITLE)

        items = [
            "My Computer",
            "Burger Clicker",
            "Calculator",
            "Internet",
            "Settings",
            "Hermintel",
            "About",
            "Recycle Bin"
        ]

        for i, item in enumerate(items):

            r = pygame.Rect(10, menu.y+48+i*27, 225, 24)
            draw_button(r, item, (235, 238, 245))
            add_button(r, "start_"+item)


# ==========================================
# BUTTON ACTIONS
# ==========================================

def handle_button(action, win=None):

    global burger_score
    global calculator_text
    global start_menu
    global desktop_color

    if action == "toggle_start":

        start_menu = not start_menu
        normal_action()
        return

    if action == "close":

        if win is not None:
            close_window(win)

        return

    if action == "burger":

        burger_score += 1
        return

    if action.startswith("calc_"):

        key = action[5:]

        if key == "clear":
            calculator_text = ""

        elif key == "=":

            try:
                calculator_text = str(
                    safe_calculate(calculator_text)
                )
            except Exception:
                calculator_text = "ERROR"

        else:

            if len(calculator_text) < 60:
                calculator_text += key

        return

    if action == "wallpaper":

        desktop_color = random.choice([
            (60, 120, 190),
            (20, 100, 130),
            (80, 90, 150),
            (30, 130, 100)
        ])

        return

    if action == "stress":

        register_load(12)
        return

    if action.startswith("start_"):

        open_window(action[6:])
        start_menu = False
        return


# ==========================================
# INPUT
# ==========================================

def handle_click(pos):

    global start_menu

    # 1. Check visible buttons from front to back.
    for item in reversed(buttons):

        if item["rect"].collidepoint(pos):
            handle_button(item["action"], item["window"])
            return

    # 2. Start menu background blocks clicks behind it.
    if start_menu:

        menu_h = 275
        menu = pygame.Rect(
            0,
            TASKBAR_Y-menu_h,
            250,
            menu_h
        )

        if menu.collidepoint(pos):
            return

        # Clicking outside the menu closes it.
        start_menu = False
        return

    # 3. Window backgrounds block desktop icons.
    # Check topmost window first.
    for win in reversed(windows):

        if win["minimized"]:
            continue

        window_rect = pygame.Rect(
            win["x"],
            win["y"],
            win["w"],
            win["h"]
        )

        if window_rect.collidepoint(pos):

            # Bring clicked window to the front.
            windows.remove(win)
            windows.append(win)

            # IMPORTANT:
            # Do not continue to desktop icon detection.
            return

    # 4. Desktop icons are clickable only if not covered.
    for name, ix, iy in desktop_icons:

        icon_rect = pygame.Rect(ix, iy, 100, 85)

        if icon_rect.collidepoint(pos):
            open_window(name)
            return


def process_input(pos, source):

    global last_input_source
    global last_input_time
    global last_input_pos

    now = time.perf_counter()

    if (
        source != last_input_source
        and now-last_input_time < 0.22
    ):

        dx = abs(pos[0]-last_input_pos[0])
        dy = abs(pos[1]-last_input_pos[1])

        if dx < 30 and dy < 30:
            return

    last_input_source = source
    last_input_time = now
    last_input_pos = pos

    handle_click(pos)


# ==========================================
# MAIN LOOP
# ==========================================

running = True
last_render = 0.0

while running:

    update_performance()

    target_fps = max(1, hermintel_fps)
    frame_period = 1.0 / target_fps

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:

            process_input(
                to_logical(event.pos),
                "mouse"
            )

        elif event.type == pygame.FINGERDOWN:

            pos = (
                int(event.x * W),
                int(event.y * H)
            )

            process_input(pos, "finger")

    now = time.perf_counter()

    if now-last_render >= frame_period:

        draw_desktop()

        scaled = pygame.transform.smoothscale(
            canvas,
            (SW, SH)
        )

        SCREEN.blit(scaled, (0, 0))
        pygame.display.flip()

        last_render = now

    clock.tick(0)

pygame.quit()
