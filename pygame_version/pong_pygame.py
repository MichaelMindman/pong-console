# pong_pygame.py

import sys
import pygame

# -- Config ---
CELL = 20  # 1 model cell = 20 px
WIDTH, HEIGHT = 40, 28  # cells (model units)
PIX_W, PIX_H = WIDTH * CELL, HEIGHT * CELL


def main():
    pygame.init()
    screen = pygame.display.set_mode((PIX_W, PIX_H))
    pygame.display.set_caption("Pong (pygame) - Phase 0")
    clock = pygame.time.Clock()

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
        screen.fill((20, 20, 40))
        pygame.display.flip()

        # 4. Tick
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
