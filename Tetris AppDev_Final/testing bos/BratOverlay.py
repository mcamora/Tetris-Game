import pygame

class BratOverlay:
    def __init__(self, screen_width, screen_height, lyric_text="This lyric slaps 💚", font_size=40):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.font = pygame.font.Font(None, font_size)
        self.lyric_text = lyric_text
        self.visible = True

    def draw(self, screen):
        if not self.visible:
            return

        # Render lyric text (centered at the bottom, TikTok style)
        text_surface = self.font.render(self.lyric_text, True, (0, 255, 0))  # Brat green
        text_rect = text_surface.get_rect(center=(self.screen_width // 2, self.screen_height - 80))

        # Semi-transparent black background behind text
        bg_rect = text_rect.inflate(40, 20)
        overlay_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        overlay_surface.fill((0, 0, 0, 180))  # Black w/ transparency
        screen.blit(overlay_surface, bg_rect.topleft)

        # Draw lyric text
        screen.blit(text_surface, text_rect)
