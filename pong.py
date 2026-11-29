# pong_3

import sys
import time
import math
import random


# --- Config ---
WIDTH = 50  # Width of game display
HEIGHT = 28  # Height of game display
TICK_RATE = 25  # Ticks per second
DT = 1.0 / TICK_RATE  # Frequency rate
BALL_START_SPEED = 28.0  # cells per second

CH_BORDER = "#"
CH_CENTER = ":"
CH_BALL = "0"


# === Terminal interaction: to output images ===
class Terminal:
    """
    Docstring for Terminal
    This class facillital interaction between
    the game manager and terminal (bash)
    """

    # Constant - attribute of class Terminal
    HIDE = "\x1b[?25l"  # Hide curcor
    SHOW = "\x1b[?25h"  # Show cursor
    HOME = "\x1b[H"  # Curcor ay (1, 1)
    CLEAR = "\x1b[2J\x1b[H"  # clear terminal

    def __init__(self):
        # Addition support windows platform
        if sys.platform == "win32":
            import os

            os.system("")

    # Output in console
    def write(self, s):
        sys.stdout.write(s)
        sys.stdout.flush()
        # time.sleep(1)

    # Initialization work state of terminal
    def setup(self):
        self.write(self.HIDE + self.CLEAR)

    # Finaly: process befor game over
    def teardown(self):
        self.write(self.SHOW + "\n")

    # Draw one frame
    def draw(self, frame):
        self.write(self.HOME + frame)


# === Ball: positon and velocity ===
class Ball:
    def __init__(self, fw, fh):
        self.fw = fw
        self.fh = fh
        self.x = fw / 2
        self.y = fh / 2
        self.vx = 0.0
        self.vy = 0.0
        self.speed = BALL_START_SPEED

    # Reset method
    def reset(self, serve_to):
        # server_to -1 left, +1 right, 0 random
        self.x = self.fw / 2
        self.y = self.fh / 2
        self.speed = BALL_START_SPEED
        if serve_to == 0:
            serve_to = random.choice([-1, 1])
        angle = random.uniform(-math.pi / 6, math.pi / 6)  # ±30°
        # print(f"serve_to={serve_to}, angle_deg={math.degrees(angle):.1f}")
        self.vx = serve_to * self.speed * math.cos(angle)
        self.vy = self.speed * math.sin(angle)
        # print("vx:", self.vx, "vy:", self.vy)

    # Method for update coordinate
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt


# === GameState: ball + rules (walls only for now) ==
class GameState:
    def __init__(self, w, h):
        self.width = w
        self.height = h
        self.ball = Ball(w, h)  # creat ball
        self.running = True  # flag run
        self.ball.reset(0)  # start position

    # Update ball and interact with walls
    def update(self, dt):
        self.ball.update(dt)
        self._resolve_walls()

    # Interation ball and walls
    def _resolve_walls(self):
        # center if char 'o': y - 0.5, y + 0.5.
        r = 0.5  # ball (o) radius (cell)

        # High wall
        # Up frame is coordinat: 0
        # Playing field is coordinate: 1
        if self.ball.y - r <= 1.0:
            print(f"HIT TOP y={self.ball.y:.2f} vy={self.ball.vy:.2f}")
            self.ball.y = 1.0 + r  # push the ball away from the boundaty
            self.ball.vy = abs(self.ball.vy)  # speed reverse

        # Low wall
        if self.ball.y + r >= self.height - 2:
            print(f"HIT BOTTOM y={self.ball.y:.2f} vy={self.ball.vy:.2f}")
            self.ball.y = self.height - 2 - r  # push the ball away from the boundaty
            self.ball.vy = -abs(self.ball.vy)  # speed reverse


# === Rendering images to frame ===
class Renderer:
    """
    Docstring for Renderer
    Class Renderer for draw image
    """

    def __init__(self, w, h):
        self.w = w
        self.h = h

    # Rendering image
    def render(self, state):
        # Frame matrix W x H
        g = [[" "] * self.w for _ in range(self.h)]

        # Horizontal boundary
        for x in range(self.w):
            g[0][x] = CH_BORDER
            g[self.h - 1][x] = CH_BORDER

        # Vertical boundary
        for y in range(self.h):
            g[y][0] = CH_BORDER
            g[y][self.w - 1] = CH_BORDER

        # Central line
        cx = self.w // 2
        for y in range(1, self.h - 1, 2):
            g[y][cx] = CH_CENTER

        # Ball
        bx = int(round(state.ball.x))
        by = int(round(state.ball.y))

        # Check: is ball in game zome (frame)?
        if 1 <= by < self.h - 1 and 1 <= bx < self.w - 1:
            g[by][bx] = CH_BALL

        return "\n".join("".join(row) for row in g)


# === Manager gameplay ===
class Game:
    """
    Docstring for Game
    Class Game is manager for game processing.
    It basic structure and logic gameplay.
    """

    def __init__(self, w, h):
        self.terminal = Terminal()  # Instance of Terminal
        self.renderer = Renderer(w, h)  # Instance of Remderer
        self.state = GameState(w, h)  # Instance of GameState

    # Main streaming:
    def run(self):
        self.terminal.setup()
        try:
            while self.state.running:
                self.state.update(DT)
                frame = self.renderer.render(self.state)
                self.terminal.draw(frame)

                time.sleep(DT)
        except KeyboardInterrupt:
            pass
        finally:
            self.terminal.teardown()


def main():
    Game(WIDTH, HEIGHT).run()


if __name__ == "__main__":
    main()
