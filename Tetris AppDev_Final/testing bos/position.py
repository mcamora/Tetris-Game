# Position and coordinate utilities for the Tetris game

class Position:
    """Represents a 2D position with x and y coordinates"""
    def __init__(self, x: int = 0, y: int = 0):
        self.x = x
        self.y = y
    
    def __add__(self, other):
        """Add two positions together"""
        if isinstance(other, Position):
            return Position(self.x + other.x, self.y + other.y)
        return Position(self.x + other, self.y + other)
    
    def __eq__(self, other):
        """Check if two positions are equal"""
        return isinstance(other, Position) and self.x == other.x and self.y == other.y
    
    def __repr__(self):
        return f"Position({self.x}, {self.y})"

def is_within_bounds(x: int, y: int, width: int, height: int) -> bool:
    """Check if coordinates are within the given bounds"""
    return 0 <= x < width and 0 <= y < height
