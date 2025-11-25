import pygame
import json
from settings import WIDTH, HEIGHT
from engine.scene_manager import Scene
from engine.narrator import Narrator
from engine.ui import Button
# NOTA: Quitamos "from scenes.minigame_run import RunMiniGame" de aquí para evitar el error

class ForestScene(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        self.font = pygame.font.SysFont("arial", 22)
        self.narrator = Narrator(pygame.font.SysFont("arial", 26))

        # 1. FONDO
        try:
            self.bg = pygame.image.load("assets/images/minigame_bg.png").convert()
            self.bg = pygame.transform.smoothscale(self.bg, (WIDTH, HEIGHT))
        except:
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((50, 60, 80))

        # 2. RETRATOS
        try:
            img = pygame.image.load("assets/images/portrait_girl.png").convert_alpha()
            h = 400
            ratio = h / img.get_height()
            w = int(img.get_width() * ratio)
            self.p_girl = pygame.transform.smoothscale(img, (w, h))
        except:
            self.p_girl = pygame.Surface((200, 400))
            self.p_girl.fill((200, 100, 100))
        self.rect_girl = self.p_girl.get_rect(bottomleft=(50, HEIGHT))

        try:
            img = pygame.image.load("assets/images/portrait_wolf.png").convert_alpha()
            h = 400
            ratio = h / img.get_height()
            w = int(img.get_width() * ratio)
            self.p_wolf = pygame.transform.smoothscale(img, (w, h))
        except:
            self.p_wolf = pygame.Surface((200, 400))
            self.p_wolf.fill((100, 100, 200))
        self.rect_wolf = self.p_wolf.get_rect(bottomright=(WIDTH - 50, HEIGHT))

        # Lógica de diálogo
        with open("narrative/script.json", "r", encoding="utf-8") as f:
            self.script = json.load(f)
            
        self.decision_active = False
        self.ui_buttons = []
        
        # Iniciar intro
        self.load_sequence("forest_intro")
        self.phase = "intro" 

    def load_sequence(self, key):
        for line in self.script[key]["lines"]:
            self.narrator.say(line)

    def update(self, dt):
        self.narrator.update(dt)

        # MAQUINA DE ESTADOS
        if not self.narrator.is_busy() and not self.decision_active:
            
            if self.phase == "intro":
                self.phase = "encounter"
                self.load_sequence("npc_encounter")
            
            elif self.phase == "encounter":
                self.start_decision()
            
            elif self.phase == "after":
                # --- AQUÍ ESTÁ EL TRUCO: Importación Local ---
                # Importamos solo cuando se necesita para evitar el error circular
                from scenes.minigame_run import RunMiniGame 
                self.manager.replace(RunMiniGame(self.manager, self.state, self.audio))

    def start_decision(self):
        self.phase = "decision"
        self.decision_active = True
        self.narrator.say("Narrador: ¿Qué harás?") 

        def on_give():
            self.state.add("bondad", 1)
            self.narrator.say(self.script["decision_response"]["give_wood"])
            self.finish_decision()

        def on_keep():
            self.state.add("pragmatismo", 1)
            self.narrator.say(self.script["decision_response"]["keep_wood"])
            self.finish_decision()

        btn_give = Button((WIDTH//2 - 220, HEIGHT//2 - 50, 200, 60), "Dar rama", self.font, on_give)
        btn_keep = Button((WIDTH//2 + 20, HEIGHT//2 - 50, 200, 60), "Guardarla", self.font, on_keep)
        self.ui_buttons = [btn_give, btn_keep]

    def finish_decision(self):
        self.decision_active = False
        self.ui_buttons = []
        self.phase = "after"

    def handle_event(self, event):
        if self.decision_active:
            for btn in self.ui_buttons:
                btn.handle_event(event, self.audio)

    def draw(self):
        self.manager.screen.blit(self.bg, (0, 0))

        current_text = self.narrator.active
        show_girl = False
        show_wolf = False

        if current_text:
            if "Niña:" in current_text: show_girl = True
            elif "Lobo:" in current_text: show_wolf = True
        
        if show_girl: self.manager.screen.blit(self.p_girl, self.rect_girl)
        if show_wolf: self.manager.screen.blit(self.p_wolf, self.rect_wolf)

        for btn in self.ui_buttons: btn.draw(self.manager.screen)
        self.narrator.draw(self.manager.screen)