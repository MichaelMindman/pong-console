# pong_pygame.py

import sys
import pygame
from model import GameState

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


def cell_to_px(cx, cy):
    """Convert model cell coords to pixel coords."""
    return int(cx * CELL), int(cy * CELL)


# --- Controls: Data Transfer Object for one input poll ---
class Controls:
    def __init__(self, left_dir=0, right_dir=0, quit=False):
        self.left_dir = left_dir
        self.right_dir = right_dir
        self.quit = quit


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
        return c


# --- Renderer: state -> screen ---
def draw_scene(screen, state):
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


def main():
    pygame.init()
    screen = pygame.display.set_mode((PIX_W, PIX_H))
    pygame.display.set_caption("Pong (pygame) - Phase 1")
    clock = pygame.time.Clock()

    state = GameState(WIDTH, HEIGHT)
    input_ = Input()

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

        # 2. Update
        state.left.dir = c.left_dir
        state.right.dir = c.right_dir
        state.update(dt)
        state.event.clear()

        # 3. Draw
        draw_scene(screen, state)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
