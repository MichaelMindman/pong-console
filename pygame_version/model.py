# model.py - pure game logic
# Copied verbatim from pong.py: Ball, Paddle, AIController, GameState


import math
import random


# --- Config ---
BALL_START_SPEED = 28.0  # cells per second
BALL_MAX_SPEED = 45.0  # Speed ball
BALL_SPEEDUP = 1.06  # +6 % after hit of racket

PADDLE_SPEED = 22.0  # Racket speed
PADDLE_H = 5  # Length of racket
PADDLE_OFFSET = 2  # Offset from frame

AI_SPEED = 18.0  # AI speed (lower than player)
AI_DEADZONE = 2.0

WIN_SCORE = 5  # Score for win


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
            self.ball.y = 1.0 + r  # push the ball away from the boundary
            self.ball.vy = abs(self.ball.vy)  # speed reverse
            self.event.append("wall_hit")

        # Low wall
        if self.ball.y + r >= self.height - 1:
            self.ball.y = self.height - 1 - r  # push the ball away from the boundary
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
