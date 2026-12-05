import pygame

class MusicOverlay:
    def __init__(self, screen_width, screen_height, font_size=24):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.font = pygame.font.Font(None, font_size)  # Default pygame font
        self.current_song = None
        self.current_artist = None
        self.visible = True  # Toggle overlay on/off if needed

    def set_song(self, song_name, artist_name=None):
        """Update the overlay to show the current song"""
        self.current_song = song_name
        self.current_artist = artist_name
        
    def draw(self, screen):
        """Draw the overlay at the top of the screen"""
        if self.visible and self.current_song:
            display_text = f"Now Playing: {self.current_song}"
            if self.current_artist:
                display_text += f" - {self.current_artist}"

            text_surface = self.font.render(display_text, True, (255, 255, 255))
            text_rect = text_surface.get_rect(midtop=(self.screen_width // 2, 10))

            bg_rect = text_rect.inflate(30, 10)
            pygame.draw.rect(screen, (0, 0, 0), bg_rect, border_radius=10)
            pygame.draw.rect(screen, (100, 100, 255), bg_rect, 2, border_radius=10)

            screen.blit(text_surface, text_rect)
            
