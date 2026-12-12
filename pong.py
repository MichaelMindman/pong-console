# pong.py
# Version 1.0
# 12.12.2026

import sys
import time
import math
import random
import ctypes
import os


# --- Config ---
WIDTH = 50  # Width of game display
HEIGHT = 28  # Height of game display
TICK_RATE = 25  # Ticks per second
DT = 1.0 / TICK_RATE  # Tick duration (seconds)
BALL_START_SPEED = 28.0  # cells per second
BALL_MAX_SPEED = 45.0  # Speed ball
BALL_SPEEDUP = 1.06  # +6 % after hit of racket

PADDLE_SPEED = 22.0  # Racket speed
PADDLE_H = 5  # Length of racket
PADDLE_OFFSET = 2  # Offset from frame

AI_SPEED = 18.0  # AI speed (lower than player)
AI_DEADZONE = 2.0

WIN_SCORE = 5  # Score for win

CH_BORDER = "#"
CH_CENTER = ":"
CH_BALL = "0"
CH_PADDLY = "█"

# Windows Virtual-Key codes
VK_W, VK_S = 0x57, 0x53  # Key: W, S
VK_UP, VK_DOWN = 0x26, 0x28  # Key: ↑, ↓
VK_Q, VK_ESC = 0x51, 0x1B  # Key: Q, ESC
VK_R = 0x52  # R - restart
VK_P = 0x50  # Pause
VK_A = 0x41  # toggle AI

# Path
SOUNDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")


# === Addition color in game ===
class Color:
    """ANSI escape codes for terminal colors"""

    # --- Reset ---
    RESET = "\x1b[0m"  # Return the terminal to its normal state (for colors and else)

    # --- Style ---
    BOLD = "\x1b[1m"

    # CNormal colors (30-37)
    RED = "\x1b[31m"
    GREEN = "\x1b[32m"
    YELLOW = "\x1b[33m"
    BLUE = "\x1b[34m"
    CYAN = "\x1b[36m"
    GRAY = "\x1b[90m"


# === Addition sound in game ===
class Sound:
    """Play .wav SFX: via winsound on Windows only."""

    def __init__(self, enabled=True):
        self.enabled = enabled  # Enable: True/False
        self._ok = sys.platform == "win32"  # if windows -> True
        if self._ok:
            import winsound

            # Use winsound
            self._winsound = winsound

        # All dict with wav files
        self.files = {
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

    def play(self, event):
        # Check windows platform
        if not self.enabled or not self._ok:
            return
        filename = self.files.get(event)
        # If empty -> no sound
        if not filename:
            return
        path = os.path.join(SOUNDS_DIR, filename)  # path to file.wav
        # Check file.wav, if no exist 0-> no sound
        if not os.path.exists(path):
            return
        self._winsound.PlaySound(
            path,
            self._winsound.SND_FILENAME
            | self._winsound.SND_ASYNC
            | self._winsound.SND_NODEFAULT,
        )


# === Controls: result of one keyboard poll ===
class Controls:
    """
    Docstring for Controls
    Plain data container.
    """

    def __init__(
        self,
        left_dir=0,
        right_dir=0,
        quit=False,
        restart=False,
        pause=False,
        toggle_ai=False,
    ):
        self.left_dir = left_dir  # Left racket moving (up:-1, 0, 1: down)
        self.right_dir = right_dir  # Right racket moving (up:-1, 0, 1: down)
        self.quit = quit  # Out after push key
        self.restart = restart
        self.pause = pause
        self.toggle_ai = toggle_ai

    # Method for testing
    def __repr__(self):
        return (
            f"Controls(left={self.left_dir}, right={self.right_dir}, "
            f"quit={self.quit}), restart={self.restart}), "
            f"pause={self.pause}, toggle_ai={self.toggle_ai})"
        )


# === Terminal interaction: to output images ===
class Terminal:
    """
    Docstring for Terminal
    This class facilital interaction between
    the game manager and terminal (bash)
    """

    # Constant - attribute of class Terminal
    HIDE = "\x1b[?25l"  # Hide cursor
    SHOW = "\x1b[?25h"  # Show cursor
    HOME = "\x1b[H"  # Cursor ay (1, 1)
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
        c.restart = self._edge(VK_R)
        c.pause = self._edge(VK_P)
        c.toggle_ai = self._edge(VK_A)
        return c

    # push down key?
    def _down(self, vk):
        raw = self._user32.GetAsyncKeyState(vk)
        return bool(raw & 0x8000)

    # Has the button been pressed now?
    def _edge(self, vk):
        now = self._down(vk)  # Push down key now?
        was = self._prev.get(vk, False)  # Push down was?
        self._prev[vk] = now  # Currently push down
        return now and not was


# === Ball: positon and velocity ===
class Ball:
    """Ball position and velocity."""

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
    """Vertical paddle with clamped vertical movement."""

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


# === AI Controller ===
class AIController:
    """Controller right racke: following ball"""

    def __init__(self, paddle):
        self.paddle = paddle

    # Where are need moving racket (AI)
    def decide(self, state):
        # If ball flying to the left (vx>0) - aim at the target, else to return in center
        target = state.ball.y if state.ball.vx > 0 else state.height / 2
        # if state.ball.vx > 0 - take aim if ball moving to the right
        # else state.height / 2 - take central position
        diff = target - self.paddle.center_y()  # Correction position
        # If aim very closer (1 or 2 "pixel")
        if abs(diff) < AI_DEADZONE:
            self.paddle.dir = 0
        else:
            self.paddle.dir = 1 if diff > 0 else -1


# === GameState: ball + rules (walls only for now) ==
class GameState:
    def __init__(self, w, h):
        self.width = w
        self.height = h
        self.left = Paddle(PADDLE_OFFSET, h)  # left racket
        self.right = Paddle(w - 1 - PADDLE_OFFSET, h)  # Right racket
        self.ball = Ball(w, h)  # create ball
        self.score = {"left": 0, "right": 0}
        self.running = True  # flag run
        self.paused = False
        self.game_over = False
        self.ai_enabled = True
        self.ball.reset(0)  # start position
        self.event = []

    # Update ball and interact with walls
    def update(self, dt):
        if self.game_over:
            return  # stop update if game over
        if self.paused:
            return
        self.left.update(dt)
        self.right.update(dt)
        self.ball.update(dt)
        self._resolve_walls()
        self._resolve_paddles()
        self._resolve_scoring()

    # Interation ball and walls
    def _resolve_walls(self):
        # center if char 'o': y - 0.5, y + 0.5.
        r = 0.5  # ball (o) radius (cell)

        # Top wall
        # Up frame is coordinat: 0
        # Playing field is coordinate: 1
        if self.ball.y - r <= 1.0:
            self.ball.y = 0.5 + r  # push the ball away from the boundary
            self.ball.vy = abs(self.ball.vy)  # speed reverse
            self.event.append("wall_hit")

        # Low wall
        if self.ball.y + r >= self.height - 2:
            self.ball.y = self.height - 2 - r  # push the ball away from the boundary
            self.ball.vy = -abs(self.ball.vy)  # speed reverse
            self.event.append("wall_hit")

    def _resolve_paddles(self):
        r = 0.5  # ball (o) radius (cell)
        b = self.ball

        # Left racket: the ball flying to left and crash to racket
        if b.vx < 0 and b.x - r <= self.left.x + 1:
            # b.vx < 0 : Ball flying ti left
            # b.x - r <= self.left.x + 1: The left edge of the ball rich the racket (of horizontal position)
            if self.left.y - r <= b.y <= self.left.y + self.left.h + r:
                # The ball taches the racket (of vertical position)
                b.x = self.left.x + 1 + r
                self._bounce_off_paddle(self.left)  # The ball bounces
                return

        # Repeat for right racket
        if b.vx > 0 and b.x + r >= self.right.x:
            if self.right.y - r <= b.y <= self.right.y + self.right.h + r:
                b.x = self.right.x - r
                self._bounce_off_paddle(self.right)

    # Logic and phisics of ball for paddle bounce
    def _bounce_off_paddle(self, paddle):
        # Relativ position of ball on racket: -1 is up / 0 is center / +1 is down
        rel = (self.ball.y - paddle.center_y()) / (paddle.h / 2)
        rel = max(-1.0, min(1.0, rel))  # Save of vertical flying ball (off bags)

        # Accseleration (limit ten hits)
        self.ball.speed = min(
            self.ball.speed * BALL_SPEEDUP, BALL_MAX_SPEED
        )  # +6 % per hit

        # New angle afte bounce: - 60 .. + 60 radian from horisontal
        angle = rel * (math.pi / 3)
        direction = 1 if self.ball.vx < 0 else -1

        # Vector of ball (vx, vy)
        self.ball.vx = direction * self.ball.speed * math.cos(angle)
        self.ball.vy = self.ball.speed * math.sin(angle)
        self.event.append("paddle_hit")

    # Logic for score
    def _resolve_scoring(self):
        r = 0.5
        # Te ball wend out the left edge: + 1 pont to the player on the right
        if self.ball.vx < 0 and self.ball.x - r <= 1.0:
            self.score["right"] += 1  # Point plus to right player
            self._after_score(serve_to=-1)  # Delivery ball for left player

        # Te ball wend out the right edge: + 1 pont to the player on the left
        if self.ball.vx > 0 and self.ball.x + r >= self.width - 2:
            self.score["left"] += 1  # Point plus to right player
            self._after_score(serve_to=1)  # Delivery ball for right player

    # Logic for game over after full score (5 point)
    def _after_score(self, serve_to):
        if max(self.score.values()) >= WIN_SCORE:
            self.game_over = True
            self.event.append(
                "win_left" if self.score["left"] > self.score["right"] else "win_right"
            )
            return
        self.ball.reset(serve_to=serve_to)
        self.event.append("goal")

    # Restart game
    def reset(self):
        self.score = {"left": 0, "right": 0}
        self.game_over = False
        self.paused = False
        self.left.y = self.height / 2 - self.left.h / 2
        self.right.y = self.height / 2 - self.right.h / 2
        self.ball.reset(random.choice([-1, 1]))
        self.event = []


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
            g[0][x] = f"{Color.GREEN}{CH_BORDER}{Color.RESET}"
            g[self.h - 1][x] = f"{Color.GREEN}{CH_BORDER}{Color.RESET}"

        # Vertical boundary
        for y in range(self.h):
            g[y][0] = f"{Color.GREEN}{CH_BORDER}{Color.RESET}"
            g[y][self.w - 1] = f"{Color.GREEN}{CH_BORDER}{Color.RESET}"

        # Central line
        cx = self.w // 2
        for y in range(1, self.h - 1, 2):
            g[y][cx] = f"{Color.GRAY}{CH_CENTER}{Color.RESET}"

        # PAddly left and right image
        for p, color in ((state.left, Color.BLUE), (state.right, Color.RED)):
            px = int(round(p.x))
            py = int(round(p.y))
            for dy in range(p.h):
                y = py + dy
                if 1 <= y < self.h - 1 and 1 <= px < self.w - 1:
                    g[y][px] = f"{color}{CH_PADDLY}{Color.RESET}"

        # Ball
        bx = int(round(state.ball.x))
        by = int(round(state.ball.y))

        # Check: is ball in game zome (frame)?
        if 1 <= by < self.h - 1 and 1 <= bx < self.w - 1:
            g[by][bx] = f"{Color.BOLD}{CH_BALL}{Color.RESET}"

        return self._info(state) + "\n" + "\n".join("".join(row) for row in g)

    # HUD - Heads up display
    def _info(self, state):
        if state.game_over:
            winner = "LEFT" if state.score["left"] > state.score["right"] else "RIGHT"
            line = f" GAME OVER - {winner} wins!    [R] restart game / [Q] quit game"
        else:
            line = (
                f" {Color.BLUE}Left: {state.score['left']}{Color.RESET} {Color.RED} Right: {state.score['right']}{Color.RESET} "
                f" {Color.GRAY}[W/S] - left   [UP/DOWN] - right [A] - AI mode   [P] - pause   [Q/Esc] - quit {Color.RESET}"
            )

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
        self.sound = Sound()
        self.ai = AIController(self.state.right)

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

    # Methon for tick (1 tick for "life in game")
    def _tick(self):
        c = self.input.poll()  # Ask keyboard

        if c.quit:
            self.state.running = False
            return

        # On /off AI
        if c.toggle_ai:
            self.state.ai_enabled = not self.state.ai_enabled
            self.state.right.speed = AI_SPEED if self.state.ai_enabled else PADDLE_SPEED
            self.state.event.append("ai_on" if self.state.ai_enabled else "ai_off")

        # Pause on / off
        if c.pause and not self.state.game_over:
            self.state.paused = not self.state.paused
            self.state.event.append("pause")

        if c.restart and self.state.game_over:
            self.state.reset()

        if not self.state.paused and not self.state.game_over:
            # Playing game, racket lisining I/O, AI
            self.state.left.dir = c.left_dir  # Left Racket
            if self.state.ai_enabled:
                self.ai.decide(self.state)
            else:
                self.state.right.dir = c.right_dir  # Right Racket
        # Game stop (pause/ game over)
        else:
            self.state.left.dir = 0
            self.state.right.dir = 0

        self.state.update(DT)  # Game of physics

        # SFX: sound in tick
        for ev in self.state.event:
            self.sound.play(ev)
        self.state.event.clear()

        self.terminal.draw(self.renderer.render(self.state))  # Draw image


def main():
    """Entry point: create and run the game."""
    Game(WIDTH, HEIGHT).run()


if __name__ == "__main__":
    main()
