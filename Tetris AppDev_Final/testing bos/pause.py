import pygame

class PauseMenu:
    def __init__(self, screen_width, screen_height, music_volume=0.5, sfx_volume=0.5):
        self.font = pygame.font.SysFont("Arial", 28, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 42, bold=True)
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Menu options
        self.options = ["Resume", "Music Volume", "SFX Volume", "Quit"]
        self.selected = 0

        # Volumes
        self.music_volume = music_volume
        self.sfx_volume = sfx_volume

    def draw_button(self, screen, text, x, y, width, height, selected, active_color, inactive_color):
        # Draw button background
        color = active_color if selected else inactive_color
        pygame.draw.rect(screen, color, (x, y, width, height), border_radius=10)

        # Draw text
        label = self.font.render(text, True, (255, 255, 255))
        screen.blit(label, (x + width // 2 - label.get_width() // 2,
                            y + height // 2 - label.get_height() // 2))

    def draw(self, screen):
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(150)  # Adjust transparency as needed
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        # Draw panel
        panel_width, panel_height = 300, 350
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(screen, (40, 40, 40), panel_rect, border_radius=12)
        pygame.draw.rect(screen, (200, 200, 200), panel_rect, 3, border_radius=12)

        # Title
        title = self.title_font.render("PAUSED", True, (255, 255, 255))
        screen.blit(title, (self.screen_width // 2 - title.get_width() // 2, panel_y + 20))

        # Button positions
        button_width, button_height = 220, 45
        start_y = panel_y + 80
        spacing = 60

        for i, option in enumerate(self.options):
            y = start_y + i * spacing
            selected = (i == self.selected)

            if option == "Resume":
                self.draw_button(screen, "RESUME", panel_x + 40, y, button_width, button_height,
                                 selected, (0, 150, 0), (80, 80, 80))

            elif option == "Music Volume":
                text = f"MUSIC VOL: {int(self.music_volume * 100)}%"
                self.draw_button(screen, text, panel_x + 40, y, button_width, button_height,
                                 selected, (100, 100, 200), (80, 80, 80))

            elif option == "SFX Volume":
                text = f"SFX VOL: {int(self.sfx_volume * 100)}%"
                self.draw_button(screen, text, panel_x + 40, y, button_width, button_height,
                                 selected, (200, 100, 100), (80, 80, 80))

            elif option == "Quit":
                self.draw_button(screen, "QUIT", panel_x + 40, y, button_width, button_height,
                                 selected, (150, 0, 0), (80, 80, 80))

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % len(self.options)

            elif event.key == pygame.K_LEFT:
                if self.options[self.selected] == "Music Volume":
                    self.music_volume = max(0, self.music_volume - 0.1)
                    pygame.mixer.music.set_volume(self.music_volume)
                elif self.options[self.selected] == "SFX Volume":
                    self.sfx_volume = max(0, self.sfx_volume - 0.1)

            elif event.key == pygame.K_RIGHT:
                if self.options[self.selected] == "Music Volume":
                    self.music_volume = min(1, self.music_volume + 0.1)
                    pygame.mixer.music.set_volume(self.music_volume)
                elif self.options[self.selected] == "SFX Volume":
                    self.sfx_volume = min(1, self.sfx_volume + 0.1)

            elif event.key == pygame.K_RETURN:
                if self.options[self.selected] == "Resume":
                    return "CONTINUE"
                elif self.options[self.selected] == "Quit":
                    return "QUIT"

        return None
