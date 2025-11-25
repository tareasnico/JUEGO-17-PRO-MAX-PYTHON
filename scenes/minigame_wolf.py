import pygame
import random
from settings import WIDTH, HEIGHT
from engine.scene_manager import Scene
from engine.narrator import Narrator

class TargetMark:
    def __init__(self, x, y, img):
        self.rect = img.get_rect(center=(x, y))
        self.image = img
        self.lifetime = 1.5 # Segundos antes de hacer daño
        self.age = 0

class WolfAttackGame(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        
        # 1. CARGAR IMÁGENES
        print("--- CARGANDO ATAQUE LOBO NARRATIVO ---")
        try:
            self.bg = pygame.image.load("assets/images/door_closed.png").convert()
            self.bg = pygame.transform.smoothscale(self.bg, (WIDTH, HEIGHT))
            
            claw_img = pygame.image.load("assets/images/claw_mark.png").convert_alpha()
            self.claw_img = pygame.transform.smoothscale(claw_img, (60, 60))
        except Exception as e:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((50, 30, 20))
            self.claw_img = pygame.Surface((50, 50))
            self.claw_img.fill((255, 0, 0))

        # Fuentes
        self.font = pygame.font.SysFont("arial", 24)
        self.font_big = pygame.font.SysFont("arial", 40, bold=True)
        self.font_instr = pygame.font.SysFont("arial", 20)
        
        self.narrator = Narrator(self.font)
        
        # LÓGICA DE ESTADOS
        # Estados: 'intro', 'playing', 'victory'
        self.game_state = 'intro' 
        
        # Variables de juego
        self.door_health = 100
        self.time_survived = 0
        self.time_goal = 15.0 
        self.targets = [] 
        self.spawn_timer = 0
        self.door_area = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 - 200, 300, 400)

        # INICIAR NARRATIVA DE ENTRADA
        self.narrator.say("Narrador: Llegaste a casa y cerraste de un portazo...")
        self.narrator.say("Narrador: Pero escuchas rasguños violentos en la madera.")
        self.narrator.say("Narrador: ¡El lobo intenta entrar!")

    def update(self, dt):
        self.narrator.update(dt)

        # --- FASE 1: INTRODUCCIÓN ---
        if self.game_state == 'intro':
            # Esperamos a que el jugador presione ESPACIO (ver handle_event)
            # No pasa nada aquí, solo se actualiza el narrador
            return

        # --- FASE 2: JUGANDO ---
        elif self.game_state == 'playing':
            
            # Timer de Victoria
            self.time_survived += dt
            if self.time_survived >= self.time_goal:
                self.start_victory_sequence()
                return

            # Generar Puntos
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                x = random.randint(self.door_area.left, self.door_area.right)
                y = random.randint(self.door_area.top, self.door_area.bottom)
                new_target = TargetMark(x, y, self.claw_img)
                self.targets.append(new_target)
                
                # Dificultad progresiva
                difficulty = 1.0 - (self.time_survived / self.time_goal) * 0.5
                self.spawn_timer = random.uniform(0.5, 1.0) * difficulty

            # Actualizar Puntos
            for target in self.targets[:]:
                target.age += dt
                if target.age >= target.lifetime:
                    self.door_health -= 15
                    self.targets.remove(target)
                    print(f"¡Daño! Puerta al {self.door_health}%")
                    if self.door_health <= 0:
                        self.lose_game()

        # --- FASE 3: VICTORIA / TRANSICIÓN ---
        elif self.game_state == 'victory':
            # Esperamos a que el narrador termine de hablar la frase final
            if not self.narrator.is_busy():
                # CAMBIAR DE ESCENA A LA CHIMENEA
                from scenes.minigame_fire import FireMiniGame
                self.manager.replace(FireMiniGame(self.manager, self.state, self.audio))

    def handle_event(self, event):
        # --- INPUT EN FASE INTRO ---
        if self.game_state == 'intro':
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                # Empezar el juego real
                self.game_state = 'playing'
                self.narrator.clear() # Limpiamos texto anterior
                self.narrator.say("Narrador: ¡Bloquea las marcas rojas!")

        # --- INPUT EN FASE JUGANDO ---
        elif self.game_state == 'playing':
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                hit = False
                for target in self.targets[:]:
                    if target.rect.collidepoint(event.pos):
                        self.targets.remove(target)
                        hit = True
                        break

    def start_victory_sequence(self):
        """Se llama cuando sobrevives el tiempo"""
        self.game_state = 'victory'
        self.targets = [] # Limpiar pantalla
        self.narrator.clear()
        
        # NARRACIÓN FINAL QUE PEDISTE
        self.narrator.say("Narrador: Los rasguños cesaron. El lobo se ha cansado.")
        self.narrator.say("Narrador: Finalmente, a salvo... Es hora de encender la chimenea.")

    def lose_game(self):
        # Importación local
        from scenes.game_over_wolf import GameOverWolfScene
        self.manager.replace(GameOverWolfScene(self.manager, self.state, self.audio))

    def draw(self):
        # 1. Fondo
        self.manager.screen.blit(self.bg, (0, 0))
        
        # 2. Elementos del Juego (solo si estamos jugando)
        if self.game_state == 'playing':
            for target in self.targets:
                self.manager.screen.blit(target.image, target.rect)
                # Barrita de tiempo del objetivo
                ratio = 1.0 - (target.age / target.lifetime)
                bar_w = target.rect.width * ratio
                pygame.draw.rect(self.manager.screen, (255, 0, 0), (target.rect.x, target.rect.y - 5, bar_w, 3))

            # Barra de Salud Puerta
            pygame.draw.rect(self.manager.screen, (50, 0, 0), (20, 20, 200, 20))
            health_w = (self.door_health / 100.0) * 200
            if self.door_health > 0:
                color = (0, 255, 0) if self.door_health > 50 else (255, 100, 0)
                pygame.draw.rect(self.manager.screen, color, (20, 20, health_w, 20))
            pygame.draw.rect(self.manager.screen, (255, 255, 255), (20, 20, 200, 20), 2)
            
            # Tiempo
            timeLeft = max(0, int(self.time_goal - self.time_survived))
            txt = self.font.render(f"Aguanta: {timeLeft}s", True, (255, 255, 255))
            self.manager.screen.blit(txt, (20, 50))

        # 3. PANTALLA DE INSTRUCCIONES (Solo en Intro)
        if self.game_state == 'intro':
            # Oscurecer fondo
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200)) 
            self.manager.screen.blit(overlay, (0, 0))

            title = self.font_big.render("¡EL LOBO TE SIGUIÓ!", True, (255, 100, 100))
            instr = self.font.render("Haz clic en las marcas rojas para reforzar la puerta", True, (255, 255, 255))
            start_txt = self.font_big.render("- ESPACIO para defenderte -", True, (100, 255, 100))
            
            self.manager.screen.blit(title, title.get_rect(center=(WIDTH//2, HEIGHT//2 - 60)))
            self.manager.screen.blit(instr, instr.get_rect(center=(WIDTH//2, HEIGHT//2)))
            self.manager.screen.blit(start_txt, start_txt.get_rect(center=(WIDTH//2, HEIGHT//2 + 80)))

        # 4. Narrador (Siempre al final)
        self.narrator.draw(self.manager.screen)