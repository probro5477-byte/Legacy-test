import random
import sys
import pygame

WIDTH, HEIGHT = 800, 600
FPS = 60

BLACK = (10, 10, 25)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 0)
RED = (230, 50, 50)
CYAN = (0, 230, 255)
PURPLE = (180, 70, 240)
GRAY = (100, 100, 120)


class Star:
    def __init__(self, is_bonus=False):
        self.is_bonus = is_bonus
        if is_bonus:
            self.x = random.randint(20, WIDTH - 20)
            self.y = random.randint(-100, -20)
            self.radius = 8
            self.speed = random.randint(3, 6)
        else:
            self.x = random.randint(0, WIDTH)
            self.y = random.randint(0, HEIGHT)
            self.radius = random.randint(1, 3)
            self.speed = random.randint(1, 4)

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = random.randint(-50, -10)
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        if self.is_bonus:
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius // 2)
        else:
            brightness = min(255, self.speed * 60)
            color = (brightness, brightness, brightness)
            pygame.draw.circle(surface, color, (int(self.x), int(self.y)), self.radius)


class Obstacle:
    def __init__(self):
        self.radius = random.randint(15, 30)
        self.x = random.randint(self.radius, WIDTH - self.radius)
        self.y = random.randint(-150, -50)
        self.speed = random.randint(4, 8)
        self.color = RED

    def update(self):
        self.y += self.speed

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, GRAY, (int(self.x), int(self.y)), self.radius - 4)


class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 70
        self.radius = 18
        self.speed = 7

    def move(self, dx, dy):
        self.x = max(self.radius, min(WIDTH - self.radius, self.x + dx * self.speed))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y + dy * self.speed))

    def draw(self, surface):
        p1 = (self.x, self.y - self.radius * 1.5)
        p2 = (self.x - self.radius, self.y + self.radius)
        p3 = (self.x + self.radius, self.y + self.radius)
        pygame.draw.polygon(surface, CYAN, [p1, p2, p3])
        flame_p1 = (self.x - self.radius // 2, self.y + self.radius)
        flame_p2 = (self.x + self.radius // 2, self.y + self.radius)
        flame_p3 = (self.x, self.y + self.radius + random.randint(5, 12))
        pygame.draw.polygon(surface, PURPLE, [flame_p1, flame_p2, flame_p3])


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Star Runner")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 24)
    big_font = pygame.font.SysFont("arial", 48)

    player = Player()
    bg_stars = [Star() for _ in range(60)]
    bonus_stars = [Star(is_bonus=True) for _ in range(4)]
    obstacles = []

    score = 0
    game_over = False
    obstacle_timer = 0

    running = True
    while running:
        clock.tick(FPS)
        obstacle_timer += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and game_over:
                    player = Player()
                    bonus_stars = [Star(is_bonus=True) for _ in range(4)]
                    obstacles = []
                    score = 0
                    game_over = False

        keys = pygame.key.get_pressed()
        if not game_over:
            dx = 0
            dy = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= 1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += 1
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy -= 1
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy += 1
            player.move(dx, dy)

            if obstacle_timer % 40 == 0:
                obstacles.append(Obstacle())

            for star in bg_stars:
                star.update()

            for bonus in bonus_stars:
                bonus.update()
                dist = ((player.x - bonus.x) ** 2 + (player.y - bonus.y) ** 2) ** 0.5
                if dist < player.radius + bonus.radius:
                    score += 10
                    bonus.y = random.randint(-100, -20)
                    bonus.x = random.randint(20, WIDTH - 20)

            for obs in obstacles[:]:
                obs.update()
                if obs.y - obs.radius > HEIGHT:
                    obstacles.remove(obs)
                    score += 1
                else:
                    dist = ((player.x - obs.x) ** 2 + (player.y - obs.y) ** 2) ** 0.5
                    if dist < player.radius + obs.radius:
                        game_over = True

        screen.fill(BLACK)

        for star in bg_stars:
            star.draw(screen)

        for bonus in bonus_stars:
            bonus.draw(screen)

        for obs in obstacles:
            obs.draw(screen)

        if not game_over:
            player.draw(screen)
            score_surf = font.render(f"Score: {score}", True, WHITE)
            screen.blit(score_surf, (10, 10))
        else:
            game_over_surf = big_font.render("GAME OVER", True, RED)
            score_surf = font.render(f"Final Score: {score}", True, WHITE)
            restart_surf = font.render("Press 'R' to Restart", True, CYAN)

            screen.blit(
                game_over_surf,
                (WIDTH // 2 - game_over_surf.get_width() // 2, HEIGHT // 3),
            )
            screen.blit(
                score_surf,
                (WIDTH // 2 - score_surf.get_width() // 2, HEIGHT // 2),
            )
            screen.blit(
                restart_surf,
                (WIDTH // 2 - restart_surf.get_width() // 2, HEIGHT // 2 + 50),
            )

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
