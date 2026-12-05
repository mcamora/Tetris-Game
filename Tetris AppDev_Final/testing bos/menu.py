import pygame
import json
import os
from colors import *
from position import Position
from settings import key_settings_menu

class MainMenu:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.selected_option = 0
        self.options = ["PLAY", "HIGH SCORES", "SETTINGS", "QUIT"]
        self.high_scores = self.load_high_scores()
        self.show_high_scores = False
        self.show_settings = False
        
        # Menu colors - unique purple/cyan theme
        self.bg_color = (15, 15, 35)  # Dark navy
        self.panel_color = (45, 45, 85)  # Dark purple
        self.accent_color = (0, 255, 200)  # Cyan
        self.text_color = WHITE
        self.selected_color = (255, 100, 255)  # Bright magenta
        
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
        """Save high scores to file"""
        try:
            with open('high_scores.json', 'w') as f:
                json.dump(self.high_scores, f)
        except:
            pass
    
    def add_score(self, score):
        """Add a new score to high scores"""
        self.high_scores.append(score)
        self.high_scores.sort(reverse=True)
        self.high_scores = self.high_scores[:5]  # Keep top 5
        self.save_high_scores()
    
    def draw_gradient_rect(self, screen, rect, color1, color2):
        """Draw a gradient rectangle"""
        for i in range(rect.height):
            ratio = i / rect.height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            pygame.draw.line(screen, (r, g, b), 
            (rect.x, rect.y + i), 
            (rect.x + rect.width, rect.y + i))
    
    def draw_tetromino_decoration(self, screen):
        """Draw decorative tetromino pieces around the menu"""
        # Left side decorations
        positions = [
            (50, 100), (80, 150), (30, 200), (70, 250),
            (40, 300), (90, 350), (20, 400), (60, 450),
            (35, 500), (75, 550), (50, 600)
        ]
        
        colors = [RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, PURPLE,]
        
        for i, pos in enumerate(positions):
            color = colors[i % len(colors)]
            # Draw small tetromino blocks
            block_size = 15
            pygame.draw.rect(screen, color, (pos[0], pos[1], block_size, block_size))
            pygame.draw.rect(screen, WHITE, (pos[0], pos[1], block_size, block_size), 2)
        
        # Right side decorations (mirrored)
        for i, pos in enumerate(positions):
            color = colors[(i + 4) % len(colors)]
            mirror_x = self.screen_width - pos[0] - 15
            block_size = 15
            pygame.draw.rect(screen, color, (mirror_x, pos[1], block_size, block_size))
            pygame.draw.rect(screen, WHITE, (mirror_x, pos[1], block_size, block_size), 2)
    
    def draw_title(self, screen):
        """Draw the colorful TETRIS title"""
        title_font = pygame.font.Font(None, 72)
        letters = "TETRIS"
        letter_colors = [RED, ORANGE, YELLOW, GREEN, CYAN, PURPLE]
        
        total_width = 0
        letter_surfaces = []
        
        # Create letter surfaces
        for i, letter in enumerate(letters):
            color = letter_colors[i % len(letter_colors)]
            surface = title_font.render(letter, True, color)
            letter_surfaces.append(surface)
            total_width += surface.get_width()
        
        # Draw letters centered
        start_x = (self.screen_width - total_width) // 2
        current_x = start_x
        
        for surface in letter_surfaces:
            screen.blit(surface, (current_x, 80))
            current_x += surface.get_width()
    
    def draw_main_menu(self, screen):
        """Draw the main menu"""
        # Background
        screen.fill(self.bg_color)
        
        # Draw decorative tetrominoes
        self.draw_tetromino_decoration(screen)
        
        # Draw title
        self.draw_title(screen)
        
        # Main menu panel
        panel_width = 300
        panel_height = 350
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = 180
        
        # Draw panel with gradient
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        self.draw_gradient_rect(screen, panel_rect, self.panel_color, (25, 25, 55))
        pygame.draw.rect(screen, self.accent_color, panel_rect, 3)
        
        # Draw menu options
        font = pygame.font.Font(None, 48)
        option_y = panel_y + 60
        
        for i, option in enumerate(self.options):
            color = self.selected_color if i == self.selected_option else self.text_color
            text = font.render(option, True, color)
            text_rect = text.get_rect(center=(self.screen_width // 2, option_y))
            screen.blit(text, text_rect)
            
            # Draw selection indicator
            if i == self.selected_option:
                indicator_rect = pygame.Rect(text_rect.x - 20, text_rect.y, 
                text_rect.width + 40, text_rect.height)
                pygame.draw.rect(screen, self.selected_color, indicator_rect, 2)
            
            option_y += 70
        
        # Instructions
        instruction_font = pygame.font.Font(None, 24)
        instructions = [
            "↑↓ Navigate    ENTER Select    ESC Quit"
        ]
        
        for i, instruction in enumerate(instructions):
            text = instruction_font.render(instruction, True, self.accent_color)
            text_rect = text.get_rect(center=(self.screen_width // 2, 
            self.screen_height - 60 - i * 25))
            screen.blit(text, text_rect)
    
    def draw_high_scores(self, screen):
        """Draw the high scores screen"""
        screen.fill(self.bg_color)
        
        # Title
        title_font = pygame.font.Font(None, 64)
        title = title_font.render("HIGH SCORES", True, self.accent_color)
        title_rect = title.get_rect(center=(self.screen_width // 2, 100))
        screen.blit(title, title_rect)
        
        # Scores panel
        panel_width = 400
        panel_height = 350
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = 150
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        self.draw_gradient_rect(screen, panel_rect, self.panel_color, (25, 25, 55))
        pygame.draw.rect(screen, self.accent_color, panel_rect, 3)
        
        # Draw scores
        font = pygame.font.Font(None, 36)
        score_y = panel_y + 40
        
        for i, score in enumerate(self.high_scores):
            rank_text = f"{i + 1}."
            score_text = f"{score:,}"
            
            rank_surface = font.render(rank_text, True, self.accent_color)
            score_surface = font.render(score_text, True, self.text_color)
            
            screen.blit(rank_surface, (panel_x + 40, score_y))
            screen.blit(score_surface, (panel_x + 100, score_y))
            
            score_y += 50
        
        # Back instruction
        instruction_font = pygame.font.Font(None, 24)
        instruction = instruction_font.render("ESC Back to Menu", True, self.accent_color)
        instruction_rect = instruction.get_rect(center=(self.screen_width // 2, 
        self.screen_height - 60))
        screen.blit(instruction, instruction_rect)
    
    def handle_input(self, event):
        """Handle menu input"""
        if self.show_high_scores:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.show_high_scores = False
            return None
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected_option == 0:  # PLAY
                    return "PLAY"
                elif self.selected_option == 1:  # HIGH SCORES
                    self.show_high_scores = True
                elif self.selected_option == 2:  # SETTINGS
                    key_settings_menu(pygame.display.get_surface(), self.screen_width, self.screen_height)
                elif self.selected_option == 3:  # QUIT
                    return "QUIT"
            elif event.key == pygame.K_ESCAPE:
                return "QUIT"
        
        return None
    
    def draw(self, screen):
        """Draw the appropriate menu screen"""
        if self.show_high_scores:
            self.draw_high_scores(screen)
        else:
            self.draw_main_menu(screen)
