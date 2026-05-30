#!/usr/bin/env python3
"""
Terminal Snake Game
A classic snake game playable in the terminal.
Use arrow keys to control the snake.
"""

import sys
import tty
import termios
import random
import time
import shutil
from collections import deque

class SnakeGame:
    def __init__(self, width=None, height=None):
        # Get terminal size if not specified
        if width is None or height is None:
            term_size = shutil.get_terminal_size()
            self.width = term_size.columns
            self.height = term_size.lines - 4  # Leave space for score and controls
        else:
            self.width = width
            self.height = height
        self.snake = deque([(self.height // 2, self.width // 2)])
        self.direction = (0, 1)  # Start moving right
        self.food = self._place_food()
        self.score = 0
        self.game_over = False
        
    def _place_food(self):
        """Place food at a random empty position"""
        while True:
            food = (random.randint(1, self.height - 2), 
                   random.randint(1, self.width - 2))
            if food not in self.snake:
                return food
    
    def _get_key(self):
        """Get a single keypress from the user"""
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)
            # Handle arrow keys (escape sequences)
            if ch == '\x1b':
                # Read the next two characters for arrow keys
                next_chars = sys.stdin.read(2)
                ch = ch + next_chars
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch
    
    def _update_direction(self, key):
        """Update snake direction based on key press"""
        # Arrow key mappings
        directions = {
            '\x1b[A': (-1, 0),  # Up arrow
            '\x1b[B': (1, 0),   # Down arrow
            '\x1b[D': (0, -1),  # Left arrow
            '\x1b[C': (0, 1),   # Right arrow
        }
        
        if key in directions:
            new_dir = directions[key]
            # Prevent 180-degree turns
            if (new_dir[0] + self.direction[0] != 0 or 
                new_dir[1] + self.direction[1] != 0):
                self.direction = new_dir
    
    def _move_snake(self):
        """Move the snake in the current direction"""
        head = self.snake[0]
        new_head = (head[0] + self.direction[0], 
                   head[1] + self.direction[1])
        
        # Check wall collision
        if (new_head[0] <= 0 or new_head[0] >= self.height - 1 or
            new_head[1] <= 0 or new_head[1] >= self.width - 1):
            self.game_over = True
            return
        
        # Check self collision
        if new_head in self.snake:
            self.game_over = True
            return
        
        self.snake.appendleft(new_head)
        
        # Check if food is eaten
        if new_head == self.food:
            self.score += 10
            self.food = self._place_food()
        else:
            self.snake.pop()
    
    def _render(self):
        """Render the game board"""
        # Clear screen
        print('\033[2J\033[H', end='')
        
        # Create board
        board = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        
        # Draw borders
        for i in range(self.height):
            board[i][0] = '│'
            board[i][self.width - 1] = '│'
        for j in range(self.width):
            board[0][j] = '─'
            board[self.height - 1][j] = '─'
        board[0][0] = '┌'
        board[0][self.width - 1] = '┐'
        board[self.height - 1][0] = '└'
        board[self.height - 1][self.width - 1] = '┘'
        
        # Draw snake
        for i, segment in enumerate(self.snake):
            if i == 0:
                board[segment[0]][segment[1]] = '●'  # Head
            else:
                board[segment[0]][segment[1]] = '○'  # Body
        
        # Draw food
        board[self.food[0]][self.food[1]] = '★'
        
        # Print board
        for row in board:
            print(''.join(row))
        
        # Print score
        print(f'\nScore: {self.score}')
        print('Controls: Arrow Keys (↑↓←→) | Q to quit')
    
    def play(self):
        """Main game loop"""
        print("Welcome to Terminal Snake!")
        print("Press any key to start...")
        self._get_key()
        
        # Set up terminal for non-blocking input
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        
        try:
            tty.setcbreak(sys.stdin.fileno())
            
            while not self.game_over:
                self._render()
                
                # Check for input with timeout
                import select
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    # Read the key
                    ch = sys.stdin.read(1)
                    
                    # Handle quit
                    if ch.lower() == 'q':
                        break
                    
                    # Handle arrow keys
                    if ch == '\x1b':
                        # Read the rest of the escape sequence
                        ch += sys.stdin.read(2)
                    
                    self._update_direction(ch)
                
                self._move_snake()
            
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        
        # Game over screen
        self._render()
        print("\n╔════════════════════════╗")
        print("║     GAME OVER!         ║")
        print(f"║   Final Score: {self.score:3d}     ║")
        print("╚════════════════════════╝")
        print("\nThanks for playing!")


def main():
    """Entry point for the game"""
    try:
        # Auto-detect terminal size
        game = SnakeGame()
        game.play()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Thanks for playing!")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

# Made with Bob
