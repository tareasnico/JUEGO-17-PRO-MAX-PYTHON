import pygame
from settings import WIDTH, HEIGHT
from engine.scene_manager import Scene
from engine.narrator import Narrator
from engine.ui import Button

class GameOverWolfScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        
        # 1. FONDO (Puerta rota con lobo)
        try:
            self.bg = pygame.image.load("assets/images/door_broken.png").convert()
            self.bg = pygame.transform.smoothscale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((20, 0, 0)) # Rojo oscuro miedo

        self.font = pygame.font.SysFont("arial", 40, bold=True)
        self.narrator = Narrator(pygame.font.SysFont("arial", 26))
        
        # Botón para salir
        self.btn_quit = Button((WIDTH//2 - 100, HEIGHT - 100, 200, 50), "SALIR", pygame.font.SysFont("arial", 24), lambda: pygame.event.post(pygame.event.Event(pygame.QUIT)))

        self.narrator.say("Narrador: La puerta no resistió...")
        self.narrator.say("Narrador: Fin. El lobo te comió.")

    def update(self, dt):
        self.narrator.update(dt)

    def handle_event(self, event):
        if not self.narrator.is_busy():
            self.btn_quit.handle_event(event)

    def draw(self):
        self.manager.screen.blit(self.bg, (0, 0))
        self.narrator.draw(self.manager.screen)
        
        if not self.narrator.is_busy():
            # Texto grande de FIN
            txt = self.font.render("GAME OVER", True, (255, 0, 0))
            rect = txt.get_rect(center=(WIDTH//2, HEIGHT//2))
            self.manager.screen.blit(txt, rect)
            
            self.btn_quit.draw(self.manager.screen)