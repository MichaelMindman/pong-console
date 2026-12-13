# pong_pygame.py

import sys
import pygame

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

# Paddle
PADDLE_H = 5
PADDLE_OFFSET = 2


def cell_to_px(cx, cy):
    """Convert model cell coords to pixel coords."""
    return int(cx * CELL), int(cy * CELL)


def main():
    pygame.init()
    screen = pygame.display.set_mode((PIX_W, PIX_H))
    pygame.display.set_caption("Pong (pygame) - Phase 1")
    clock = pygame.time.Clock()

    # Paddle position (model, units, static)
    left_x = PADDLE_OFFSET
    left_y = HEIGHT / 2 - PADDLE_H / 2
    right_x = WIDTH - 1 - PADDLE_OFFSET
    right_y = HEIGHT / 2 - PADDLE_H / 2

    running = True

    while running:
        # 1. Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # 2. Update

        # 3. Draw
        screen.fill(BG)

        # Border (outline, 2px)
        pygame.draw.rect(screen, GREEN, (0, 0, PIX_W, PIX_H), width=2)

        # Center Line (dashed)
        cx_px = PIX_W // 2
        for y_px in range(CELL, PIX_H - CELL, CELL * 2):
            pygame.draw.line(screen, GRAY, (cx_px, y_px), (cx_px, y_px + CELL))

        # Left paddle (blue)
        lx, ly = cell_to_px(left_x, left_y)
        pygame.draw.rect(screen, BLUE, (lx, ly, CELL, PADDLE_H * CELL))

        # Right paddle (red)
        rx, ry = cell_to_px(right_x, right_y)
        pygame.draw.rect(screen, RED, (rx, ry, CELL, PADDLE_H * CELL))

        # 4. Tick
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
