import pygame
import random
import sys
import math

# --- Constants ---
CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT
FPS = 7

# Forest palette
FOREST_DARK = (34, 60, 34)
FOREST_MID = (45, 80, 45)
FOREST_LIGHT = (55, 95, 50)
TREE_TRUNK = (80, 55, 30)
TREE_TOP = (30, 100, 30)
TREE_TOP2 = (40, 120, 40)

# Snake palette
SNAKE_BODY = (80, 180, 50)
SNAKE_DARK = (50, 130, 30)
SNAKE_PATTERN = (100, 210, 70)
SNAKE_EYE_W = (255, 255, 255)
SNAKE_EYE_B = (20, 20, 20)
SNAKE_TONGUE = (220, 30, 30)

# Apple
APPLE_RED = (200, 40, 40)
APPLE_HI = (240, 110, 110)
APPLE_STEM = (80, 55, 30)
APPLE_LEAF = (50, 150, 50)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 50, 50)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


def build_forest_bg():
    """Pre-render the forest background so we don't redraw every frame."""
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    # Base grass — checkerboard two-tone
    for gx in range(GRID_WIDTH):
        for gy in range(GRID_HEIGHT):
            color = FOREST_MID if (gx + gy) % 2 == 0 else FOREST_DARK
            bg.fill(color, (gx * CELL_SIZE, gy * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Scatter small grass tufts
    random.seed(42)  # deterministic so it doesn't flicker
    for _ in range(120):
        x = random.randint(0, SCREEN_WIDTH - 4)
        y = random.randint(0, SCREEN_HEIGHT - 4)
        c = random.choice([FOREST_LIGHT, FOREST_MID, (60, 105, 55)])
        pygame.draw.line(bg, c, (x, y + 4), (x + 1, y), 1)
        pygame.draw.line(bg, c, (x + 3, y + 4), (x + 2, y), 1)

    # Scatter a few small decorative trees along edges
    for _ in range(10):
        tx = random.choice(list(range(0, 3)) + list(range(GRID_WIDTH - 3, GRID_WIDTH)))
        ty = random.randint(0, GRID_HEIGHT - 1)
        cx = tx * CELL_SIZE + CELL_SIZE // 2
        cy = ty * CELL_SIZE + CELL_SIZE // 2
        # trunk
        pygame.draw.rect(bg, TREE_TRUNK, (cx - 2, cy - 2, 4, 10))
        # canopy
        pygame.draw.circle(bg, TREE_TOP, (cx, cy - 5), 7)
        pygame.draw.circle(bg, TREE_TOP2, (cx - 3, cy - 3), 5)

    random.seed()  # restore randomness
    return bg


def draw_apple(screen, food):
    """Draw a cute apple as the food item."""
    cx = food[0] * CELL_SIZE + CELL_SIZE // 2
    cy = food[1] * CELL_SIZE + CELL_SIZE // 2
    r = CELL_SIZE // 2 - 1
    # body
    pygame.draw.circle(screen, APPLE_RED, (cx, cy + 1), r)
    # highlight
    pygame.draw.circle(screen, APPLE_HI, (cx - 2, cy - 2), r // 3)
    # stem
    pygame.draw.line(screen, APPLE_STEM, (cx, cy - r + 1), (cx + 2, cy - r - 3), 2)
    # leaf
    pygame.draw.ellipse(screen, APPLE_LEAF, (cx + 2, cy - r - 4, 6, 4))


def draw_snake(screen, snake, direction, frame):
    """Draw the snake with head, patterned body, and tapered tail."""
    n = len(snake)
    for i, seg in enumerate(snake):
        x = seg[0] * CELL_SIZE
        y = seg[1] * CELL_SIZE
        rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

        if i == 0:
            # --- HEAD ---
            pygame.draw.rect(screen, SNAKE_BODY, rect, border_radius=6)
            # Eyes based on direction
            if direction == RIGHT:
                ex1, ey1 = x + 14, y + 4
                ex2, ey2 = x + 14, y + 14
            elif direction == LEFT:
                ex1, ey1 = x + 5, y + 4
                ex2, ey2 = x + 5, y + 14
            elif direction == UP:
                ex1, ey1 = x + 4, y + 5
                ex2, ey2 = x + 14, y + 5
            else:
                ex1, ey1 = x + 4, y + 14
                ex2, ey2 = x + 14, y + 14
            # white of eye
            pygame.draw.circle(screen, SNAKE_EYE_W, (ex1, ey1), 3)
            pygame.draw.circle(screen, SNAKE_EYE_W, (ex2, ey2), 3)
            # pupil
            pygame.draw.circle(screen, SNAKE_EYE_B, (ex1, ey1), 1)
            pygame.draw.circle(screen, SNAKE_EYE_B, (ex2, ey2), 1)
            # Tongue flicker every other frame
            if frame % 3 < 2:
                tcx = x + CELL_SIZE // 2
                tcy = y + CELL_SIZE // 2
                dx, dy = direction
                tx = tcx + dx * 12
                ty = tcy + dy * 12
                pygame.draw.line(screen, SNAKE_TONGUE, (tcx + dx * 8, tcy + dy * 8), (tx, ty), 2)
                # forked tip
                if dx != 0:
                    pygame.draw.line(screen, SNAKE_TONGUE, (tx, ty), (tx + dx * 3, ty - 3), 1)
                    pygame.draw.line(screen, SNAKE_TONGUE, (tx, ty), (tx + dx * 3, ty + 3), 1)
                else:
                    pygame.draw.line(screen, SNAKE_TONGUE, (tx, ty), (tx - 3, ty + dy * 3), 1)
                    pygame.draw.line(screen, SNAKE_TONGUE, (tx, ty), (tx + 3, ty + dy * 3), 1)

        elif i == n - 1 and n > 1:
            # --- TAIL --- tapered
            pygame.draw.rect(screen, SNAKE_DARK, rect, border_radius=8)
            # smaller inner
            inner = rect.inflate(-6, -6)
            pygame.draw.rect(screen, SNAKE_BODY, inner, border_radius=6)
        else:
            # --- BODY --- with diamond pattern
            pygame.draw.rect(screen, SNAKE_BODY, rect, border_radius=4)
            # alternating diamond pattern
            if i % 2 == 0:
                cx = x + CELL_SIZE // 2
                cy = y + CELL_SIZE // 2
                pts = [(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)]
                pygame.draw.polygon(screen, SNAKE_PATTERN, pts)
            else:
                pygame.draw.rect(screen, SNAKE_DARK, rect.inflate(-8, -8), border_radius=2)


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Forest Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 22, bold=True)
    big_font = pygame.font.SysFont("consolas", 48, bold=True)

    forest_bg = build_forest_bg()
    frame = 0

    def reset_game():
        snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        direction = RIGHT
        food = spawn_food(snake)
        score = 0
        return snake, direction, food, score

    def spawn_food(snake):
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in snake:
                return pos

    def draw_score(score):
        shadow = font.render(f"Score: {score}", True, (0, 0, 0))
        text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(shadow, (12, 7))
        screen.blit(text, (10, 5))

    def show_game_over(score):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(160)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        go_text = big_font.render("GAME OVER", True, RED)
        sc_text = font.render(f"Score: {score}", True, WHITE)
        re_text = font.render("SPACE to restart  |  ESC to quit", True, WHITE)

        screen.blit(go_text, (SCREEN_WIDTH // 2 - go_text.get_width() // 2, SCREEN_HEIGHT // 3))
        screen.blit(sc_text, (SCREEN_WIDTH // 2 - sc_text.get_width() // 2, SCREEN_HEIGHT // 2))
        screen.blit(re_text, (SCREEN_WIDTH // 2 - re_text.get_width() // 2, SCREEN_HEIGHT // 2 + 40))
        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        return True
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            clock.tick(FPS)

    # --- Game Loop ---
    snake, direction, food, score = reset_game()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and direction != DOWN:
                    direction = UP
                elif event.key == pygame.K_DOWN and direction != UP:
                    direction = DOWN
                elif event.key == pygame.K_LEFT and direction != RIGHT:
                    direction = LEFT
                elif event.key == pygame.K_RIGHT and direction != LEFT:
                    direction = RIGHT
                elif event.key == pygame.K_ESCAPE:
                    running = False

        # Move snake
        head_x, head_y = snake[0]
        new_head = (head_x + direction[0], head_y + direction[1])

        # Wall collision
        if not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT):
            if show_game_over(score):
                snake, direction, food, score = reset_game()
                continue

        # Self collision
        if new_head in snake:
            if show_game_over(score):
                snake, direction, food, score = reset_game()
                continue

        snake.insert(0, new_head)

        if new_head == food:
            score += 1
            food = spawn_food(snake)
        else:
            snake.pop()

        # Draw
        screen.blit(forest_bg, (0, 0))
        draw_apple(screen, food)
        draw_snake(screen, snake, direction, frame)
        draw_score(score)
        pygame.display.flip()
        clock.tick(FPS)
        frame += 1

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
