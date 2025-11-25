import pygame
from settings import PALETTE

class Button:
    def __init__(self, rect, text, font, on_click, text_color=(255, 255, 255)):
        # Rectángulo base
        self.original_rect = pygame.Rect(rect)
        self.rect = self.original_rect.copy()
        
        self.text = text
        self.font = font
        self.on_click = on_click
        self.text_color = text_color
        
        self.hover = False
        self.pressed = False
        
        # Intentar cargar la "Skin" (imagen) del botón
        self.image = None
        try:
            raw_img = pygame.image.load("assets/images/ui_button.png").convert_alpha()
            # Escalar la imagen al tamaño del botón
            self.image = pygame.transform.smoothscale(raw_img, (self.rect.w, self.rect.h))
        except Exception:
            self.image = None

    def handle_event(self, event, audio=None):
        if event.type == pygame.MOUSEMOTION:
            # Detectar si el mouse está encima
            was_hover = self.hover
            self.hover = self.rect.collidepoint(event.pos)
            
            # Opcional: Sonido al entrar (hover)
            # if self.hover and not was_hover and audio:
            #     audio.play_hover()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hover:
                self.pressed = True
                # Efecto visual: Achicar un poco al presionar
                self.rect.y += 4 

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.pressed:
                self.pressed = False
                self.rect.y -= 4 # Volver a posición
                
                if self.hover:
                    if audio:
                        # audio.play_click() # Descomentar si tienes sonido
                        pass
                    if self.on_click:
                        self.on_click()

    def draw(self, surf):
        # 1. Animación de HOVER (Crecer)
        # Calculamos el tamaño objetivo
        target_w = self.original_rect.w + (10 if self.hover else 0)
        target_h = self.original_rect.h + (6 if self.hover else 0)
        
        # Centrar el rectángulo al crecer
        self.rect.width = target_w
        self.rect.height = target_h
        self.rect.center = self.original_rect.center

        # 2. Dibujar SOMBRA (solo si no estamos usando imagen con sombra propia)
        if not self.image:
            shadow_rect = self.rect.copy()
            shadow_rect.y += 4
            pygame.draw.rect(surf, (0, 0, 0, 80), shadow_rect, border_radius=12)

        # 3. Dibujar FONDO DEL BOTÓN
        if self.image:
            # Si tenemos imagen, la escalamos al tamaño actual (animado)
            scaled_img = pygame.transform.smoothscale(self.image, (self.rect.w, self.rect.h))
            
            # Si hay hover, la aclaramos un poco (efecto brillo)
            if self.hover:
                tinted = scaled_img.copy()
                tinted.fill((30, 30, 30), special_flags=pygame.BLEND_RGB_ADD)
                surf.blit(tinted, self.rect)
            else:
                surf.blit(scaled_img, self.rect)
        else:
            # Si NO hay imagen, dibujamos un rectángulo moderno
            color = PALETTE.get("accent", (200, 100, 100))
            if self.hover:
                # Hacer el color más brillante matemáticamente
                color = tuple(min(c + 30, 255) for c in color)
            
            pygame.draw.rect(surf, color, self.rect, border_radius=12)
            pygame.draw.rect(surf, (255, 255, 255), self.rect, width=2, border_radius=12)

        # 4. Dibujar TEXTO
        # Sombra del texto
        shadow_txt = self.font.render(self.text, True, (0, 0, 0))
        shadow_rect = shadow_txt.get_rect(center=(self.rect.centerx + 1, self.rect.centery + 1))
        surf.blit(shadow_txt, shadow_rect)

        # Texto principal
        txt_surf = self.font.render(self.text, True, self.text_color)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surf.blit(txt_surf, txt_rect)