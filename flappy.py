import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# --- Constants ---
WIDTH, HEIGHT = 400, 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
PIPE_GREEN = (34, 139, 34)
BIRD_YELLOW = (255, 215, 0)
GROUND_COLOR = (222, 184, 135)

# Game Settings
GRAVITY = 0.25
JUMP_STRENGTH = -6
PIPE_SPEED = 3
PIPE_GAP = 150
PIPE_FREQUENCY = 1500 # Milliseconds

# Fonts
font_score = pygame.font.SysFont("Arial", 40, bold=True)
font_msg = pygame.font.SysFont("Arial", 25)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird Enhanced")
clock = pygame.time.Clock()

class Bird:
    def __init__(self):
        self.x = 50
        self.y = HEIGHT // 2
        self.vel = 0
        self.size = 30
        self.rect = pygame.Rect(self.x, self.y, self.size, self.size)
        
        # Visuals for rotation
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.rect(self.image, BIRD_YELLOW, (0, 0, self.size, self.size), border_radius=4)
        # Add an eye to see rotation
        pygame.draw.circle(self.image, WHITE, (22, 8), 8) 
        pygame.draw.circle(self.image, BLACK, (24, 8), 3)
        
        self.angle = 0

    def jump(self):
        self.vel = JUMP_STRENGTH
        self.angle = 25 # Tilt up

    def move(self):
        self.vel += GRAVITY
        self.y += self.vel
        self.rect.y = int(self.y)

        # Rotation logic
        if self.vel > 0: # Falling
            self.angle -= 2
        else: # Jumping
            self.angle = 20
        
        # Cap rotation
        if self.angle < -90: self.angle = -90

    def draw(self, win):
        # Rotate the image around its center
        rotated_image = pygame.transform.rotate(self.image, self.angle)
        new_rect = rotated_image.get_rect(center=self.rect.center)
        win.blit(rotated_image, new_rect.topleft)

class Pipe:
    def __init__(self):
        self.height = random.randint(100, 400)
        self.x = WIDTH
        self.passed = False # To track if we scored for this pipe
        
        # Create Rects
        self.top_rect = pygame.Rect(self.x, 0, 60, self.height)
        self.bottom_rect = pygame.Rect(self.x, self.height + PIPE_GAP, 60, HEIGHT - (self.height + PIPE_GAP) - 50)

    def move(self):
        self.x -= PIPE_SPEED
        self.top_rect.x = self.x
        self.bottom_rect.x = self.x

    def draw(self, win):
        # Draw main pipe body
        pygame.draw.rect(win, PIPE_GREEN, self.top_rect)
        pygame.draw.rect(win, PIPE_GREEN, self.bottom_rect)
        
        # Draw pipe borders (aesthetic)
        pygame.draw.rect(win, BLACK, self.top_rect, 2)
        pygame.draw.rect(win, BLACK, self.bottom_rect, 2)

    def collide(self, bird_rect):
        return self.top_rect.colliderect(bird_rect) or self.bottom_rect.colliderect(bird_rect)

def draw_window(win, bird, pipes, score, high_score, game_active, ground_x):
    win.fill(SKY_BLUE)

    for pipe in pipes:
        pipe.draw(win)

    # Draw Ground (moving)
    pygame.draw.rect(win, GROUND_COLOR, (0, HEIGHT - 50, WIDTH, 50))
    # Ground scrolling pattern
    for i in range(0, WIDTH + 20, 20):
        pygame.draw.line(win, (210, 180, 130), (i - ground_x, HEIGHT-50), (i - ground_x - 10, HEIGHT), 2)

    bird.draw(win)

    # UI
    score_text = font_score.render(f"{score}", True, WHITE)
    win.blit(score_text, (WIDTH/2 - score_text.get_width()/2, 50))

    if not game_active:
        msg = font_msg.render("Press SPACE to Start/Restart", True, WHITE)
        high_score_text = font_msg.render(f"High Score: {high_score}", True, WHITE)
        
        # Shadow for text
        msg_rect = msg.get_rect(center=(WIDTH/2, HEIGHT/2))
        hs_rect = high_score_text.get_rect(center=(WIDTH/2, HEIGHT/2 + 40))
        
        win.blit(msg, msg_rect)
        win.blit(high_score_text, hs_rect)

    pygame.display.update()

def main():
    bird = Bird()
    pipes = []
    score = 0
    high_score = 0
    ground_scroll = 0
    
    # Game State
    running = True
    game_active = False
    
    last_pipe_time = pygame.time.get_ticks()

    while running:
        clock.tick(FPS)
        current_time = pygame.time.get_ticks()

        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if game_active:
                        bird.jump()
                    else:
                        # Reset Game
                        game_active = True
                        bird = Bird()
                        pipes.clear()
                        score = 0
                        bird.jump()

        # --- Game Logic ---
        if game_active:
            # Move Bird
            bird.move()

            # Move Ground
            ground_scroll = (ground_scroll + PIPE_SPEED) % 20

            # Generate Pipes
            if current_time - last_pipe_time > PIPE_FREQUENCY:
                pipes.append(Pipe())
                last_pipe_time = current_time

            # Manage Pipes
            pipes_to_remove = []
            for pipe in pipes:
                pipe.move()
                
                # Check Collision
                if pipe.collide(bird.rect):
                    game_active = False
                    if score > high_score: high_score = score

                # Check Score
                if not pipe.passed and pipe.x + 60 < bird.x:
                    score += 1
                    pipe.passed = True

                # Remove off-screen pipes
                if pipe.x < -60:
                    pipes_to_remove.append(pipe)
            
            for p in pipes_to_remove:
                pipes.remove(p)

            # Check Floor/Ceiling Collision
            if bird.y >= HEIGHT - 50 - bird.size or bird.y < 0:
                game_active = False
                if score > high_score: high_score = score

        # --- Drawing ---
        draw_window(screen, bird, pipes, score, high_score, game_active, ground_scroll)

    pygame.quit()

if __name__ == "__main__":
    main()
