import pygame
import math
import random

class AvatarHUD:
    def __init__(self, width=600, height=600):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("KAAL HUD")
        self.state = "IDLE"
        self.status_text = "System Ready"
        self.font = pygame.font.SysFont("consolas", 24, bold=True)
        
        self.center = (self.width // 2, self.height // 2 - 30)
        self.angle = 0
        
    def update_state(self, state, status_text):
        self.state = state
        self.status_text = status_text
        
    def draw(self):
        # Dark blue/black futuristic background
        self.screen.fill((5, 10, 20))
        self.angle += 2
        
        t = pygame.time.get_ticks() / 1000.0
        
        if self.state == "IDLE":
            # Gentle breathing pulse
            pulse = (math.sin(t * 3) + 1) / 2
            radius = 80 + int(10 * pulse)
            pygame.draw.circle(self.screen, (0, 150, 200), self.center, radius, 2)
            pygame.draw.circle(self.screen, (0, 100, 150), self.center, radius - 10, 4)
            
        elif self.state == "LISTENING":
            # High-energy cyan pulse
            pulse = (math.sin(t * 15) + 1) / 2
            radius = 90 + int(20 * pulse)
            pygame.draw.circle(self.screen, (0, 255, 255), self.center, radius, 3)
            pygame.draw.circle(self.screen, (0, 200, 255), self.center, radius - 20)
            
        elif self.state == "THINKING":
            # Rotating orange/cyan geometric rings
            for i in range(3):
                ring_radius = 80 + i * 20
                rect = pygame.Rect(self.center[0] - ring_radius, self.center[1] - ring_radius, ring_radius*2, ring_radius*2)
                # Alternate rotation speeds and directions
                start_angle = math.radians((self.angle * (i + 1)) if i % 2 == 0 else (-self.angle * 2))
                end_angle = start_angle + math.pi * 1.5
                color = (255, 150, 0) if i % 2 == 0 else (0, 255, 255)
                pygame.draw.arc(self.screen, color, rect, start_angle, end_angle, 6 - i)
                
        elif self.state == "SPEAKING":
            # Soundwave frequency bars bouncing in sync
            bars = 15
            for i in range(bars):
                # Randomize height to simulate frequency bars
                bar_h = random.randint(20, 120)
                x = self.center[0] - 140 + i * 20
                y = self.center[1] - bar_h // 2
                pygame.draw.rect(self.screen, (0, 255, 255), (x, y, 10, bar_h))
                
        # Draw status text below the orb
        text_surface = self.font.render(self.status_text, True, (0, 255, 255))
        text_rect = text_surface.get_rect(center=(self.width // 2, self.height - 50))
        self.screen.blit(text_surface, text_rect)
        
        pygame.display.flip()
        
    def check_events(self):
        """Processes pygame events and returns False if quit is requested."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True
