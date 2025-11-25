import pygame
import random
from settings import WIDTH, HEIGHT
from engine.scene_manager import Scene
# BORRAMOS las importaciones de FireMiniGame y WolfAttackGame de aquí

class RunMiniGame(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        
        self.font_big = pygame.font.SysFont("arial", 40, bold=True)
        self.font = pygame.font.SysFont("arial", 30, bold=True)
        self.info_font = pygame.font.SysFont("arial", 20)

        # 1. CARGAR FONDO
        try:
            self.bg = pygame.image.load("assets/images/runner_bg.png").convert()
            self.bg = pygame.transform.smoothscale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((80, 90, 110))

        self.bg_x = 0
        self.scroll_speed = 5

        # 2. JUGADOR
        try:
            img = pygame.image.load("assets/images/hero_idle.png").convert_alpha()
            self.player_img = pygame.transform.smoothscale(img, (70, 100))
        except:
            self.player_img = pygame.Surface((50, 100))
            self.player_img.fill((255, 100, 150))
            
        self.player_rect = self.player_img.get_rect(midbottom=(100, HEIGHT - 50))
        
        self.velocity_y = 0
        self.is_jumping = False
        self.gravity = 0.8
        self.jump_power = -15
        self.ground_y = HEIGHT - 50 

        # 3. OBSTÁCULOS
        self.obstacles = []
        self.spawn_timer = 0
        self.game_speed = 7 
        
        try:
            self.obs_img = pygame.image.load("assets/images/snowball.png").convert_alpha()
            self.obs_img = pygame.transform.smoothscale(self.obs_img, (50, 50))
        except:
            self.obs_img = None 

        # 4. ESTADO
        self.game_active = False 
        self.time_left = 20.0
        self.lives = 3
        self.hit_timer = 0

    def reset_game(self):
        self.lives = 3
        self.time_left = 20.0
        self.obstacles = []
        self.player_rect.midbottom = (100, HEIGHT - 50)
        self.game_active = False 

    def update(self, dt):
        keys = pygame.key.get_pressed()

        if not self.game_active:
            if keys[pygame.K_SPACE]:
                pygame.time.delay(200) 
                self.game_active = True
            return

        self.bg_x -= self.scroll_speed
        if self.bg_x <= -WIDTH:
            self.bg_x = 0

        self.time_left -= dt
        if self.time_left <= 0:
            self.win_game()
            return

        if self.hit_timer > 0:
            self.hit_timer -= dt

        if keys[pygame.K_SPACE] and not self.is_jumping:
            self.velocity_y = self.jump_power
            self.is_jumping = True
            
        self.velocity_y += self.gravity
        self.player_rect.y += self.velocity_y

        if self.player_rect.bottom >= self.ground_y:
            self.player_rect.bottom = self.ground_y
            self.is_jumping = False
            self.velocity_y = 0

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            obs_rect = pygame.Rect(WIDTH + 50, self.ground_y - 40, 40, 40)
            self.obstacles.append(obs_rect)
            self.spawn_timer = random.uniform(1.2, 2.0)

        for obs in self.obstacles[:]:
            obs.x -= self.game_speed
            hitbox = self.player_rect.inflate(-30, -30)
            if hitbox.colliderect(obs):
                self.obstacles.remove(obs)
                if self.hit_timer <= 0:
                    self.lives -= 1
                    self.hit_timer = 0.5 
                    if self.lives <= 0:
                        self.reset_game()
            if obs.right < 0:
                self.obstacles.remove(obs)

    def win_game(self):
        bondad = self.state.stats.get("bondad", 0)
        
        if bondad > 0:
            # --- IMPORTACIÓN LOCAL (Solución al error) ---
            from scenes.minigame_fire import FireMiniGame
            self.manager.replace(FireMiniGame(self.manager, self.state, self.audio))
        else:
            # --- IMPORTACIÓN LOCAL (Solución al error) ---
            from scenes.minigame_wolf import WolfAttackGame
            self.manager.replace(WolfAttackGame(self.manager, self.state, self.audio))

    def draw(self):
        self.manager.screen.blit(self.bg, (self.bg_x, 0))
        self.manager.screen.blit(self.bg, (self.bg_x + WIDTH, 0))
        
        if self.hit_timer > 0:
            tinted = self.player_img.copy()
            tinted.fill((255, 50, 50, 100), special_flags=pygame.BLEND_MULT)
            self.manager.screen.blit(tinted, self.player_rect)
        else:
            self.manager.screen.blit(self.player_img, self.player_rect)
        
        for obs in self.obstacles:
            if self.obs_img:
                self.manager.screen.blit(self.obs_img, obs)
            else:
                pygame.draw.circle(self.manager.screen, (240, 240, 255), obs.center, 20)

        dist_text = self.font.render(f"Casa: {int(self.time_left)}s", True, (255, 255, 255))
        lives_text = self.font.render(f"Salud: {'♥' * self.lives}", True, (255, 100, 100))
        self.manager.screen.blit(dist_text, (20, 20))
        self.manager.screen.blit(lives_text, (20, 60))

        if not self.game_active:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200)) 
            self.manager.screen.blit(overlay, (0, 0))

            if self.lives == 0:
                title_txt = "¡TE CONGELASTE!"
                color_title = (100, 200, 255)
            else:
                title_txt = "¡LA VENTISCA!"
                color_title = (255, 200, 100)

            title = self.font_big.render(title_txt, True, color_title)
            goal = self.font.render("Esquiva las bolas de nieve", True, (255, 255, 255))
            controls = self.info_font.render("ESPACIO para saltar", True, (200, 200, 200))
            start_msg = self.font.render("- Presiona ESPACIO para correr -", True, (100, 255, 100))

            self.manager.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 80))
            self.manager.screen.blit(goal, (WIDTH//2 - goal.get_width()//2, HEIGHT//2 - 20))
            self.manager.screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT//2 + 20))
            self.manager.screen.blit(start_msg, (WIDTH//2 - start_msg.get_width()//2, HEIGHT//2 + 100))