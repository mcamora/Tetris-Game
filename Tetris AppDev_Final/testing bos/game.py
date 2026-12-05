# Main game logic and TetrisGame class
import pygame
import math
from grid import GameBoard, GRID_WIDTH, CELL_SIZE, GRID_X_OFFSET, GRID_Y_OFFSET
from blocks import Tetromino
from colors import BLACK, WHITE, GRAY, TETROMINO_COLORS

# Screen dimensions
SCREEN_WIDTH = 800  # Fixed width for better layout control
SCREEN_HEIGHT = 750  # Fixed height for better layout control

class TetrisGame:
    def __init__(self):
        self.board = GameBoard()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.current_piece = Tetromino()
        self.next_pieces = [Tetromino() for _ in range(3)]  # Multiple next pieces
        self.hold_piece = None  # Hold functionality
        self.can_hold = True  # Prevent multiple holds per piece

        self.fall_time = 0
        self.fall_speed = 500
        self.game_over = False
        self.paused = False  # Add paused attribute to track pause state

        self.drop_trail = []  # Trail effect for falling pieces
        self.clearing_lines = {}  # Lines being cleared with fade effect
        self.placement_flash = 0

        self.score = 0

        # Load sound effects
        self.rotate_sound = pygame.mixer.Sound("Tetris AppDev_Final/rotate.ogg")
        self.clear_sound = pygame.mixer.Sound("Tetris AppDev_Final/clear.ogg")


    def draw_rounded_panel(self, screen, x, y, width, height, title, content_func=None):
        """Helper method to draw rounded UI panels"""
        # Outer metallic border
        outer_rect = pygame.Rect(x - 5, y - 5, width + 10, height + 10)
        pygame.draw.rect(screen, (180, 180, 180), outer_rect, border_radius=15)
        
        # Inner panel
        inner_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(screen, (220, 220, 220), inner_rect, border_radius=10)
        
        # Title bar
        title_rect = pygame.Rect(x, y, width, 35)
        pygame.draw.rect(screen, (100, 100, 100), title_rect, border_radius=10)
        pygame.draw.rect(screen, (100, 100, 100), pygame.Rect(x, y + 25, width, 10))
        
        # Title text
        title_surface = self.font.render(title, True, WHITE)
        title_x = x + (width - title_surface.get_width()) // 2
        screen.blit(title_surface, (title_x, y + 8))
        
        # Content area
        content_rect = pygame.Rect(x + 10, y + 45, width - 20, height - 55)
        pygame.draw.rect(screen, BLACK, content_rect, border_radius=5)
        
        if content_func:
            content_func(screen, content_rect)
        
        return content_rect

    def spawn_new_piece(self):
        """Updated to use multiple next pieces"""
        self.current_piece = self.next_pieces[0]
        self.next_pieces = self.next_pieces[1:] + [Tetromino()]
        self.can_hold = True  # Reset hold ability
        
        if not self.board.is_valid_position(self.current_piece.current_shape, 
            self.current_piece.x, self.current_piece.y):
            self.game_over = True
    
    def move_piece(self, dx: int, dy: int) -> bool:
        """Try to move the current piece by dx, dy. Returns True if successful."""
        if not self.current_piece:
            return False
            
        new_x = self.current_piece.x + dx
        new_y = self.current_piece.y + dy
        
        if self.board.is_valid_position(self.current_piece.current_shape, new_x, new_y):
            if dy > 0:
                # Add current position to trail
                for py, row in enumerate(self.current_piece.current_shape):
                    for px, cell in enumerate(row):
                        if cell:
                            trail_x = (self.current_piece.x + px) * CELL_SIZE + GRID_X_OFFSET
                            trail_y = (self.current_piece.y + py) * CELL_SIZE + GRID_Y_OFFSET
                            self.drop_trail.append({
                                'x': trail_x,
                                'y': trail_y,
                                'color': TETROMINO_COLORS[self.current_piece.color_index],
                                'alpha': 150,
                                'life': 20
                            })
            
            self.current_piece.x = new_x
            self.current_piece.y = new_y
            return True
        return False
    
    def rotate_piece(self) -> bool:
        """Try to rotate the current piece. Returns True if successful."""
        if not self.current_piece:
            return False
            
        rotated_shape = self.current_piece.rotate()
        
        # Try to rotate in place first
        if self.board.is_valid_position(rotated_shape, self.current_piece.x, self.current_piece.y):
            self.current_piece.apply_rotation()
            self.rotate_sound.play()
            return True

        # Try wall kicks (move left or right to accommodate rotation)
        for kick_x in [-1, 1, -2, 2]:
            if self.board.is_valid_position(rotated_shape, self.current_piece.x + kick_x, self.current_piece.y):
                self.current_piece.x += kick_x
                self.current_piece.apply_rotation()
                self.rotate_sound.play()
                return True
        
        return False
    
    def hard_drop(self):
        """Drop the piece to the bottom instantly"""
        if not self.current_piece:
            return
            
        while self.move_piece(0, 1):
            self.board.score += 2  # Bonus points for hard drop
            self.score += 2  # Update local score for menu access
        
        self.place_current_piece()
    
    def place_current_piece(self):
        """Place the current piece on the board and spawn a new one"""
        if not self.current_piece:
            return
        
        self.board.place_piece(self.current_piece.current_shape, 
        self.current_piece.x, self.current_piece.y, 
        self.current_piece.color_index)
        
        self.placement_flash = 15  # Brief flash for placement
        
        lines_to_clear = self.board.get_completed_lines()
        print(f"[v0] Lines to clear: {lines_to_clear}")  # Debug output
        
        if lines_to_clear:
            all_line_data = []
            for line in lines_to_clear:
                if 0 <= line < len(self.board.grid):  # Safety check
                    line_cells = []
                    for x in range(GRID_WIDTH):
                        if self.board.grid[line][x] != 0:
                            line_cells.append({
                                'x': x,
                                'y': line,  # Store original line position
                                'color': TETROMINO_COLORS[self.board.grid[line][x] - 1],
                                'alpha': 255
                            })
                    all_line_data.extend(line_cells)
                    print(f"[v0] Stored {len(line_cells)} cells from line {line}")
            
            if all_line_data:
                self.clearing_lines['multi_clear'] = {
                    'data': all_line_data,
                    'fade_time': 15,  # 15 frames for quick flash effect
                    'max_fade_time': 15
                }
                print(f"[v0] Stored animation data for {len(lines_to_clear)} lines: {len(all_line_data)} total cells")
            
            cleared_count = self.board.clear_lines()
            print(f"[v0] Actually cleared {cleared_count} lines from grid")
            print(f"[v0] Grid after clearing: first 5 rows = {self.board.grid[:5]}")

            if cleared_count > 0:
                self.clear_sound.play()

        self.score = self.board.score
        
        # Spawn new piece
        self.spawn_new_piece()
    
    def hold_current_piece(self):
        """Hold functionality implementation"""
        if not self.can_hold or self.game_over:
            return
            
        if self.hold_piece is None:
            self.hold_piece = Tetromino()
            self.hold_piece = self.current_piece.clone()
            self.hold_piece.shape_type = self.current_piece.shape_type
            self.hold_piece.color_index = self.current_piece.color_index
            self.hold_piece.reset_position()
            self.spawn_new_piece()
        else:
            # Swap current and hold pieces
            temp_shape = self.current_piece.shape_type
            temp_color = self.current_piece.color_index
            temp = self.current_piece.clone()
            
            self.current_piece = self.hold_piece.clone()
            self.current_piece.shape_type = self.hold_piece.shape_type
            self.current_piece.color_index = self.hold_piece.color_index
            self.current_piece.reset_position()
            
            self.hold_piece = temp
            self.hold_piece.shape_type = temp_shape
            self.hold_piece.color_index = temp_color
            self.hold_piece.reset_position()
        
        self.current_piece.reset_position()
        self.hold_piece.reset_position()
        self.can_hold = False

    def handle_event(self, event):
        """Added hold and pause controls"""
        if event.type ==pygame.KEYDOWN:

            if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                # Pause with P or ESC
                return "PAUSE"

            elif not self.game_over:
                if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    self.move_piece(-1, 0)
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    self.move_piece(1, 0)
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.move_piece(0, 1)
                    self.board.score += 1  # Soft drop points
                    self.score += 1  # Update local score for menu access
                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.rotate_piece()
                elif event.key == pygame.K_SPACE:
                    self.hard_drop()
                elif event.key == pygame.K_LSHIFT or event.key == pygame.K_c:
                    self.hold_current_piece()
            elif self.game_over:
                if event.key == pygame.K_r:
                    self.restart_game()
        
        return None
    
    def restart_game(self):
        """Reset hold piece"""
        self.board = GameBoard()
        self.current_piece = Tetromino()
        self.next_pieces = [Tetromino() for _ in range(3)]
        self.hold_piece = None
        self.can_hold = True
        self.fall_time = 0
        self.game_over = False
        self.score = 0  # Reset local score
    
    def update(self):
        """Update game state"""
        if self.game_over:
            return

        dt = 16  # Approximate 60 FPS
        self.fall_time += dt

        self.drop_trail = [trail for trail in self.drop_trail if trail['life'] > 0]
        for trail in self.drop_trail:
            trail['life'] -= 1
            trail['alpha'] = int((trail['life'] / 20.0) * 150)

        if self.placement_flash > 0:
            self.placement_flash -= 1

        if 'multi_clear' in self.clearing_lines:
            line_info = self.clearing_lines['multi_clear']
            line_info['fade_time'] -= 1

            # Update alpha for each cell in all clearing lines
            for cell in line_info['data']:
                fade_progress = 1.0 - (line_info['fade_time'] / line_info['max_fade_time'])
                cell['alpha'] = max(0, int(255 * (1.0 - fade_progress)))

            # Remove completed animation
            if line_info['fade_time'] <= 0:
                del self.clearing_lines['multi_clear']

        # Calculate fall speed based on level
        current_fall_speed = max(50, self.fall_speed - (self.board.level - 1) * 50)

        if self.fall_time >= current_fall_speed:
            if not self.move_piece(0, 1):
                # Piece can't move down, place it
                self.place_current_piece()
            self.fall_time = 0

        self.score = self.board.score

    def draw_animated_piece(self, screen):
        """Draw the current piece with placement flash"""
        if not self.current_piece or self.game_over:
            return
        
        for py, row in enumerate(self.current_piece.current_shape):
            for px, cell in enumerate(row):
                if cell:
                    x = GRID_X_OFFSET + (self.current_piece.x + px) * CELL_SIZE
                    y = GRID_Y_OFFSET + (self.current_piece.y + py) * CELL_SIZE
                    
                    color = TETROMINO_COLORS[self.current_piece.color_index]
                    
                    if self.placement_flash > 0:
                        flash_intensity = (self.placement_flash / 15.0) * 80
                        color = tuple(min(255, int(c + flash_intensity)) for c in color)
                    
                    rect = pygame.Rect(x, y, CELL_SIZE - 1, CELL_SIZE - 1)
                    pygame.draw.rect(screen, color, rect)
                    
                    # Add subtle 3D effect
                    pygame.draw.rect(screen, tuple(min(255, c + 30) for c in color), 
                    pygame.Rect(x, y, CELL_SIZE - 1, 3))
                    pygame.draw.rect(screen, tuple(max(0, c - 30) for c in color), 
                    pygame.Rect(x, y + CELL_SIZE - 4, CELL_SIZE - 1, 3))

    def draw_trail_effect(self, screen):
        """Draw falling trail effect"""
        for trail in self.drop_trail:
            if trail['alpha'] > 0:
                trail_surface = pygame.Surface((CELL_SIZE - 1, CELL_SIZE - 1))
                trail_surface.set_alpha(trail['alpha'])
                trail_surface.fill(trail['color'])
                screen.blit(trail_surface, (trail['x'], trail['y']))

    def draw_line_clear_animation(self, screen):
        """Draw quickly flashing line clearing effect"""
        if 'multi_clear' in self.clearing_lines:
            line_info = self.clearing_lines['multi_clear']
            for cell in line_info['data']:
                if cell['alpha'] > 0:
                    x = GRID_X_OFFSET + cell['x'] * CELL_SIZE
                    y = GRID_Y_OFFSET + cell['y'] * CELL_SIZE
                    
                    # Create fading surface
                    fade_surface = pygame.Surface((CELL_SIZE - 1, CELL_SIZE - 1))
                    fade_surface.set_alpha(cell['alpha'])
                    fade_surface.fill(cell['color'])
                    screen.blit(fade_surface, (x, y))
                    
                    # Add white overlay for clearing effect
                    white_alpha = int((1.0 - line_info['fade_time'] / line_info['max_fade_time']) * 100)
                    white_surface = pygame.Surface((CELL_SIZE - 1, CELL_SIZE - 1))
                    white_surface.set_alpha(white_alpha)
                    white_surface.fill(WHITE)
                    screen.blit(white_surface, (x, y))

    def draw_hold_content(self, screen, content_rect):
        """Draw hold piece content"""
        if self.hold_piece:
            piece_width = len(self.hold_piece.current_shape[0]) * 20
            piece_height = len(self.hold_piece.current_shape) * 20
            
            piece_x = content_rect.x + (content_rect.width - piece_width) // 2
            piece_y = content_rect.y + (content_rect.height - piece_height) // 2
            
            for py, row in enumerate(self.hold_piece.current_shape):
                for px, cell in enumerate(row):
                    if cell:
                        color = TETROMINO_COLORS[self.hold_piece.color_index]
                        rect = pygame.Rect(piece_x + px * 20, piece_y + py * 20, 18, 18)
                        pygame.draw.rect(screen, color, rect)

    def draw_next_content(self, screen, content_rect):
        """Draw multiple next pieces"""
        for i, piece in enumerate(self.next_pieces):
            piece_y = content_rect.y + i * 55 + 5
            
            piece_width = len(piece.current_shape[0]) * 15
            piece_x = content_rect.x + (content_rect.width - piece_width) // 2
            
            for py, row in enumerate(piece.current_shape):
                for px, cell in enumerate(row):
                    if cell:
                        color = TETROMINO_COLORS[piece.color_index]
                        rect = pygame.Rect(piece_x + px * 15, piece_y + py * 15, 13, 13)
                        pygame.draw.rect(screen, color, rect)

    def draw_score_content(self, screen, content_rect):
        """Draw score panel content"""
        y_offset = content_rect.y + 10
        
        # Score
        score_text = self.small_font.render(f"{self.board.score}", True, WHITE)
        screen.blit(score_text, (content_rect.x + 10, y_offset))
        
        # Level label and value
        level_label = self.small_font.render("LEVEL", True, GRAY)
        screen.blit(level_label, (content_rect.x + 10, y_offset + 40))
        level_text = self.small_font.render(f"{self.board.level}", True, WHITE)
        screen.blit(level_text, (content_rect.x + 10, y_offset + 60))
        
        # Lines label and value
        lines_label = self.small_font.render("LINES", True, GRAY)
        screen.blit(lines_label, (content_rect.x + 10, y_offset + 100))
        lines_text = self.small_font.render(f"{self.board.lines_cleared}", True, WHITE)
        screen.blit(lines_text, (content_rect.x + 10, y_offset + 120))

    def draw_ui(self, screen):
        """Completely redesigned UI with proper centered layout"""
        game_board_width = GRID_WIDTH * CELL_SIZE
        game_board_height = 20 * CELL_SIZE
        
        board_x = GRID_X_OFFSET
        board_y = GRID_Y_OFFSET
        
        # Left side panels (positioned relative to game board)
        left_panel_x = board_x - 160
        
        self.draw_rounded_panel(screen, left_panel_x, board_y, 140, 140, "HOLD", self.draw_hold_content)
        
        # Score panel
        self.draw_rounded_panel(screen, left_panel_x, board_y + 160, 140, 205, "SCORE", self.draw_score_content)
        
        # Right side panels (positioned relative to game board)
        right_panel_x = board_x + game_board_width + 20
        
        self.draw_rounded_panel(screen, right_panel_x, board_y, 140, 210, "NEXT", self.draw_next_content)
        
        controls_y = board_y + 240
        controls = [
            "Controls:",
            "Arrow Right/Left  - Move", "Arrow Up - Rotate",
            "Arrow Down - Soft Drop", "Space - Hard Drop",
            "LShift - Hold", "P or ESC - Pause", "B - Next Music", "M - Play/Pause Music", "N - Previous Music"
        ]
        
        for i, control in enumerate(controls):
            color = WHITE if i == 0 else GRAY
            font_to_use = self.small_font
            control_text = font_to_use.render(control, True, color)
            screen.blit(control_text, (right_panel_x + 10, controls_y + i * 20))
    
    def draw(self, screen):
        """Draw the entire game with proper background"""
        screen.fill((15, 15, 35))  # Light gray background
        
        # Draw game elements
        self.board.draw(screen)
        if self.current_piece and not self.game_over:
            self.current_piece.draw_ghost(screen, self.board)
            self.draw_animated_piece(screen)
        
        self.draw_trail_effect(screen)
        self.draw_line_clear_animation(screen)
        
        self.draw_ui(screen)
