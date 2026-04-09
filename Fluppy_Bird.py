import pygame
import sys
import random

# Konfigurasi Dasar
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
GRAVITY = 0.3
JUMP_STRENGTH = -7

class GameObject:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self, screen):
        pass

    def update(self):
        pass

class Bird(GameObject):
    def __init__(self):
        super().__init__(100, 300, 30, 30)
        self.frames = [
            pygame.transform.scale(pygame.image.load("bird1.png").convert_alpha(), (30, 30)),
            pygame.transform.scale(pygame.image.load("bird2.png").convert_alpha(), (30, 30)),
            pygame.transform.scale(pygame.image.load("bird3.png").convert_alpha(), (30, 30))
        ]
        self.index = 0
        self.animation_speed = 0.15
        self.movement = 0
        self.angle = 0

    def apply_gravity(self):
        self.movement += GRAVITY
        self.movement = min(self.movement, 8)
        self.rect.centery += self.movement

    def flap(self):
        self.movement = JUMP_STRENGTH

    def animate(self, game_active):
        if game_active:
            self.index += self.animation_speed
            if self.index >= len(self.frames):
                self.index = 0
            self.angle = max(-25, min(25, -self.movement * 3))
        else:
            self.index = 1  # Frame netral saat mati
            self.angle = min(90, self.angle + 3) # Menukik saat jatuh

    def draw(self, screen):
        current_bird = self.frames[int(self.index)]
        rotated_surface = pygame.transform.rotate(current_bird, self.angle)
        new_rect = rotated_surface.get_rect(center=self.rect.center)
        screen.blit(rotated_surface, new_rect)

    def reset(self):
        self.rect.center = (100, 300)
        self.movement = 0
        self.angle = 0

class PipeManager:
    def __init__(self):
        self.pipes = []
        self.passed = []
        self.speed = 3

    def create_pipe(self):
        gap = random.randint(130, 170)
        random_height = random.randint(200, 400)
        bottom_pipe = pygame.Rect(400, random_height, 60, 400)
        top_pipe = pygame.Rect(400, random_height - gap - 400, 60, 400)
        self.pipes.append((top_pipe, bottom_pipe))
        self.passed.append(False)

    def move(self, score):
        self.speed = min(6, 3 + score * 0.03)
        for top, bottom in self.pipes:
            top.centerx -= self.speed
            bottom.centerx -= self.speed
        
        # Hapus pipa yang sudah keluar layar
        if self.pipes and self.pipes[0][0].right < 0:
            self.pipes.pop(0)
            self.passed.pop(0)

    def draw(self, screen):
        for top, bottom in self.pipes:
            pygame.draw.rect(screen, (0, 255, 0), top)
            pygame.draw.rect(screen, (0, 255, 0), bottom)

    def clear(self):
        self.pipes.clear()
        self.passed.clear()

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 40)
        
        # Sound Assets
        self.flap_sound = pygame.mixer.Sound("flap.wav")
        self.hit_sound = pygame.mixer.Sound("hit.wav")
        self.point_sound = pygame.mixer.Sound("point.wav")
        self.setup_audio()

        self.bird = Bird()
        self.pipe_manager = PipeManager()
        
        self.score = 0
        self.game_active = True
        self.last_spawn_time = 1200
        
        self.SPAWNPIPE = pygame.USEREVENT
        pygame.time.set_timer(self.SPAWNPIPE, self.last_spawn_time)

    def setup_audio(self):
        pygame.mixer.music.load("UNDERTALE.wav")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        self.flap_sound.set_volume(0.3)
        self.hit_sound.set_volume(0.5)
        self.point_sound.set_volume(0.4)

    def check_collision(self):
        for top, bottom in self.pipe_manager.pipes:
            if self.bird.rect.colliderect(top) or self.bird.rect.colliderect(bottom):
                self.hit_sound.play()
                return False
        
        if self.bird.rect.top <= 0 or self.bird.rect.bottom >= SCREEN_HEIGHT:
            self.hit_sound.play()
            return False
            
        return True

    def update_score(self):
        for i, (top, bottom) in enumerate(self.pipe_manager.pipes):
            if not self.pipe_manager.passed[i] and top.centerx < self.bird.rect.centerx:
                self.score += 1
                self.point_sound.play()
                self.pipe_manager.passed[i] = True
                
                # Update kesulitan (spawn time)
                new_spawn_time = max(700, 1200 - self.score * 5)
                if new_spawn_time != self.last_spawn_time:
                    self.last_spawn_time = new_spawn_time
                    pygame.time.set_timer(self.SPAWNPIPE, int(self.last_spawn_time))

    def reset_game(self):
        self.game_active = True
        self.pipe_manager.clear()
        self.bird.reset()
        self.score = 0
        self.last_spawn_time = 1200
        pygame.time.set_timer(self.SPAWNPIPE, 1200)

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if self.game_active:
                            self.bird.flap()
                            self.flap_sound.play()
                        else:
                            self.reset_game()

                if event.type == self.SPAWNPIPE and self.game_active:
                    self.pipe_manager.create_pipe()

            # Logic
            self.screen.fill((135, 206, 235))
            
            if self.game_active:
                self.bird.apply_gravity()
                self.pipe_manager.move(self.score)
                self.game_active = self.check_collision()
                self.update_score()
            else:
                # Burung tetap jatuh saat game over
                if self.bird.rect.bottom < SCREEN_HEIGHT:
                    self.bird.apply_gravity()

            # Drawing
            self.pipe_manager.draw(self.screen)
            self.bird.animate(self.game_active)
            self.bird.draw(self.screen)
            
            # Score UI
            score_surface = self.font.render(str(int(self.score)), True, (255, 255, 255))
            self.screen.blit(score_surface, (180, 50))

            if not self.game_active:
                over_surf = self.font.render("Game Over", True, (255, 255, 255))
                retry_surf = self.font.render("Press Space to Restart", True, (255, 255, 255))
                self.screen.blit(over_surf, (130, 250))
                self.screen.blit(retry_surf, (50, 300))

            pygame.display.update()
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()