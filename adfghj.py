import pygame
import random
import math

pygame.init()

WIDTH = 1200
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON VOID RUNNER")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (5, 5, 15)
CYAN = (0, 255, 255)
PINK = (255, 0, 180)
PURPLE = (140, 0, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 120)
YELLOW = (255, 255, 0)

font_big = pygame.font.SysFont("consolas", 70, bold=True)
font_mid = pygame.font.SysFont("consolas", 32, bold=True)
font_small = pygame.font.SysFont("consolas", 22)

stars = []
for _ in range(180):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.randint(1, 4)
    ])

particles = []
enemies = []
shockwaves = []

score = 0
highscore = 0
spawn_timer = 0
combo = 1
screen_shake = 0

class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.radius = 22
        self.speed = 7
        self.energy = 100
        self.angle = 0
        self.trail = []

    def move(self, keys):
        if keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_s]:
            self.y += self.speed
        if keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_d]:
            self.x += self.speed

        self.x = max(0, min(WIDTH, self.x))
        self.y = max(0, min(HEIGHT, self.y))

        mouse_x, mouse_y = pygame.mouse.get_pos()
        self.angle = math.atan2(mouse_y - self.y, mouse_x - self.x)

        self.trail.append((self.x, self.y))
        if len(self.trail) > 20:
            self.trail.pop(0)

    def draw(self):
        for i, pos in enumerate(self.trail):
            alpha_size = max(2, i)
            pygame.draw.circle(screen, PURPLE, pos, alpha_size)

        points = []
        for angle_offset in [0, 2.5, -2.5]:
            angle = self.angle + angle_offset
            px = self.x + math.cos(angle) * 28
            py = self.y + math.sin(angle) * 28
            points.append((px, py))

        pygame.draw.polygon(screen, CYAN, points)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 6)

class Enemy:
    def __init__(self):
        side = random.choice(["top", "bottom", "left", "right"])

        if side == "top":
            self.x = random.randint(0, WIDTH)
            self.y = -50
        elif side == "bottom":
            self.x = random.randint(0, WIDTH)
            self.y = HEIGHT + 50
        elif side == "left":
            self.x = -50
            self.y = random.randint(0, HEIGHT)
        else:
            self.x = WIDTH + 50
            self.y = random.randint(0, HEIGHT)

        self.radius = random.randint(18, 35)
        self.speed = random.uniform(2, 5)
        self.color = random.choice([PINK, RED, GREEN, YELLOW])
        self.rotation = 0

    def update(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.hypot(dx, dy)

        if distance != 0:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed

        self.rotation += 0.08

    def draw(self):
        for i in range(3):
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius + i * 6, 1)

        orbit_x = self.x + math.cos(self.rotation) * self.radius
        orbit_y = self.y + math.sin(self.rotation) * self.radius
        pygame.draw.circle(screen, WHITE, (int(orbit_x), int(orbit_y)), 5)

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.speed_x = random.uniform(-6, 6)
        self.speed_y = random.uniform(-6, 6)
        self.life = random.randint(20, 50)
        self.size = random.randint(2, 6)

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.life -= 1
        self.size *= 0.96

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), max(1, int(self.size)))

class Shockwave:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 10
        self.life = 40

    def update(self):
        self.radius += 12
        self.life -= 1

    def draw(self):
        pygame.draw.circle(screen, CYAN, (int(self.x), int(self.y)), int(self.radius), 3)

player = Player()

running = True
game_over = False

while running:
    clock.tick(60)

    shake_x = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0
    shake_y = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0

    if screen_shake > 0:
        screen_shake -= 1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                enemies.clear()
                particles.clear()
                shockwaves.clear()
                score = 0
                combo = 1
                player.energy = 100
                player.x = WIDTH // 2
                player.y = HEIGHT // 2
                game_over = False

        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            mx, my = pygame.mouse.get_pos()

            destroyed = []

            for enemy in enemies:
                dist = math.hypot(mx - enemy.x, my - enemy.y)
                if dist < enemy.radius + 40:
                    destroyed.append(enemy)
                    score += 10 * combo
                    combo += 1
                    screen_shake = 12

                    for _ in range(30):
                        particles.append(Particle(enemy.x, enemy.y, enemy.color))

                    shockwaves.append(Shockwave(enemy.x, enemy.y))

            for enemy in destroyed:
                enemies.remove(enemy)

    keys = pygame.key.get_pressed()

    if not game_over:
        player.move(keys)

        spawn_timer += 1
        if spawn_timer > 25:
            enemies.append(Enemy())
            spawn_timer = 0

        for enemy in enemies[:]:
            enemy.update(player)

            dist = math.hypot(player.x - enemy.x, player.y - enemy.y)
            if dist < player.radius + enemy.radius:
                player.energy -= 1
                screen_shake = 20

                for _ in range(6):
                    particles.append(Particle(player.x, player.y, RED))

                if player.energy <= 0:
                    game_over = True
                    highscore = max(highscore, score)

        for particle in particles[:]:
            particle.update()
            if particle.life <= 0:
                particles.remove(particle)

        for wave in shockwaves[:]:
            wave.update()
            if wave.life <= 0:
                shockwaves.remove(wave)

    screen.fill(BLACK)

    for star in stars:
        pygame.draw.circle(screen, WHITE, (star[0] + shake_x, star[1] + shake_y), star[2])
        star[1] += star[2] * 0.7

        if star[1] > HEIGHT:
            star[0] = random.randint(0, WIDTH)
            star[1] = 0

    grid_gap = 45
    for x in range(0, WIDTH, grid_gap):
        pygame.draw.line(screen, (20, 20, 40), (x + shake_x, 0), (x + shake_x, HEIGHT))

    for y in range(0, HEIGHT, grid_gap):
        pygame.draw.line(screen, (20, 20, 40), (0, y + shake_y), (WIDTH, y + shake_y))

    for wave in shockwaves:
        wave.draw()

    player.draw()

    for enemy in enemies:
        enemy.draw()

    for particle in particles:
        particle.draw()

    energy_bar_width = 320
    pygame.draw.rect(screen, (50, 50, 50), (30, 30, energy_bar_width, 30), border_radius=10)
    pygame.draw.rect(screen, GREEN, (30, 30, player.energy * 3.2, 30), border_radius=10)

    score_text = font_mid.render(f"SCORE : {score}", True, WHITE)
    combo_text = font_small.render(f"COMBO x{combo}", True, CYAN)
    high_text = font_small.render(f"HIGH SCORE : {highscore}", True, YELLOW)

    screen.blit(score_text, (30, 80))
    screen.blit(combo_text, (30, 120))
    screen.blit(high_text, (30, 150))

    title = font_big.render("NEON VOID RUNNER", True, PURPLE)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 20))

    controls = font_small.render("WASD TO MOVE  |  CLICK TO DESTROY ENEMIES", True, WHITE)
    screen.blit(controls, (WIDTH // 2 - controls.get_width() // 2, HEIGHT - 40))

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(170)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        over_text = font_big.render("SYSTEM FAILURE", True, RED)
        restart_text = font_mid.render("PRESS R TO RESTART", True, WHITE)
        final_score = font_mid.render(f"FINAL SCORE : {score}", True, CYAN)

        screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 100))
        screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 80))

    pygame.display.update()

pygame.quit()
