#!/usr/bin/env python3
import curses
import random
import time
import math

class Snowflake:
    def __init__(self, max_x, max_y):
        self.x = random.uniform(0, max_x)
        self.y = random.uniform(-max_y, 0)  # Start above screen
        self.max_x = max_x
        self.max_y = max_y
        
        # Different snowflake types for depth simulation
        self.depth = random.choice(['near', 'mid', 'far'])
        
        if self.depth == 'near':
            self.char = '❄'  # Large snowflake
            self.speed = random.uniform(0.3, 0.6)
            self.drift = random.uniform(-0.2, 0.2)
        elif self.depth == 'mid':
            self.char = '*'  # Medium snowflake
            self.speed = random.uniform(0.2, 0.4)
            self.drift = random.uniform(-0.1, 0.1)
        else:  # far
            self.char = '.'  # Small snowflake
            self.speed = random.uniform(0.1, 0.2)
            self.drift = random.uniform(-0.05, 0.05)
        
        # Add some randomness to drift pattern
        self.drift_offset = random.uniform(0, 2 * math.pi)
        self.drift_amplitude = abs(self.drift) * 2
    
    def update(self, frame_count):
        # Update vertical position
        self.y += self.speed
        
        # Add horizontal drift with sine wave for realistic movement
        drift_factor = math.sin(frame_count * 0.1 + self.drift_offset) * self.drift_amplitude
        self.x += self.drift + drift_factor * 0.1
        
        # Wrap around horizontally
        if self.x < 0:
            self.x = self.max_x
        elif self.x > self.max_x:
            self.x = 0
        
        # Reset when snowflake falls off screen
        if self.y > self.max_y:
            self.y = random.uniform(-10, -1)
            self.x = random.uniform(0, self.max_x)
    
    def draw(self, stdscr):
        try:
            if 0 <= int(self.x) < self.max_x and 0 <= int(self.y) < self.max_y:
                stdscr.addstr(int(self.y), int(self.x), self.char)
        except curses.error:
            pass  # Ignore errors when drawing at edge of screen

def main(stdscr):
    # Initialize curses
    curses.curs_set(0)  # Hide cursor
    stdscr.nodelay(1)   # Non-blocking input
    stdscr.timeout(50)  # 50ms timeout for getch()
    
    # Get screen dimensions
    max_y, max_x = stdscr.getmaxyx()
    max_y -= 1  # Leave room for status line
    max_x -= 1  # Prevent edge drawing issues
    
    # Create snowflakes (adjust number based on screen size)
    num_flakes = min(100, max_x * max_y // 50)
    snowflakes = [Snowflake(max_x, max_y) for _ in range(num_flakes)]
    
    frame_count = 0
    start_time = time.time()
    
    try:
        while True:
            # Clear screen
            stdscr.clear()
            
            # Update and draw snowflakes
            for flake in snowflakes:
                flake.update(frame_count)
                flake.draw(stdscr)
            
            # Draw status line
            elapsed = time.time() - start_time
            status = f"Snow Simulation | Flakes: {num_flakes} | Time: {elapsed:.1f}s | Press 'q' to quit"
            try:
                stdscr.addstr(max_y, 0, status[:max_x])
            except curses.error:
                pass
            
            # Refresh screen
            stdscr.refresh()
            
            # Check for quit command
            key = stdscr.getch()
            if key == ord('q') or key == ord('Q'):
                break
            
            frame_count += 1
            
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    try:
        curses.wrapper(main)
        print("Thanks for watching the snow! ❄️")
    except Exception as e:
        print(f"Error running snow simulation: {e}")
        print("Make sure you're running this on a terminal that supports curses.")
        print("Try running with: python3 snow.py")
