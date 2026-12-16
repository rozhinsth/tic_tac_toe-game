import os
import math
import random
import pygame

# باز شدن پنجره بازی وسط مانیتور
os.environ['SDL_VIDEO_CENTERED'] = '1'

pygame.init()

W, H = 500, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Tic Tac Toe")
clock = pygame.time.Clock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# -------------------------
# Colors
# -------------------------

WHITE = (255, 255, 255)

BG_TOP = (247, 245, 252)
BG_BOTTOM = (232, 240, 247)

CARD = (255, 255, 255)
CARD_BORDER = (228, 223, 238)
SHADOW = (226, 221, 236)

GRID = (198, 190, 216)

TEXT_DARK = (74, 69, 89)
TEXT_MUTED = (126, 119, 148)

# X colors
X_COLOR = (235, 110, 120)
X_SOFT = (252, 233, 234)
X_DARK = (198, 84, 96)
HOVER_X = (251, 231, 231)

# O colors
O_COLOR = (90, 184, 190)
O_SOFT = (229, 245, 244)
O_DARK = (60, 146, 153)
HOVER_O = (226, 243, 242)

DRAW_SOFT = (237, 235, 243)
GOLD = (242, 196, 116)
LAVENDER = (174, 151, 197)

QUIT_BTN = (226, 126, 126)
QUIT_BTN_HOVER = (235, 148, 148)

PLAY_BTN = (121, 186, 153)
PLAY_BTN_HOVER = (143, 203, 171)

RESTART_BG = (233, 228, 244)
RESTART_HOVER = (220, 212, 238)
RESTART_ICON = (112, 101, 138)

MODAL_OVERLAY = (25, 22, 35)
MODAL_BG = (255, 255, 255)

YES_BTN = (235, 110, 120)
YES_HOVER = (241, 138, 146)

NO_BTN = (181, 173, 196)
NO_HOVER = (198, 191, 212)

# -------------------------
# Game constants
# -------------------------

PLAYING = 0
GAME_OVER = 1

BOARD_RECT = pygame.Rect(100, 100, 300, 300)
BOARD_CARD = pygame.Rect(75, 90, 350, 350)

WIN_LINES = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],
    [0, 3, 6], [1, 4, 7], [2, 5, 8],
    [0, 4, 8], [2, 4, 6]
]

QUIT_RECT = pygame.Rect(100, 510, 150, 46)
PLAY_RECT = pygame.Rect(300, 510, 150, 46)

RESTART_CENTER = (455, 32)
RESTART_RADIUS = 20

MODAL_RECT = pygame.Rect(90, 205, 320, 190)
YES_RECT = pygame.Rect(110, 325, 130, 44)
NO_RECT = pygame.Rect(260, 325, 130, 44)

# -------------------------
# Game state
# -------------------------

cells = [''] * 9
mark_time = [0] * 9

player = 'x'
state = PLAYING

winner = None
win_combo = None
end_time = 0

# Scores: X, Draw, O
scores = [0, 0, 0]
score_time = [-1000, -1000, -1000]

confirm_restart = False
confirm_start = 0

confetti = []

# -------------------------
# Font loader
# -------------------------

def load_font(size, bold=False):
    candidates = [
        os.path.join(BASE_DIR, 'fonts', 'Baloo2-SemiBold.ttf'),
        os.path.join(BASE_DIR, 'fonts', 'Baloo2-Bold.ttf'),
        os.path.join(BASE_DIR, 'fonts', 'Baloo2-VariableFont_wght.ttf'),
        os.path.join(BASE_DIR, 'Baloo2-SemiBold.ttf'),
        os.path.join(BASE_DIR, 'Baloo2-Bold.ttf'),
    ]

    for path in candidates:
        if os.path.exists(path):
            font = pygame.font.Font(path, size)
            if bold:
                font.set_bold(True)
            return font

    # اگر فایل فونت پیدا نشد، از فونت سیستم استفاده می‌شود
    return pygame.font.SysFont(
        'baloo2,arialroundedmtbold,segoeui,tahoma',
        size,
        bold=bold
    )


title_font = load_font(36, True)
score_font = load_font(20, True)
small_font = load_font(21)
status_font = load_font(27, True)
button_font = load_font(21, True)
modal_title_font = load_font(30, True)
modal_text_font = load_font(19)

# -------------------------
# Helper functions
# -------------------------

def make_bg():
    bg = pygame.Surface((W, H))

    for y in range(H):
        t = y / (H - 1)

        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)

        pygame.draw.line(bg, (r, g, b), (0, y), (W, y))

    return bg


bg_surface = make_bg()


def ease_out(t):
    return 1 - (1 - t) ** 3


def cell_center(idx):
    row = idx // 3
    col = idx % 3
    return 150 + col * 100, 150 + row * 100


def draw_text_center(text, font, color, center):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=center)
    screen.blit(surf, rect)


def draw_button(rect, text, font, base_color, hover_color, mouse_pos):
    color = hover_color if rect.collidepoint(mouse_pos) else base_color

    pygame.draw.rect(screen, SHADOW, rect.move(0, 4), border_radius=18)
    pygame.draw.rect(screen, color, rect, border_radius=16)

    draw_text_center(text, font, WHITE, rect.center)


def draw_soft_glow(center, radius, color, alpha=40):
    if radius <= 0:
        return

    size = radius * 2 + 4
    glow = pygame.Surface((size, size), pygame.SRCALPHA)

    pygame.draw.circle(
        glow,
        (*color, alpha),
        (radius + 2, radius + 2),
        radius
    )

    screen.blit(
        glow,
        (center[0] - radius - 2,
         center[1] - radius - 2)
    )


def spawn_confetti():
    global confetti

    confetti = []
    colors = [X_COLOR, O_COLOR, GOLD, LAVENDER, WHITE]

    for _ in range(90):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(130, 380)

        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed - 200

        confetti.append([
            random.uniform(180, 320),
            random.uniform(180, 320),
            vx,
            vy,
            random.uniform(3, 7),
            random.choice(colors)
        ])


def reset_game(full_reset):
    global cells, mark_time, player, state
    global winner, win_combo, end_time
    global confetti, confirm_restart
    global scores, score_time

    cells = [''] * 9
    mark_time = [0] * 9

    player = 'x'
    state = PLAYING

    winner = None
    win_combo = None
    end_time = 0

    confetti = []
    confirm_restart = False

    if full_reset:
        scores = [0, 0, 0]
        score_time = [-1000, -1000, -1000]


def draw_scoreboard(now):
    chips = [
        (pygame.Rect(55, 54, 120, 30), f"X {scores[0]}", X_SOFT, X_DARK, 0),
        (pygame.Rect(190, 54, 120, 30), f"Draw {scores[1]}", DRAW_SOFT, TEXT_MUTED, 1),
        (pygame.Rect(325, 54, 120, 30), f"O {scores[2]}", O_SOFT, O_DARK, 2),
    ]

    for rect, text, bg, fg, idx in chips:
        pygame.draw.rect(screen, bg, rect, border_radius=15)

        if now - score_time[idx] < 300:
            border_color = X_COLOR if idx == 0 else (GOLD if idx == 1 else O_COLOR)
            pygame.draw.rect(screen, border_color, rect, 2, border_radius=15)

        draw_text_center(text, score_font, fg, rect.center)


def draw_restart_icon(mouse_pos):
    mx, my = mouse_pos

    hover = math.hypot(
        mx - RESTART_CENTER[0],
        my - RESTART_CENTER[1]
    ) <= RESTART_RADIUS + 2

    bg = RESTART_HOVER if hover else RESTART_BG

    pygame.draw.circle(screen, bg, RESTART_CENTER, RESTART_RADIUS)
    pygame.draw.circle(screen, CARD_BORDER, RESTART_CENTER, RESTART_RADIUS, 2)

    arc_rect = pygame.Rect(0, 0, 22, 22)
    arc_rect.center = RESTART_CENTER

    start_angle = math.radians(40)
    end_angle = math.radians(320)

    pygame.draw.arc(
        screen,
        RESTART_ICON,
        arc_rect,
        start_angle,
        end_angle,
        4
    )

    # سر فلش آیکون ری‌استارت
    angle = math.radians(40)
    px = RESTART_CENTER[0] + 11 * math.cos(angle)
    py = RESTART_CENTER[1] - 11 * math.sin(angle)

    arrow = [
        (px + 6, py + 1),
        (px - 3, py - 5),
        (px - 2, py + 6)
    ]

    pygame.draw.polygon(screen, RESTART_ICON, arrow)


def draw_marks(now):
    for i, mark in enumerate(cells):
        if not mark:
            continue

        cx, cy = cell_center(i)

        age = now - mark_time[i] if mark_time[i] else 1000
        t = min(age / 180.0, 1.0)
        scale = ease_out(t)

        if scale <= 0.01:
            continue

        if mark == 'o':
            radius = max(1, int(29 * scale))
            width = max(2, int(7 * scale))

            draw_soft_glow((cx, cy), radius + 11, O_COLOR, 35)
            pygame.draw.circle(screen, O_COLOR, (cx, cy), radius, width)

        else:
            length = max(1, int(25 * scale))
            width = max(2, int(7 * scale))

            draw_soft_glow((cx, cy), int(32 * scale) + 6, X_COLOR, 30)

            pygame.draw.line(
                screen,
                X_COLOR,
                (cx - length, cy - length),
                (cx + length, cy + length),
                width
            )

            pygame.draw.line(
                screen,
                X_COLOR,
                (cx + length, cy - length),
                (cx - length, cy + length),
                width
            )


def draw_win_line(now):
    if state != GAME_OVER or not win_combo or not winner:
        return

    progress = min((now - end_time) / 250.0, 1.0)

    if progress <= 0:
        return

    start = cell_center(win_combo[0])
    end = cell_center(win_combo[2])

    current = (
        int(start[0] + (end[0] - start[0]) * progress),
        int(start[1] + (end[1] - start[1]) * progress)
    )

    color = X_COLOR if winner == 'x' else O_COLOR

    overlay = pygame.Surface((W, H), pygame.SRCALPHA)

    pygame.draw.line(overlay, (*color, 65), start, current, 18)
    pygame.draw.circle(overlay, (*color, 65), start, 9)
    pygame.draw.circle(overlay, (*color, 65), current, 9)

    screen.blit(overlay, (0, 0))

    pygame.draw.line(screen, color, start, current, 9)
    pygame.draw.circle(screen, color, start, 4)
    pygame.draw.circle(screen, color, current, 4)


def draw_status(now):
    if state == PLAYING:
        label = small_font.render("Current turn:", True, TEXT_MUTED)
        symbol = status_font.render(
            player.upper(),
            True,
            X_COLOR if player == 'x' else O_COLOR
        )

        total_width = label.get_width() + symbol.get_width() + 10
        x = (W - total_width) // 2

        screen.blit(label, (x, 452))
        screen.blit(symbol, (x + label.get_width() + 10, 449))

    else:
        if winner:
            msg = f"{winner.upper()} Wins!"
            color = X_COLOR if winner == 'x' else O_COLOR
        else:
            msg = "It's a Draw!"
            color = TEXT_MUTED

        draw_text_center(msg, status_font, color, (W // 2, 458))


def draw_modal(mouse_pos):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((*MODAL_OVERLAY, 135))
    screen.blit(overlay, (0, 0))

    pygame.draw.rect(screen, SHADOW, MODAL_RECT.move(0, 7), border_radius=24)
    pygame.draw.rect(screen, MODAL_BG, MODAL_RECT, border_radius=22)
    pygame.draw.rect(screen, CARD_BORDER, MODAL_RECT, 2, border_radius=22)

    draw_text_center(
        "Restart?",
        modal_title_font,
        TEXT_DARK,
        (W // 2, MODAL_RECT.top + 45)
    )

    draw_text_center(
        "Start from the beginning?",
        modal_text_font,
        TEXT_MUTED,
        (W // 2, MODAL_RECT.top + 85)
    )

    draw_button(
        YES_RECT,
        "Yes",
        button_font,
        YES_BTN,
        YES_HOVER,
        mouse_pos
    )

    draw_button(
        NO_RECT,
        "No",
        button_font,
        NO_BTN,
        NO_HOVER,
        mouse_pos
    )


# -------------------------
# Main game loop
# -------------------------

running = True

while running:
    dt = min(clock.tick(60) / 1000.0, 0.05)
    now = pygame.time.get_ticks()
    mouse_pos = pygame.mouse.get_pos()

    # بسته شدن خودکار مودال بعد از چند ثانیه
    if confirm_restart and now - confirm_start > 4000:
        confirm_restart = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and confirm_restart:
                confirm_restart = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            x, y = event.pos

            # اگر مودال ری‌استارت باز باشد
            if confirm_restart:
                if YES_RECT.collidepoint(x, y):
                    reset_game(True)

                elif NO_RECT.collidepoint(x, y):
                    confirm_restart = False

                elif not MODAL_RECT.collidepoint(x, y):
                    confirm_restart = False

            else:
                # کلیک روی آیکون ری‌استارت
                if math.hypot(
                    x - RESTART_CENTER[0],
                    y - RESTART_CENTER[1]
                ) <= RESTART_RADIUS + 2:

                    confirm_restart = True
                    confirm_start = now

                # کلیک روی خانه‌های بازی
                elif state == PLAYING and BOARD_RECT.collidepoint(x, y):
                    col = (x - 100) // 100
                    row = (y - 100) // 100

                    if 0 <= row < 3 and 0 <= col < 3:
                        idx = row * 3 + col

                        if cells[idx] == '':
                            cells[idx] = player
                            mark_time[idx] = now

                            won = False

                            for line in WIN_LINES:
                                if cells[line[0]] == cells[line[1]] == cells[line[2]] != '':
                                    state = GAME_OVER
                                    winner = player
                                    win_combo = line
                                    end_time = now

                                    score_idx = 0 if player == 'x' else 2
                                    scores[score_idx] += 1
                                    score_time[score_idx] = now

                                    spawn_confetti()

                                    won = True
                                    break

                            if not won and '' not in cells:
                                state = GAME_OVER
                                winner = None
                                win_combo = None
                                end_time = now

                                scores[1] += 1
                                score_time[1] = now

                            if state == PLAYING:
                                player = 'o' if player == 'x' else 'x'

                # دکمه‌های بعد از پایان بازی
                elif state == GAME_OVER and now - end_time > 1000:
                    if QUIT_RECT.collidepoint(x, y):
                        running = False

                    elif PLAY_RECT.collidepoint(x, y):
                        # بازی دوباره؛ امتیازها حفظ می‌شوند
                        reset_game(False)

    # آپدیت کانفتی
    if confetti and state == GAME_OVER and winner:
        if now - end_time < 2500:
            for p in confetti[:]:
                p[0] += p[2] * dt
                p[1] += p[3] * dt
                p[3] += 480 * dt
                p[2] *= 0.985

                if p[1] > H + 30:
                    confetti.remove(p)
        else:
            confetti.clear()

    # -------------------------
    # Drawing
    # -------------------------

    screen.blit(bg_surface, (0, 0))

    # Title
    draw_text_center(
        "TIC TAC TOE",
        title_font,
        TEXT_DARK,
        (W // 2, 25)
    )

    # Scoreboard and restart icon
    draw_scoreboard(now)
    draw_restart_icon(mouse_pos)

    # Board card
    pygame.draw.rect(screen, SHADOW, BOARD_CARD.move(0, 7), border_radius=26)
    pygame.draw.rect(screen, CARD, BOARD_CARD, border_radius=24)
    pygame.draw.rect(screen, CARD_BORDER, BOARD_CARD, 2, border_radius=24)

    # Hover effect
    if state == PLAYING and not confirm_restart and BOARD_RECT.collidepoint(mouse_pos):
        row = (mouse_pos[1] - 100) // 100
        col = (mouse_pos[0] - 100) // 100

        if 0 <= row < 3 and 0 <= col < 3:
            idx = row * 3 + col

            if cells[idx] == '':
                hx = 100 + col * 100
                hy = 100 + row * 100

                hover_color = HOVER_X if player == 'x' else HOVER_O

                pygame.draw.rect(
                    screen,
                    hover_color,
                    (hx + 8, hy + 8, 84, 84),
                    border_radius=15
                )

    # Grid lines
    pygame.draw.rect(screen, GRID, (197, 106, 6, 288), border_radius=3)
    pygame.draw.rect(screen, GRID, (297, 106, 6, 288), border_radius=3)
    pygame.draw.rect(screen, GRID, (106, 197, 288, 6), border_radius=3)
    pygame.draw.rect(screen, GRID, (106, 297, 288, 6), border_radius=3)

    # Marks, win line, confetti
    draw_marks(now)
    draw_win_line(now)

    for p in confetti:
        pygame.draw.circle(
            screen,
            p[5],
            (int(p[0]), int(p[1])),
            int(p[4])
        )

    # Status / winner message
    draw_status(now)

    # End game buttons
    if state == GAME_OVER and now - end_time > 1000 and not confirm_restart:
        draw_button(
            QUIT_RECT,
            "Quit",
            button_font,
            QUIT_BTN,
            QUIT_BTN_HOVER,
            mouse_pos
        )

        draw_button(
            PLAY_RECT,
            "Play Again",
            button_font,
            PLAY_BTN,
            PLAY_BTN_HOVER,
            mouse_pos
        )

    # Restart confirmation modal
    if confirm_restart:
        draw_modal(mouse_pos)

    pygame.display.flip()

pygame.quit()