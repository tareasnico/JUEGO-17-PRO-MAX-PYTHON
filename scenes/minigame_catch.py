import pygame
import random
from settings import WIDTH, HEIGHT
from engine.scene_manager import Scene
# BORRAMOS: from scenes.forest import ForestScene (Causa del error)

class CatchMiniGame(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        
        self.font_big = pygame.font.SysFont("arial", 40, bold=True)
        self.font = pygame.font.SysFont("arial", 30, bold=True)
        self.info_font = pygame.font.SysFont("arial", 20)

        # 1. CARGAR FONDO
        try:
            self.bg = pygame.image.load("assets/images/minigame_bg.png").convert()
            self.bg = pygame.transform.smoothscale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((100, 120, 150))

        # 2. LÓGICA DEL JUEGO
        self.score = 0
        self.target_score = 5 
        self.items = [] 
        self.spawn_timer = 0
        self.fall_speed = 200  
        self.game_active = False 

        # 3. CARGAR PERSONAJE
        try:
            original_img = pygame.image.load("assets/images/hero_idle.png").convert_alpha()
            base_height = 120
            ratio = base_height / original_img.get_height()
            new_width = int(original_img.get_width() * ratio)
            original_img = pygame.transform.smoothscale(original_img, (new_width, base_height))
            self.img_right = original_img
            self.img_left = pygame.transform.flip(original_img, True, False)
        except Exception:
            self.img_right = pygame.Surface((50, 100))
            self.img_right.fill((255, 100, 150))
            self.img_left = self.img_right

        self.image = self.img_right
        self.facing_right = True
        self.player_rect = self.image.get_rect()
        self.player_rect.centerx = WIDTH // 2
        self.player_rect.bottom = HEIGHT - 30
        self.player_speed = 400 

        # 4. CARGAR RAMA
        try:
            self.branch_img = pygame.image.load("assets/images/branch.png").convert_alpha()
            self.branch_img = pygame.transform.scale(self.branch_img, (50, 50))
        except:
            self.branch_img = None

    def update(self, dt):
        keys = pygame.key.get_pressed()

        if not self.game_active:
            if keys[pygame.K_SPACE]:
                pygame.time.delay(200)
                self.game_active = True
            return

        # Movimiento
        if keys[pygame.K_LEFT]:
            self.player_rect.x -= self.player_speed * dt
            if self.facing_right:
                self.image = self.img_left
                self.facing_right = False
        if keys[pygame.K_RIGHT]:
            self.player_rect.x += self.player_speed * dt
            if not self.facing_right:
                self.image = self.img_right
                self.facing_right = True

        if self.player_rect.left < 0: self.player_rect.left = 0
        if self.player_rect.right > WIDTH: self.player_rect.right = WIDTH

        # Ramas
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            item_rect = pygame.Rect(random.randint(20, WIDTH-20), -50, 50, 50)
            self.items.append(item_rect)
            self.spawn_timer = 1.2 

        for item in self.items[:]:
            item.y += self.fall_speed * dt 
            if item.colliderect(self.player_rect):
                self.score += 1
                self.items.remove(item)
            elif item.top > HEIGHT:
                self.items.remove(item)

        # Victoria
        if self.score >= self.target_score:
            # --- IMPORTACIÓN LOCAL (Solución al error) ---
            from scenes.forest import ForestScene
            self.manager.replace(ForestScene(self.manager, self.state, self.audio))

    def draw(self):
        self.manager.screen.blit(self.bg, (0, 0))
        self.manager.screen.blit(self.image, self.player_rect)
        for item in self.items:
            if self.branch_img:
                self.manager.screen.blit(self.branch_img, item)
            else:
                pygame.draw.rect(self.manager.screen, (101, 67, 33), item)

        score_text = self.font.render(f"Leña: {self.score}/{self.target_score}", True, (255, 255, 255))
        self.manager.screen.blit(score_text, (20, 20))

        if not self.game_active:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180)) 
            self.manager.screen.blit(overlay, (0, 0))
            title = self.font_big.render("RECOLECCIÓN", True, (255, 200, 100))
            goal = self.font.render(f"Objetivo: Atrapa {self.target_score} ramas", True, (255, 255, 255))
            controls = self.info_font.render("Usa las FLECHAS IZQ/DER para moverte", True, (200, 200, 200))
            start_msg = self.font.render("- Presiona ESPACIO para empezar -", True, (100, 255, 100))
            
            self.manager.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 80))
            self.manager.screen.blit(goal, (WIDTH//2 - goal.get_width()//2, HEIGHT//2 - 20))
            self.manager.screen.blit(controls, (WIDTH//2 - controls.get_width()//2, HEIGHT//2 + 20))
            self.manager.screen.blit(start_msg, (WIDTH//2 - start_msg.get_width()//2, HEIGHT//2 + 100))