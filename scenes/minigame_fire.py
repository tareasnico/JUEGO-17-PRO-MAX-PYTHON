import pygame
from settings import WIDTH, HEIGHT
from engine.scene_manager import Scene
from engine.narrator import Narrator

class Log(pygame.sprite.Sprite):
    def __init__(self, x, y, img):
        super().__init__()
        self.image = img
        self.rect = self.image.get_rect(center=(x, y))
        self.start_pos = (x, y) 
        self.is_dragging = False
        self.in_place = False

class FireMiniGame(Scene):
    def __init__(self, manager, state, audio):
        super().__init__(manager)
        self.state = state
        self.audio = audio
        
        # --- CARGA DE IMÁGENES (Con avisos de error) ---
        print("--- CARGANDO MINIJUEGO FUEGO ---")
        try:
            # 1. Chimenea Apagada
            self.bg_off = pygame.image.load("assets/images/fireplace_off.png").convert()
            self.bg_off = pygame.transform.smoothscale(self.bg_off, (WIDTH, HEIGHT))
            print("Imagen fireplace_off cargada.")

            # 2. Chimenea Prendida
            self.bg_on = pygame.image.load("assets/images/fireplace_on.png").convert()
            self.bg_on = pygame.transform.smoothscale(self.bg_on, (WIDTH, HEIGHT))
            print("Imagen fireplace_on cargada.")
            
            # 3. Tronco
            log_original = pygame.image.load("assets/images/log_item.png").convert_alpha()
            # Ajustamos el tronco a un tamaño razonable
            self.log_img = pygame.transform.smoothscale(log_original, (120, 40))
            print("Imagen log_item cargada.")

        except FileNotFoundError as e:
            print(f"ERROR CRÍTICO: Faltan imágenes. {e}")
            # Fallback feo (solo para que no crashee si faltan archivos)
            self.bg_off = pygame.Surface((WIDTH, HEIGHT))
            self.bg_off.fill((30, 20, 20))
            self.bg_on = pygame.Surface((WIDTH, HEIGHT))
            self.bg_on.fill((200, 100, 0))
            self.log_img = pygame.Surface((100, 30))
            self.log_img.fill((139, 69, 19))

        # Estado inicial
        self.current_bg = self.bg_off
        self.is_lit = False
        self.end_timer = 0
        
        # Crear 3 troncos en el suelo (izquierda)
        self.logs = [
            Log(150, HEIGHT - 80, self.log_img),
            Log(250, HEIGHT - 120, self.log_img),
            Log(100, HEIGHT - 150, self.log_img)
        ]
        
        # Zona donde hay que tirar los troncos (Centro de pantalla aprox)
        self.fireplace_zone = pygame.Rect(WIDTH//2 - 100, HEIGHT//2, 200, 200)

        # Narrador
        self.font = pygame.font.SysFont("arial", 26)
        self.narrator = Narrator(self.font)
        self.narrator.say("Narrador: Arrastra la leña al hogar para calentarnos.")
        
        # Variables para arrastrar
        self.offset_x = 0
        self.offset_y = 0

    def update(self, dt):
        self.narrator.update(dt)
        
        # Si ya está prendido, esperamos un poco y terminamos
        if self.is_lit:
            self.end_timer += dt
            if self.end_timer > 4.0:
                # Importación local para evitar errores circulares
                from scenes.ending import EndingScene
                self.manager.replace(EndingScene(self.manager, self.state, self.audio))

    def handle_event(self, event):
        if self.is_lit:
            return 

        # --- LÓGICA DE ARRASTRAR (DRAG & DROP) ---
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: # Clic izquierdo
                
                # 1. Chequear si clicamos un tronco
                clicked_log = False
                for log in self.logs:
                    if not log.in_place and log.rect.collidepoint(event.pos):
                        log.is_dragging = True
                        self.offset_x = log.rect.x - event.pos[0]
                        self.offset_y = log.rect.y - event.pos[1]
                        clicked_log = True
                        break # Solo uno a la vez
                
                # 2. Si NO clicamos tronco, ver si clicamos chimenea para prender
                if not clicked_log:
                    logs_ready = sum(1 for l in self.logs if l.in_place)
                    if logs_ready == 3 and self.fireplace_zone.collidepoint(event.pos):
                        self.light_fire()

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                # Soltar tronco
                for log in self.logs:
                    if log.is_dragging:
                        log.is_dragging = False
                        
                        # ¿Cayó en la chimenea?
                        if self.fireplace_zone.colliderect(log.rect):
                            log.in_place = True
                            # Acomodarlo estéticamente en el centro
                            count = sum(1 for l in self.logs if l.in_place)
                            # Los apilamos un poco
                            log.rect.centerx = WIDTH // 2
                            log.rect.centery = HEIGHT - 200 - (count * 15)
                            
                            # Chequear victoria
                            if count == 3: # Si es el 3ro que ponemos
                                self.narrator.say("Narrador: Todo listo. Haz clic en la leña para encender.")
                        else:
                            # Si falló, vuelve al inicio
                            log.rect.center = log.start_pos

        elif event.type == pygame.MOUSEMOTION:
            # Mover tronco
            for log in self.logs:
                if log.is_dragging:
                    log.rect.x = event.pos[0] + self.offset_x
                    log.rect.y = event.pos[1] + self.offset_y

    def light_fire(self):
        self.is_lit = True
        self.current_bg = self.bg_on # ¡CAMBIO DE IMAGEN!
        self.narrator.say("Narrador: El fuego crepita alegremente.")

    def draw(self):
        # 1. Dibujar el fondo actual (Apagado o Prendido)
        self.manager.screen.blit(self.current_bg, (0, 0))
        
        # 2. Dibujar troncos
        # Solo dibujamos los troncos si el fuego NO está prendido.
        # (Asumimos que la imagen 'fireplace_on.png' ya tiene fuego y leña dibujada)
        if not self.is_lit:
            # Dibujar zona objetivo (opcional, para guiar al jugador)
            # pygame.draw.rect(self.manager.screen, (50, 0, 0, 50), self.fireplace_zone, 2)
            
            for log in self.logs:
                self.manager.screen.blit(log.image, log.rect)
        
        # 3. Narrador
        self.narrator.draw(self.manager.screen)