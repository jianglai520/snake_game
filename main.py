import pygame
import random
import sys

# 初始化 pygame
pygame.init()

# 常量
WINDOW_SIZE = 600
CELL_SIZE = 20
assert WINDOW_SIZE % CELL_SIZE == 0

COLS = WINDOW_SIZE // CELL_SIZE
ROWS = WINDOW_SIZE // CELL_SIZE

# 颜色
BG_COLOR = (20, 20, 30)
GRID_COLOR = (30, 30, 40)
SNAKE_HEAD = (100, 220, 100)
SNAKE_BODY = (60, 180, 60)
FOOD_COLOR = (240, 80, 80)
TEXT_COLOR = (220, 220, 220)
OVERLAY = (0, 0, 0, 128)

# 方向
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.body = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.growing = False

    def change_direction(self, direction):
        if (direction[0] + self.direction[0], direction[1] + self.direction[1]) != (0, 0):
            self.next_direction = direction

    def move(self):
        self.direction = self.next_direction
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])

        # 穿墙
        new_head = (new_head[0] % COLS, new_head[1] % ROWS)

        self.body.insert(0, new_head)
        if self.growing:
            self.growing = False
        else:
            self.body.pop()

        return new_head

    @property
    def head(self):
        return self.body[0]

    def grow(self):
        self.growing = True

    def collides_with_self(self):
        return self.head in self.body[1:]


class Food:
    def __init__(self):
        self.position = (0, 0)
        self.randomize([])

    def randomize(self, snake_body):
        available = [
            (x, y)
            for x in range(COLS)
            for y in range(ROWS)
            if (x, y) not in snake_body
        ]
        self.position = random.choice(available)


def draw_grid(screen):
    for x in range(0, WINDOW_SIZE, CELL_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, WINDOW_SIZE))
    for y in range(0, WINDOW_SIZE, CELL_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (WINDOW_SIZE, y))


def draw_snake(screen, snake):
    for i, segment in enumerate(snake.body):
        rect = (segment[0] * CELL_SIZE + 1, segment[1] * CELL_SIZE + 1,
                CELL_SIZE - 2, CELL_SIZE - 2)
        color = SNAKE_HEAD if i == 0 else SNAKE_BODY
        pygame.draw.rect(screen, color, rect, border_radius=4)


def draw_food(screen, food):
    fx, fy = food.position
    center = (fx * CELL_SIZE + CELL_SIZE // 2, fy * CELL_SIZE + CELL_SIZE // 2)
    pygame.draw.circle(screen, FOOD_COLOR, center, CELL_SIZE // 2 - 2)


def draw_text(screen, text, size, y_offset=0):
    font = pygame.font.SysFont("Arial", size, bold=True)
    surf = font.render(text, True, TEXT_COLOR)
    rect = surf.get_rect(center=(WINDOW_SIZE // 2, WINDOW_SIZE // 2 + y_offset))
    screen.blit(surf, rect)


def show_start_screen(screen, clock):
    waiting = True
    while waiting:
        screen.fill(BG_COLOR)
        draw_grid(screen)
        draw_text(screen, "🐍 贪吃蛇", 48, y_offset=-60)
        draw_text(screen, "方向键移动  ·  P 暂停", 20, y_offset=20)
        draw_text(screen, "按任意方向键开始游戏", 24, y_offset=80)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    return True
        clock.tick(15)
    return True


def show_game_over(screen, clock, score, high_score):
    waiting = True
    while waiting:
        screen.fill(BG_COLOR)
        draw_grid(screen)
        draw_text(screen, "游戏结束", 48, y_offset=-80)
        draw_text(screen, f"得分: {score}   最高分: {high_score}", 22, y_offset=-20)
        draw_text(screen, "按 R 重新开始  ·  Q 退出", 20, y_offset=40)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                if event.key == pygame.K_q:
                    return False
        clock.tick(15)
    return False


def main():
    screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()

    snake = Snake()
    food = Food()
    score = 0
    high_score = 0
    paused = False
    running = True

    if not show_start_screen(screen, clock):
        pygame.quit()
        sys.exit()

    spawn_food = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    snake.change_direction(UP)
                elif event.key == pygame.K_DOWN:
                    snake.change_direction(DOWN)
                elif event.key == pygame.K_LEFT:
                    snake.change_direction(LEFT)
                elif event.key == pygame.K_RIGHT:
                    snake.change_direction(RIGHT)
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_ESCAPE:
                    running = False

        if paused:
            screen.fill(BG_COLOR)
            draw_grid(screen)
            draw_text(screen, "暂停中", 36)
            pygame.display.flip()
            clock.tick(15)
            continue

        # 移动蛇
        head = snake.move()

        # 碰撞检测
        if snake.collides_with_self():
            high_score = max(high_score, score)
            if not show_game_over(screen, clock, score, high_score):
                running = False
            snake.reset()
            food.randomize(snake.body)
            score = 0
            spawn_food = True
            continue

        # 吃到食物
        if head == food.position:
            snake.grow()
            score += 10
            high_score = max(high_score, score)
            food.randomize(snake.body)

        # 绘制
        screen.fill(BG_COLOR)
        draw_grid(screen)
        draw_snake(screen, snake)
        draw_food(screen, food)

        # 分数
        font = pygame.font.SysFont("Arial", 18)
        score_surf = font.render(f"分数: {score}  最高分: {high_score}", True, TEXT_COLOR)
        screen.blit(score_surf, (10, 8))

        pygame.display.flip()
        clock.tick(10 + score // 50)  # 随分数加速

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    print("""
            经典贪吃蛇游戏，使用 Python 和 Pygame 实现。

            ## 玩法

            - **方向键**：控制蛇的移动方向
            - **P 键**：暂停 / 继续
            - **ESC 键**：退出游戏
            - **R 键**：游戏结束后重新开始
            - **Q 键**：游戏结束后退出

            吃到红色食物得分，蛇身会增长。蛇可以穿墙。随着分数提高，蛇的移动速度会逐渐加快。
        """)
    
    main()
