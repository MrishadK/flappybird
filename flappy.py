import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird (Python)")

clock = pygame.time.Clock()

# COLORS
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
BLUE = (30, 144, 255)

# Bird
bird_x = 60
bird_y = 250
bird_vel = 0
gravity = 0.5
jump_power = -8

# Pipes
pipe_width = 60
pipe_gap = 150
pipe_speed = 3

pipes = []
score = 0
font = pygame.font.SysFont("Arial", 30)

def create_pipe():
    height = random.randint(100, 400)
    top_pipe = pygame.Rect(WIDTH, 0, pipe_width, height)
    bottom_pipe = pygame.Rect(WIDTH, height + pipe_gap, pipe_width, HEIGHT)
    return top_pipe, bottom_pipe

pipes.append(create_pipe())

game_over = False


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                bird_vel = jump_power
            if event.key == pygame.K_r and game_over:
                # Reset game
                bird_y = 250
                bird_vel = 0
                pipes = [create_pipe()]
                score = 0
                game_over = False

    if not game_over:
        # Bird physics
        bird_vel += gravity
        bird_y += bird_vel

        # Pipe movement
        for pipe_pair in pipes:
            pipe_pair[0].x -= pipe_speed
            pipe_pair[1].x -= pipe_speed

        # Add new pipes
        if pipes[-1][0].x < WIDTH - 200:
            pipes.append(create_pipe())

        # Remove off-screen pipes
        if pipes[0][0].x < -pipe_width:
            pipes.pop(0)
            score += 1

        # Collision detection
        bird_rect = pygame.Rect(bird_x, bird_y, 30, 30)

        for top, bottom in pipes:
            if bird_rect.colliderect(top) or bird_rect.colliderect(bottom):
                game_over = True

        # Bird hits floor or ceiling
        if bird_y > HEIGHT or bird_y < 0:
            game_over = True

    # DRAW
    screen.fill(BLUE)

    # Bird
    pygame.draw.rect(screen, WHITE, (bird_x, bird_y, 30, 30))

    # Pipes
    for top, bottom in pipes:
        pygame.draw.rect(screen, GREEN, top)
        pygame.draw.rect(screen, GREEN, bottom)

    # Score
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    # Game Over
    if game_over:
        over = font.render("GAME OVER! Press R", True, WHITE)
        screen.blit(over, (70, HEIGHT // 2))

    pygame.display.flip()
    clock.tick(60)
