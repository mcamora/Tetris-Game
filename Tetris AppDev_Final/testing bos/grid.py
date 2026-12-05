# Game board and grid management for Tetris
from typing import List
from colors import TETROMINO_COLORS
from position import is_within_bounds
import pygame

# Grid constants
GRID_WIDTH = 10
GRID_HEIGHT = 20
CELL_SIZE = 30
GRID_X_OFFSET = 250  # Centered for 800px width with room for side panels
GRID_Y_OFFSET = 50   # Centered for 600px height with proper spacing

class GameBoard:
    def __init__(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
    
    def is_valid_position(self, piece_grid: List[List[int]], x: int, y: int) -> bool:
        """Check if a piece can be placed at the given position"""
        for py, row in enumerate(piece_grid):
            for px, cell in enumerate(row):
                if cell:  # If there's a block in the piece
                    new_x, new_y = x + px, y + py
                    # Check boundaries
                    if (new_x < 0 or new_x >= GRID_WIDTH or 
                        new_y >= GRID_HEIGHT or
                        (new_y >= 0 and self.grid[new_y][new_x])):
                        return False
        return True
    
    def place_piece(self, piece_grid: List[List[int]], x: int, y: int, color_index: int):
        """Place a piece on the board"""
        for py, row in enumerate(piece_grid):
            for px, cell in enumerate(row):
                if cell:
                    board_x, board_y = x + px, y + py
                    if 0 <= board_y < GRID_HEIGHT:
                        self.grid[board_y][board_x] = color_index + 1
    
    def get_completed_lines(self) -> List[int]:
        """Get list of completed line indices without clearing them"""
        lines_to_clear = []
        
        # Find completed lines
        for y in range(GRID_HEIGHT):
            line_complete = True
            for x in range(GRID_WIDTH):
                if self.grid[y][x] == 0:  # Empty cell found
                    line_complete = False
                    break
            
            if line_complete:
                lines_to_clear.append(y)
                
        print(f"[DEBUG] Found {len(lines_to_clear)} completed lines: {lines_to_clear}")
        return lines_to_clear
    
    def clear_lines(self):
        """Clear completed lines and return the number of lines cleared"""
        if not hasattr(self, 'lines_to_clear') or not self.lines_to_clear:
            # If lines weren't explicitly provided, get them now
            self.lines_to_clear = self.get_completed_lines()
            
        print(f"[DEBUG] Starting clear_lines with lines: {self.lines_to_clear}")
        if not self.lines_to_clear:
            return 0
        
        lines_to_clear_copy = list(self.lines_to_clear)
        print(f"[DEBUG] Lines to clear copy: {lines_to_clear_copy}")
        
        # Sort lines in reverse order to clear from bottom to top
        # This avoids index shifting problems
        sorted_lines = sorted(lines_to_clear_copy, reverse=True)
        print(f"[DEBUG] Sorted lines to clear: {sorted_lines}")  # Debug output
        
        print(f"[DEBUG] Grid before clearing: {[row.count(0) for row in self.grid[:10]]}")
        
        print(f"[DEBUG] Processing lines {sorted_lines} for clearing")
        # Remove all completed lines at once
        for line in sorted_lines:
            if 0 <= line < len(self.grid):
                self.grid[line] = None  # Mark line for removal

        # Remove all marked lines
        self.grid = [row for row in self.grid if row is not None]

        # Add empty lines at the top equal to number of cleared lines
        for _ in range(len(sorted_lines)):
            self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])

        cleared_count = len(self.lines_to_clear)
        print(f"[DEBUG] Total lines cleared: {cleared_count}")

        # Update score and level

        if cleared_count > 0:
            self.lines_cleared += cleared_count
            self.level = self.lines_cleared // 10 + 1

        # Calculate points based on the number of lines cleared    
            points = 0
            if cleared_count == 1:
                points = 100 * self.level
            elif cleared_count == 2:
                points = 300 * self.level
            elif cleared_count == 3:
                points = 500 * self.level
            elif cleared_count == 4:
                points = 800 * self.level  # Tetris!

            self.score += points
    
        
        self.lines_to_clear = []  # Reset for next use
        return cleared_count
    
    def draw(self, screen: pygame.Surface):
        """Draw the game board"""
        from colors import WHITE, BLACK, GRAY
        
        board_rect = pygame.Rect(GRID_X_OFFSET, GRID_Y_OFFSET, 
        GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE)
        pygame.draw.rect(screen, BLACK, board_rect)
        pygame.draw.rect(screen, WHITE, board_rect, 2)
        
        # Draw grid lines
        for x in range(GRID_WIDTH + 1):
            start_pos = (GRID_X_OFFSET + x * CELL_SIZE, GRID_Y_OFFSET)
            end_pos = (GRID_X_OFFSET + x * CELL_SIZE, GRID_Y_OFFSET + GRID_HEIGHT * CELL_SIZE)
            pygame.draw.line(screen, GRAY, start_pos, end_pos)
        
        for y in range(GRID_HEIGHT + 1):
            start_pos = (GRID_X_OFFSET, GRID_Y_OFFSET + y * CELL_SIZE)
            end_pos = (GRID_X_OFFSET + GRID_WIDTH * CELL_SIZE, GRID_Y_OFFSET + y * CELL_SIZE)
            pygame.draw.line(screen, GRAY, start_pos, end_pos)
        
        # Draw placed pieces
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x]:
                    color = TETROMINO_COLORS[(self.grid[y][x] - 1) % len(TETROMINO_COLORS)]
                    rect = pygame.Rect(
                        GRID_X_OFFSET + x * CELL_SIZE + 1,
                        GRID_Y_OFFSET + y * CELL_SIZE + 1,
                        CELL_SIZE - 2,
                        CELL_SIZE - 2
                    )
                    pygame.draw.rect(screen, color, rect)
