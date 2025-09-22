#!/usr/bin/env python3
import curses
import random
import time
import math

class WindSystem:
    def __init__(self):
        self.base_wind = 0.0  # Base wind direction (-1 left, +1 right)
        self.wind_strength = 0.0  # Current wind strength
        self.gust_timer = 0
        self.next_gust = random.randint(100, 300)  # Frames until next gust
        self.gust_duration = 0
        self.target_wind = 0.0
    
    def update(self, frame_count):
        self.gust_timer += 1
        
        # Start a new gust
        if self.gust_timer >= self.next_gust and self.gust_duration == 0:
            self.target_wind = random.uniform(-0.8, 0.8)
            self.gust_duration = random.randint(50, 150)
            self.gust_timer = 0
        
        # During a gust
        if self.gust_duration > 0:
            # Smoothly transition to target wind
            self.base_wind += (self.target_wind - self.base_wind) * 0.1
            self.gust_duration -= 1
            
            # End of gust - gradually calm down
            if self.gust_duration == 0:
                self.next_gust = random.randint(100, 400)
        else:
            # Gradually return to calm
            self.base_wind *= 0.98
        
        # Add some turbulence
        turbulence = math.sin(frame_count * 0.05) * 0.1 + random.uniform(-0.05, 0.05)
        self.wind_strength = self.base_wind + turbulence
        
        # Clamp wind strength
        self.wind_strength = max(-1.0, min(1.0, self.wind_strength))
    
    def get_wind_for_depth(self, depth):
        # Different depths are affected by wind differently
        if depth == 'near':
            return self.wind_strength * 1.0  # Most affected
        elif depth == 'mid':
            return self.wind_strength * 0.7  # Moderately affected
        else:  # far
            return self.wind_strength * 0.4  # Least affected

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
            self.speed = random.uniform(1.5, 2.5)  # Adjusted for smoother movement
            self.base_drift = random.uniform(-0.5, 0.5)
        elif self.depth == 'mid':
            self.char = '*'  # Medium snowflake
            self.speed = random.uniform(1.0, 2.0)
            self.base_drift = random.uniform(-0.3, 0.3)
        else:  # far
            self.char = '.'  # Small snowflake
            self.speed = random.uniform(0.5, 1.0)
            self.base_drift = random.uniform(-0.1, 0.1)
        
        # Add some randomness to drift pattern
        self.drift_offset = random.uniform(0, 2 * math.pi)
        self.drift_amplitude = 0.1
    
    def update(self, frame_count, wind_system):
        # Update vertical position
        self.y += self.speed
        
        # Get wind effect for this snowflake's depth
        wind_effect = wind_system.get_wind_for_depth(self.depth)
        
        # Combine base drift, wind, and natural swaying
        natural_sway = math.sin(frame_count * 0.1 + self.drift_offset) * self.drift_amplitude
        total_drift = self.base_drift + wind_effect + natural_sway
        
        self.x += total_drift
        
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
    
    # Create wind system
    wind = WindSystem()
    
    # Create snowflakes (adjust number based on screen size)
    num_flakes = min(100, max_x * max_y // 50)
    snowflakes = [Snowflake(max_x, max_y) for _ in range(num_flakes)]
    
    frame_count = 0
    start_time = time.time()
    
    try:
        while True:
            # Clear screen
            stdscr.clear()
            
            # Update wind system
            wind.update(frame_count)
            
            # Update and draw snowflakes
            for flake in snowflakes:
                flake.update(frame_count, wind)
                flake.draw(stdscr)
            
            # Draw status line with wind information
            elapsed = time.time() - start_time
            wind_dir = "→" if wind.wind_strength > 0.1 else "←" if wind.wind_strength < -0.1 else "↓"
            wind_strength_text = f"{abs(wind.wind_strength):.1f}"
            status = f"Snow Simulation | Flakes: {num_flakes} | Wind: {wind_dir} {wind_strength_text} | Time: {elapsed:.1f}s | Press 'q' to quit"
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
