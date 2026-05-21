
import pygame
import random
import sys

pygame.init()

WIDTH = 800
HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 120, 0)
LIGHT_GREEN = (144, 238, 144)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
EYE_WHITE = (255, 255, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('贪吃蛇游戏')
clock = pygame.time.Clock()

class Snake:
    def __init__(self):
        self.length = 1
        self.positions = [((GRID_WIDTH // 2) * GRID_SIZE, (GRID_HEIGHT // 2) * GRID_SIZE)]
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        self.color = GREEN
        self.score = 0

    def get_head_position(self):
        return self.positions[0]

    def turn(self, point):
        if self.length > 1 and (point[0] * -1, point[1] * -1) == self.direction:
            return
        else:
            self.direction = point

    def move(self):
        cur = self.get_head_position()
        x, y = self.direction
        new = (cur[0] + (x * GRID_SIZE), cur[1] + (y * GRID_SIZE))
        
        if new[0] < 0 or new[0] >= WIDTH or new[1] < 0 or new[1] >= HEIGHT:
            self.reset()
            return
        
        if len(self.positions) > 2 and new in self.positions[2:]:
            self.reset()
        else:
            self.positions.insert(0, new)
            if len(self.positions) > self.length:
                self.positions.pop()

    def reset(self):
        self.length = 1
        self.positions = [((GRID_WIDTH // 2) * GRID_SIZE, (GRID_HEIGHT // 2) * GRID_SIZE)]
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        self.score = 0

    def render(self, surface):
        for i, p in enumerate(self.positions):
            r = pygame.Rect((p[0], p[1]), (GRID_SIZE, GRID_SIZE))
            if i == 0:
                # 蛇头 — 深绿色
                color = DARK_GREEN
            elif i == len(self.positions) - 1:
                # 蛇尾 — 浅绿色
                color = LIGHT_GREEN
            else:
                # 蛇身 — 普通绿色
                color = GREEN
            pygame.draw.rect(surface, color, r)
            pygame.draw.rect(surface, BLACK, r, 1)

        # 画蛇头的眼睛
        head = self.get_head_position()
        eye_size = GRID_SIZE // 5
        dx, dy = self.direction
        if dx == 1:    # 向右
            eye1 = (head[0] + GRID_SIZE - 6, head[1] + 4)
            eye2 = (head[0] + GRID_SIZE - 6, head[1] + GRID_SIZE - 8)
        elif dx == -1:  # 向左
            eye1 = (head[0] + 2, head[1] + 4)
            eye2 = (head[0] + 2, head[1] + GRID_SIZE - 8)
        elif dy == 1:   # 向下
            eye1 = (head[0] + 4, head[1] + GRID_SIZE - 6)
            eye2 = (head[0] + GRID_SIZE - 8, head[1] + GRID_SIZE - 6)
        else:           # 向上
            eye1 = (head[0] + 4, head[1] + 2)
            eye2 = (head[0] + GRID_SIZE - 8, head[1] + 2)
        pygame.draw.rect(surface, EYE_WHITE, (*eye1, eye_size, eye_size))
        pygame.draw.rect(surface, EYE_WHITE, (*eye2, eye_size, eye_size))

    def handle_keys(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.turn(UP)
                elif event.key == pygame.K_DOWN:
                    self.turn(DOWN)
                elif event.key == pygame.K_LEFT:
                    self.turn(LEFT)
                elif event.key == pygame.K_RIGHT:
                    self.turn(RIGHT)

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.color = RED
        self.randomize_position()

    def randomize_position(self):
        self.position = (random.randint(0, GRID_WIDTH - 1) * GRID_SIZE, 
                        random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE)

    def render(self, surface):
        r = pygame.Rect((self.position[0], self.position[1]), (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.color, r)
        pygame.draw.rect(surface, BLACK, r, 1)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

def main():
    snake = Snake()
    food = Food()
    font = pygame.font.Font(None, 36)

    while True:
        snake.handle_keys()
        snake.move()

        if snake.get_head_position() == food.position:
            snake.length += 1
            snake.score += 1
            food.randomize_position()

        screen.fill(BLACK)
        snake.render(screen)
        food.render(screen)

        score_text = font.render(f'得分: {snake.score}', True, WHITE)
        screen.blit(score_text, (10, 10))

        pygame.display.update()
        clock.tick(10)

if __name__ == '__main__':
    main()