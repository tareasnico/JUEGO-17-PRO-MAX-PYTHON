import pygame
import json
from settings import WIDTH, HEIGHT, PALETTE
from engine.scene_manager import Scene
from engine.narrator import Narrator
from engine.ui import Button

class EndingScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        
        # Fondo (reutilizamos intro o uno nuevo)
        try:
            self.bg = pygame.image.load("assets/images/intro_bg.png").convert()
            self.bg = pygame.transform.smoothscale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((20, 10, 30))

        self.font = pygame.font.SysFont("arial", 26)
        self.narrator = Narrator(self.font)
        
        # Botón para salir o reiniciar
        self.btn_quit = Button((WIDTH//2 - 100, HEIGHT - 100, 200, 50), "SALIR", self.font, lambda: pygame.event.post(pygame.event.Event(pygame.QUIT)))

        # Cargar textos
        with open("narrative/script.json", "r", encoding="utf-8") as f:
            script = json.load(f)
            self.endings = script["ending_sequence"]

    def on_enter(self):
        # Decidir final basado en estadísticas
        bondad = self.state.stats.get("bondad", 0)
        sobrevivio_lobo = self.state.flags.get("wolf_survived", False)

        lines = []
        if bondad > 0:
            # Final Bueno
            lines = self.endings["good"]
        else:
            # Final Neutral/Malo (Pragmatismo)
            if sobrevivio_lobo:
                lines = self.endings["neutral"]
                lines.append("Narrador: Cerraste la puerta justo a tiempo.")
            else:
                lines = self.endings["neutral"]

        for line in lines:
            self.narrator.say(line)

    def update(self, dt):
        self.narrator.update(dt)

    def handle_event(self, event):
        # Solo mostrar botón al final
        if not self.narrator.is_busy():
            self.btn_quit.handle_event(event)

    def draw(self):
        self.manager.screen.blit(self.bg, (0, 0))
        self.narrator.draw(self.manager.screen)
        
        if not self.narrator.is_busy():
            self.btn_quit.draw(self.manager.screen)