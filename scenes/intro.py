import pygame
import json
from settings import WIDTH, HEIGHT
from engine.scene_manager import Scene
from engine.narrator import Narrator
from scenes.minigame_catch import CatchMiniGame 

class IntroScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        
        # --- CARGAR FONDO DE LA INTRO ---
        try:
            self.bg = pygame.image.load("assets/images/intro_bg.png").convert()
            self.bg = pygame.transform.smoothscale(self.bg, (WIDTH, HEIGHT))
        except Exception:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((20, 10, 30)) # Color respaldo

        self.font = pygame.font.SysFont("arial", 26)
        self.narrator = Narrator(self.font)
        
        with open("narrative/script.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            self.lines = data["intro_sequence"]["lines"]
            
        self.started = False

    def on_enter(self):
        if not self.started:
            for line in self.lines:
                self.narrator.say(line)
            self.started = True

    def handle_event(self, event):
        pass

    def update(self, dt):
        self.narrator.update(dt)
        
        # Cuando el narrador termina, vamos al juego de atrapar ramas
        if self.started and not self.narrator.is_busy():
            self.manager.replace(CatchMiniGame(self.manager, self.state, self.audio))

    def draw(self):
        self.manager.screen.blit(self.bg, (0, 0))
        self.narrator.draw(self.manager.screen)