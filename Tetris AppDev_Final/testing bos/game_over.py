import pygame
import json
import os

class GameOverOverlay:
    def __init__(self, screen_width, screen_height, score):
        self.font = pygame.font.SysFont("Arial", 28, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 42, bold=True)
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.score = score

        # Load high scores
        self.high_scores = self.load_high_scores()
        self.is_high_score = self.score > min(self.high_scores) if self.high_scores else True

        # Menu options
        self.options = ["Retry", "Home"]
        self.selected = 0

    def load_high_scores(self):
        """Load high scores from file"""
        try:
            if os.path.exists('high_scores.json'):
                with open('high_scores.json', 'r') as f:
                    return json.load(f)
        except:
            pass
        return [10000, 7500, 5000, 2500, 1000]

    def save_high_scores(self):
        """Save high scores to file if new high score"""
        if self.is_high_score:
            self.high_scores.append(self.score)
            self.high_scores.sort(reverse=True)
            self.high_scores = self.high_scores[:5]  # Keep top 5
            try:
                with open('high_scores.json', 'w') as f:
                    json.dump(self.high_scores, f)
            except:
                pass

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
        panel_width, panel_height = 300, 300
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(screen, (40, 40, 40), panel_rect, border_radius=12)
        pygame.draw.rect(screen, (200, 200, 200), panel_rect, 3, border_radius=12)

        # Title
        title = self.title_font.render("GAME OVER", True, (255, 255, 255))
        screen.blit(title, (self.screen_width // 2 - title.get_width() // 2, panel_y + 20))

        # Score
        score_text = self.font.render(f"Score: {self.score}", True, (255, 255, 255))
        screen.blit(score_text, (self.screen_width // 2 - score_text.get_width() // 2, panel_y + 80))

        # High Score
        high_score = max(self.high_scores) if self.high_scores else 0
        high_text = self.font.render(f"High Score: {high_score}", True, (255, 255, 255))
        screen.blit(high_text, (self.screen_width // 2 - high_text.get_width() // 2, panel_y + 110))

        # Button positions
        button_width, button_height = 220, 45
        start_y = panel_y + 160
        spacing = 60

        for i, option in enumerate(self.options):
            y = start_y + i * spacing
            selected = (i == self.selected)

            if option == "Retry":
                self.draw_button(screen, "RETRY", panel_x + 40, y, button_width, button_height,
                                 selected, (0, 150, 0), (80, 80, 80))

            elif option == "Home":
                self.draw_button(screen, "HOME", panel_x + 40, y, button_width, button_height,
                                 selected, (150, 0, 0), (80, 80, 80))

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key == pygame.K_LEFT:
                self.selected = 0
            elif event.key == pygame.K_RIGHT:
                self.selected = 1
            elif event.key == pygame.K_RETURN:
                if self.options[self.selected] == "Retry":
                    return "RETRY"
                elif self.options[self.selected] == "Home":
                    return "HOME"

        return None
