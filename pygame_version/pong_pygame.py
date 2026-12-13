# pong_pygame.py

import os
import sys
import pygame
from model import GameState, AIController, AI_SPEED, PADDLE_SPEED


# -- Config ---
CELL = 20  # 1 model cell = 20 px
WIDTH, HEIGHT = 40, 28  # cells (model units)
PIX_W, PIX_H = WIDTH * CELL, HEIGHT * CELL

# Color
BG = (20, 20, 40)
GREEN = (0, 200, 0)
GRAY = (100, 100, 100)
BLUE = (80, 120, 255)
RED = (255, 80, 80)
YELLOW = (255, 220, 80)
WHITE = (230, 230, 230)

# Path
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")


# === Sound: pygame.mixer ===
class Sound:
    """Play .wav SFX: via pygame.mixer."""

    def __init__(self, enabled=True):
        self.enabled = enabled  # Enable: True/False
        self.sounds = {}

        files = {
            "paddle_hit": "Paddle_ball.wav",
            "wall_hit": "Bounce_ball.wav",
            "goal": "Goal.wav",
            "finish": "Finish_game.wav",
            "win_left": "Left_win.wav",
            "win_right": "Right_win.wav",
            "pause": "Pause_on_off.wav",
            "ai_on": "AI_on.wav",
            "ai_off": "AI_off.wav",
        }

        for event, filename in files.items():
            path = os.path.join(SOUNDS_DIR, filename)
            if os.path.exists(path):
                try:
                    self.sounds[event] = pygame.mixer.Sound(path)
                except pygame.error:
                    pass  # mixer not available

    def play(self, event):
        # Check windows platform
        if not self.enabled:
            return
        snd = self.sounds.get(event)
        if snd is not None:
            snd.play()


def cell_to_px(cx, cy):
    """Convert model cell coords to pixel coords."""
    return int(cx * CELL), int(cy * CELL)


# --- Controls: Data Transfer Object for one input poll ---
class Controls:
    def __init__(
        self,
        left_dir=0,
        right_dir=0,
        quit=False,
        pause=False,
        restart=False,
        toggle_ai=False,
    ):
        self.left_dir = left_dir
        self.right_dir = right_dir
        self.quit = quit
        self.pause = pause
        self.restart = restart
        self.toggle_ai = toggle_ai


# --- Input: pygame keyboard ---
class Input:
    def poll(self, events):
        c = Controls()

        # Held keys -> direction
        keys = pygame.key.get_pressed()
        left = 0
        if keys[pygame.K_w]:
            left -= 1
        if keys[pygame.K_s]:
            left += 1
        c.left_dir = left

        right = 0
        if keys[pygame.K_UP]:
            right -= 1
        if keys[pygame.K_DOWN]:
            right += 1
        c.right_dir = right

        # Single presses (KEYDOWN = edge)
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    c.quit = True
                elif event.key == pygame.K_p:
                    c.pause = True
                elif event.key == pygame.K_r:
                    c.restart = True
                elif event.key == pygame.K_a:
                    c.toggle_ai = True

        return c


# --- Renderer: state -> screen ---
def draw_scene(screen, state, font_hud, font_big):
    screen.fill(BG)

    # Border (outline, 2px)
    pygame.draw.rect(screen, GREEN, (0, 0, PIX_W, PIX_H), width=12)

    # Center Line (dashed)
    cx_px = PIX_W // 2
    for y_px in range(CELL, PIX_H - CELL, CELL * 2):
        pygame.draw.line(screen, GRAY, (cx_px, y_px), (cx_px, y_px + CELL))

    # Paddles (from model)
    for paddle, color in ((state.left, BLUE), (state.right, RED)):
        px, py = cell_to_px(paddle.x, paddle.y)
        pygame.draw.rect(screen, color, (px, py, CELL, paddle.h * CELL))

    # Ball (from model)
    bx, by = cell_to_px(state.ball.x, state.ball.y)
    pygame.draw.circle(screen, YELLOW, (bx, by), CELL // 2)

    # HUD score
    score_text = f"{state.score['left']} : {state.score['right']}"
    score_surf = font_hud.render(score_text, True, WHITE)
    score_rect = score_surf.get_rect(midtop=(PIX_W // 2, CELL + 4))
    screen.blit(score_surf, score_rect)

    # PAUSE overlay
    if state.paused and not state.game_over:
        pause_surf = font_big.render("PAUSED", True, YELLOW)
        pause_rect = pause_surf.get_rect(center=(PIX_W // 2, PIX_H // 2))
        screen.blit(pause_surf, pause_rect)

    # GAME OVER overlay
    if state.game_over:
        winner = "LEFT" if state.score["left"] > state.score["right"] else "RIGHT"
        win_color = BLUE if winner == "LEFT" else RED
        over_surf = font_big.render(f"GAME OVER - {winner} wins!", True, win_color)
        over_rect = over_surf.get_rect(center=(PIX_W // 2, PIX_H // 2 - 20))
        screen.blit(over_surf, over_rect)

        hint_surf = font_hud.render("[R] restart   [Q] quit", True, WHITE)
        hint_rect = hint_surf.get_rect(center=(PIX_W // 2, PIX_H // 2 + 30))
        screen.blit(hint_surf, hint_rect)

    # AI indicator
    ai_text = f"AI:{'ON' if state.ai_enabled else 'OFF'}"
    ai_surf = font_hud.render(ai_text, True, GRAY)
    ai_rect = ai_surf.get_rect(topright=(PIX_W - CELL - 6, CELL + 4))
    screen.blit(ai_surf, ai_rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode((PIX_W, PIX_H))
    pygame.display.set_caption("Pong (pygame) - Phase 4")
    clock = pygame.time.Clock()

    font_hud = pygame.font.Font(None, 28)
    font_big = pygame.font.Font(None, 56)

    state = GameState(WIDTH, HEIGHT)
    input_ = Input()
    ai = AIController(state.right)
    sound = Sound()

    running = True

    while running:
        # dt for this frame; capped at 50 ms to avoid teleport after lag
        dt = min(clock.tick(60) / 1200.0, 0.05)

        # 1. Events
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False

        # 2 Input -> Controls
        c = input_.poll(events)
        if c.quit:
            running = False

        # Toggle AI
        if c.toggle_ai:
            state.ai_enabled = not state.ai_enabled
            state.right.speed = AI_SPEED if state.ai_enabled else PADDLE_SPEED
            state.event.append("ai_on" if state.ai_enabled else "ai_off")

        if c.pause and not state.game_over:
            state.paused = not state.paused
            state.event.append("pause")

        # Restart
        if c.restart and state.game_over:
            state.reset()

        # 3. Paddle direction
        if not state.paused and not state.game_over:
            state.left.dir = c.left_dir

            if state.ai_enabled:
                ai.decide(state)
            else:
                state.right.dir = c.right_dir
        else:
            state.left.dir = 0
            state.right.dir = 0

        # 4. Update
        state.update(dt)
        for ev in state.event:
            sound.play(ev)
        state.event.clear()

        # 3. Draw
        draw_scene(screen, state, font_hud, font_big)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
