# pong_3

import sys
import time
import math
import random
import ctypes


# --- Config ---
WIDTH = 50  # Width of game display
HEIGHT = 28  # Height of game display
TICK_RATE = 25  # Ticks per second
DT = 1.0 / TICK_RATE  # Frequency rate
BALL_START_SPEED = 28.0  # cells per second

PADDLE_SPEED = 22.0  # Racket speed
PADDLE_H = 5  # Length of racket
PADDLE_OFFSET = 2  # Offset from frame

CH_BORDER = "#"
CH_CENTER = ":"
CH_BALL = "0"
CH_PADDLY = "█"

# Windows Virtual-Key codes
VK_W, VK_S = 0x57, 0x53  # Key: W, S
VK_UP, VK_DOWN = 0x26, 0x28  # Key: ↑, ↓
VK_Q, VK_ESC = 0x51, 0x1B  # Key: Q, ESC


# === Controls: result of one keyboard poll ===
class Controls:
    """
    Docstring for Controls
    Plain data container.
    """

    def __init__(self, left_dir=0, right_dir=0, quit=False):
        self.left_dir = left_dir  # Left racket moving (up:-1, 0, 1: down)
        self.right_dir = right_dir  # Right racket moving (up:-1, 0, 1: down)
        self.quit = quit  # Out after push key

    # Method for testing
    def __repr__(self):
        return (
            f"Controls(left={self.left_dir}, right={self.right_dir}, quit={self.quit})"
        )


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


# == Input: non-blocking keyboard (Win) ===
class Input:
    def __init__(self):
        self._prev = {}  # Dict for memory input ( _edge() )
        self._user32 = ctypes.windll.user32 if sys.platform == "win32" else None
        # ctypes — стандартный модуль Python для работы с C‑библиотеками.
        # windll — атрибут в ctypes, который загружает DLL с соглашением о вызовах stdcall
        # user32 — имя библиотеки user32.dll в Windows.
        # Это ядро пользовательского интерфейса: окна, ввод с клавиатуры и мыши, сообщения...

    def poll(self):
        """
        Docstring for poll

        This is a check to see "is there even access to a keyboard?"
        — and if not, it immediately returns an empty Controls object,
          without attempting to read any keys.
        """
        c = Controls()  # Empty container - don't push key
        if not self._user32:  # No access to user32.dll?
            return c  # return empty
            # else

        left = 0  # Left racket (plaer 1)
        if self._down(VK_W):
            left -= 1
        if self._down(VK_S):
            left += 1

        right = 0  # Right racket (plaer 2)
        if self._down(VK_UP):
            right -= 1
        if self._down(VK_DOWN):
            right += 1

        c.left_dir = left
        c.right_dir = right
        c.quit = self._edge(VK_Q) or self._edge(VK_ESC)
        return c

    # push down key?
    def _down(self, vk):
        raw = self._user32.GetAsyncKeyState(vk)
        return bool(raw & 0x8000)

    def _edge(self, vk):
        now = self._down(vk)  # Push down key now?
        was = self._prev.get(vk, False)  # Push down was?
        self._prev[vk] = now  # Currently push down
        return now and not was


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
        self.vx = serve_to * self.speed * math.cos(angle)
        self.vy = self.speed * math.sin(angle)

    # Method for update coordinate
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt


# === Paddle: vertical bar ===
class Paddle:
    def __init__(self, x, fh, speed=PADDLE_SPEED):
        self.x = x  # Horizontal position (const)
        self.fh = fh  # Field height
        self.speed = speed
        self.h = PADDLE_H  # Length of racket
        self.y = fh / 2 - PADDLE_H / 2  # Top edge of paddle
        self.dir = 0  # Direction (-1, 0, +1)

    # Paddle update coordinat
    def update(self, dt):
        self.y += self.dir * self.speed * dt
        self.y = max(1.0, min(self.fh - 1 - self.h, self.y))  # rule for paddle

    # Center of paddle (Top edge + halh length racket)
    def center_y(self):
        return self.y + self.h / 2


# === GameState: ball + rules (walls only for now) ==
class GameState:
    def __init__(self, w, h):
        self.width = w
        self.height = h
        self.left = Paddle(PADDLE_OFFSET, h)  # left racket
        self.right = Paddle(w - 1 - PADDLE_OFFSET, h)  # Right racket
        self.ball = Ball(w, h)  # creat ball
        self.running = True  # flag run
        self.ball.reset(0)  # start position

    # Update ball and interact with walls
    def update(self, dt):
        self.left.update(dt)
        self.right.update(dt)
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
            self.ball.y = 1.0 + r  # push the ball away from the boundaty
            self.ball.vy = abs(self.ball.vy)  # speed reverse

        # Low wall
        if self.ball.y + r >= self.height - 2:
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

        # PAddly left and right image
        for p in (state.left, state.right):
            px = int(round(p.x))
            py = int(round(p.y))
            for dy in range(p.h):
                y = py + dy
                if 1 <= y < self.h - 1 and 1 <= px < self.w - 1:
                    g[y][px] = CH_PADDLY

        # Ball
        bx = int(round(state.ball.x))
        by = int(round(state.ball.y))

        # Check: is ball in game zome (frame)?
        if 1 <= by < self.h - 1 and 1 <= bx < self.w - 1:
            g[by][bx] = CH_BALL

        return self._info(state) + "\n" + "\n".join("".join(row) for row in g)

    # HUD - Heads up display
    def _info(self, state):
        line = " [W/S] - left   [UP/DOWN] - right   [Q/Esc] - quit"
        return line.center(self.w)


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
        self.input = Input()  # Instance of Input
        self.state = GameState(w, h)  # Instance of GameState

    # Main streaming:
    def run(self):
        self.terminal.setup()  # Prepare screen
        try:
            while self.state.running:  # Main cycle
                self._tick()  # One tick

                time.sleep(DT)  # Tack 15 times per second
        except KeyboardInterrupt:
            pass
        finally:
            self.terminal.teardown()  # Back cursor

    def _tick(self):
        c = self.input.poll()  # Ask keyboard

        if c.quit:
            self.state.running = False
            return

        self.state.left.dir = c.left_dir  # Left Racket
        self.state.right.dir = c.right_dir  # Right Racket
        self.state.update(DT)  # Game of physics
        self.terminal.draw(self.renderer.render(self.state))  # Draw image


def main():
    Game(WIDTH, HEIGHT).run()


if __name__ == "__main__":
    main()
