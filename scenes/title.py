import pygame
from settings import WIDTH, HEIGHT
from engine.scene_manager import Scene
from engine.ui import Button
from game.state import GameState
from scenes.intro import IntroScene 

class TitleScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        # Fuente para el texto del botón
        self.btn_font = pygame.font.SysFont("arial", 24, bold=True)

        # 1. Cargar el fondo (el que generaste con el título artístico incluido)
        try:
            self.bg = pygame.image.load("assets/images/title_bg.png").convert()
            self.bg = pygame.transform.smoothscale(self.bg, (WIDTH, HEIGHT))
        except Exception:
            # Color de respaldo por si falla la imagen (morado oscuro)
            self.bg = pygame.Surface((WIDTH, HEIGHT))
            self.bg.fill((45, 30, 60)) 

        # 2. Crear botón de "JUGAR"
        # Lo ubicamos centrado horizontalmente y cerca del fondo
        self.btn_play = Button(
            rect=(WIDTH // 2 - 100, HEIGHT - 150, 200, 60), # X, Y, Ancho, Alto
            text="JUGAR",
            font=self.btn_font,
            on_click=self.start_game
        )

    def start_game(self):
        # Inicializamos el estado del juego (estadísticas en 0)
        state = GameState()
        audio = None # (Aquí pasaríamos el sistema de audio si lo tuviéramos cargado en main)
        
        # INICIAR LA SECUENCIA: Vamos a la Intro -> Minijuego -> Bosque
        self.manager.replace(IntroScene(self.manager, state, audio))

    def handle_event(self, event):
        # Delegamos los eventos (clics, movimiento mouse) al botón
        self.btn_play.handle_event(event)

    def update(self, dt):
        pass

    def draw(self):
        # 1. Dibujar el fondo
        self.manager.screen.blit(self.bg, (0, 0))
        
        # 2. Dibujar el botón
        self.btn_play.draw(self.manager.screen)