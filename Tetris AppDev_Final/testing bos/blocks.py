import pygame
import random
from typing import List, TYPE_CHECKING
from colors import TETROMINO_COLORS, GRAY
from grid import GRID_WIDTH, GRID_X_OFFSET, GRID_Y_OFFSET, CELL_SIZE

if TYPE_CHECKING:
    from grid import GameBoard

# Tetromino shape definitions with all rotation states
TETROMINO_SHAPES = {
    'I': [
        [[1, 1, 1, 1]],
        [[1], [1], [1], [1]]
    ],
    'O': [
        [[1, 1], [1, 1]]
    ],
    'T': [
        [[0, 1, 0], [1, 1, 1]],
        [[1, 0], [1, 1], [1, 0]],
        [[1, 1, 1], [0, 1, 0]],
        [[0, 1], [1, 1], [0, 1]]
    ],
    'S': [
        [[0, 1, 1], [1, 1, 0]],
        [[1, 0], [1, 1], [0, 1]]
    ],
    'Z': [
        [[1, 1, 0], [0, 1, 1]],
        [[0, 1], [1, 1], [1, 0]]
    ],
    'J': [
        [[1, 0, 0], [1, 1, 1]],
        [[1, 1], [1, 0], [1, 0]],
        [[1, 1, 1], [0, 0, 1]],
        [[0, 1], [0, 1], [1, 1]]
    ],
    'L': [
        [[0, 0, 1], [1, 1, 1]],
        [[1, 0], [1, 0], [1, 1]],
        [[1, 1, 1], [1, 0, 0]],
        [[1, 1], [0, 1], [0, 1]]
    ]
}

class Tetromino:
    def __init__(self, shape_type: str = None):
        if shape_type is None:
            shape_type = random.choice(list(TETROMINO_SHAPES.keys()))
        
        self.shape_type = shape_type
        self.shapes = TETROMINO_SHAPES[shape_type]
        self.current_rotation = 0
        self.color_index = list(TETROMINO_SHAPES.keys()).index(shape_type)
        
        # Starting position (top center of board)
        self.x = GRID_WIDTH // 2 - len(self.current_shape[0]) // 2
        self.y = 0
    
    @property
    def current_shape(self) -> List[List[int]]:
        """Get the current rotation state of the piece"""
        return self.shapes[self.current_rotation]
    
    def rotate(self) -> List[List[int]]:
        """Get the next rotation state without changing current state"""
        next_rotation = (self.current_rotation + 1) % len(self.shapes)
        return self.shapes[next_rotation]
    
    def apply_rotation(self):
        """Apply the rotation to the current piece"""
        self.current_rotation = (self.current_rotation + 1) % len(self.shapes)
    
    def get_ghost_position(self, board: 'GameBoard') -> int:
        """Get the Y position where this piece would land if dropped"""
        ghost_y = self.y
        while board.is_valid_position(self.current_shape, self.x, ghost_y + 1):
            ghost_y += 1
        return ghost_y
    
    def draw(self, screen: pygame.Surface, x_offset: int = 0, y_offset: int = 0, alpha: int = 255):
        """Draw the tetromino piece"""
        color = TETROMINO_COLORS[self.color_index]
        if alpha < 255:
            # Create a surface with alpha for ghost piece
            temp_surface = pygame.Surface((CELL_SIZE - 2, CELL_SIZE - 2))
            temp_surface.set_alpha(alpha)
            temp_surface.fill(color)
        
        for py, row in enumerate(self.current_shape):
            for px, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(
                        GRID_X_OFFSET + (self.x + px + x_offset) * CELL_SIZE + 1,
                        GRID_Y_OFFSET + (self.y + py + y_offset) * CELL_SIZE + 1,
                        CELL_SIZE - 2,
                        CELL_SIZE - 2
                    )
                    if alpha < 255:
                        screen.blit(temp_surface, rect)
                    else:
                        pygame.draw.rect(screen, color, rect)
    
    def draw_ghost(self, screen: pygame.Surface, board: 'GameBoard'):
        """Draw a ghost piece showing where the piece will land"""
        ghost_y = self.get_ghost_position(board)
        if ghost_y > self.y:  # Only draw if ghost is below current piece
            for py, row in enumerate(self.current_shape):
                for px, cell in enumerate(row):
                    if cell:
                        rect = pygame.Rect(
                            GRID_X_OFFSET + (self.x + px) * CELL_SIZE + 1,
                            GRID_Y_OFFSET + (ghost_y + py) * CELL_SIZE + 1,
                            CELL_SIZE - 2,
                            CELL_SIZE - 2
                        )
                        pygame.draw.rect(screen, GRAY, rect, 2)
    
    def reset_position(self): # Function to Hold blocks
        """ Reset tetromino to its spawn rotation and top-center position. """

        if hasattr(self, "rotation_index"):
            self.current_rotation = 0
        else:
            self.rotation = 0

        if hasattr(self, "rotations"):
            self.current_shape = self.rotations[0]

        try:
            from grid import GRID_WIDTH
            piece_width = len(self.current_shape[0])
            self.x = (GRID_WIDTH // 2) - (piece_width // 2)
        except Exception:
            self.x = 3
        self.y = 0

    def clone(self): 
        new_piece = Tetromino(self.shape_type)
        new_piece.current_rotation = self.current_rotation
        new_piece.color_index = self.color_index
        new_piece.x = self.x
        new_piece.y = self.y
        return new_piece
    
