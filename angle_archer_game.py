import pygame
import math
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
GROUND_HEIGHT = 100
ARCHER_X = 100
ARCHER_Y = WINDOW_HEIGHT - GROUND_HEIGHT - 50

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

class Arrow:
    def __init__(self, x, y, angle, power):
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.angle = math.radians(angle)
        self.power = power
        
        # Physics
        self.velocity_x = power * math.cos(self.angle) * 0.3
        self.velocity_y = -power * math.sin(self.angle) * 0.3  # Negative because y increases downward
        self.gravity = 0.2
        self.active = True
        self.trail = []
        
    def update(self):
        if not self.active:
            return
            
        # Store position for trail
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 30:  # Limit trail length
            self.trail.pop(0)
        
        # Update position
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # Apply gravity
        self.velocity_y += self.gravity
        
        # Check if arrow hits ground or goes off screen
        if self.y >= WINDOW_HEIGHT - GROUND_HEIGHT or self.x > WINDOW_WIDTH or self.x < 0:
            self.active = False
    
    def draw(self, screen):
        if not self.active and not self.trail:
            return
            
        # Draw trail
        for i, pos in enumerate(self.trail):
            alpha = int(255 * (i / len(self.trail)))
            color = (alpha, alpha // 2, 0)  # Orange trail that fades
            pygame.draw.circle(screen, color, pos, max(1, i // 3))
        
        # Draw arrow if still active
        if self.active:
            # Arrow body
            pygame.draw.circle(screen, BROWN, (int(self.x), int(self.y)), 3)
            # Arrow tip
            tip_x = self.x + 8 * math.cos(math.atan2(self.velocity_y, self.velocity_x))
            tip_y = self.y + 8 * math.sin(math.atan2(self.velocity_y, self.velocity_x))
            pygame.draw.line(screen, RED, (self.x, self.y), (tip_x, tip_y), 2)

class Target:
    def __init__(self, x, y, size=40):
        self.x = x
        self.y = y
        self.size = size
        self.hit = False
        self.points = 100
        
    def check_hit(self, arrow_x, arrow_y):
        distance = math.sqrt((arrow_x - self.x)**2 + (arrow_y - self.y)**2)
        if distance <= self.size and not self.hit:
            self.hit = True
            return self.points
        return 0
    
    def draw(self, screen):
        if self.hit:
            # Draw hit target in gray
            pygame.draw.circle(screen, GRAY, (int(self.x), int(self.y)), self.size, 3)
            pygame.draw.circle(screen, GRAY, (int(self.x), int(self.y)), self.size//2, 2)
            # Hit marker
            pygame.draw.line(screen, GREEN, 
                           (self.x - 10, self.y - 10), (self.x + 10, self.y + 10), 3)
            pygame.draw.line(screen, GREEN, 
                           (self.x + 10, self.y - 10), (self.x - 10, self.y + 10), 3)
        else:
            # Draw active target
            pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.size, 3)
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size//2, 2)
            pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.size//4, 2)

class ArcherGame:
    def __init__(self):
        self.angle = 45  # degrees
        self.power = 50  # percentage
        self.arrows = []
        self.targets = []
        self.score = 0
        self.arrows_shot = 0
        self.wind_speed = 0
        self.level = 1
        self.active_arrow = None  # Track the most recent arrow for speed display
        
        # Persistent speed tracking
        self.last_h_speed = 0
        self.last_v_speed = 0
        self.last_total_speed = 0
        self.last_direction = "Ready to shoot"
        self.arrow_status = "No arrow in flight"
        
        # Generate initial targets
        self.generate_targets()
    
    def generate_targets(self):
        self.targets = []
        # Generate targets at different distances and heights
        for i in range(3 + self.level):
            x = random.randint(400, WINDOW_WIDTH - 100)
            y = random.randint(200, WINDOW_HEIGHT - GROUND_HEIGHT - 50)
            size = random.randint(30, 50)
            self.targets.append(Target(x, y, size))
    
    def shoot_arrow(self):
        arrow = Arrow(ARCHER_X, ARCHER_Y, self.angle, self.power)
        self.arrows.append(arrow)
        self.active_arrow = arrow  # Track this arrow for speed display
        self.arrows_shot += 1
    
    def update(self):
        # Update speed tracking
        if self.active_arrow and self.active_arrow.active:
            # Update current speeds
            self.last_h_speed = abs(self.active_arrow.velocity_x) * 10
            self.last_v_speed = abs(self.active_arrow.velocity_y) * 10
            self.last_total_speed = math.sqrt(self.active_arrow.velocity_x**2 + self.active_arrow.velocity_y**2) * 10
            
            if self.active_arrow.velocity_y < 0:
                self.last_direction = "↗ Rising"
            else:
                self.last_direction = "↘ Falling"
            self.arrow_status = "Arrow in flight"
        else:
            self.arrow_status = "No arrow in flight"
        
        # Update arrows
        for arrow in self.arrows[:]:  # Use slice to avoid modification during iteration
            arrow.update()
            
            # Check target hits
            if arrow.active:
                for target in self.targets:
                    points = target.check_hit(arrow.x, arrow.y)
                    if points > 0:
                        self.score += points
                        arrow.active = False
                        self.arrow_status = "Target hit!"
            
            # Clear active arrow reference if it becomes inactive
            if self.active_arrow == arrow and not arrow.active:
                self.active_arrow = None
                if self.arrow_status != "Target hit!":
                    self.arrow_status = "Arrow landed"
            
            # Remove inactive arrows that are done
            if not arrow.active and not arrow.trail:
                self.arrows.remove(arrow)
        
        # Check if all targets hit
        if all(target.hit for target in self.targets):
            self.level += 1
            self.generate_targets()
            self.arrow_status = "Level complete!"
    
    def draw_archer(self, screen):
        # Archer body
        pygame.draw.circle(screen, BROWN, (ARCHER_X, ARCHER_Y), 15)
        
        # Bow
        bow_length = 40
        bow_end_x = ARCHER_X + bow_length * math.cos(math.radians(self.angle))
        bow_end_y = ARCHER_Y - bow_length * math.sin(math.radians(self.angle))
        pygame.draw.line(screen, BROWN, (ARCHER_X, ARCHER_Y), (bow_end_x, bow_end_y), 3)
        
        # Aim line (shows trajectory prediction)
        for i in range(1, 20):
            t = i * 0.5
            pred_x = ARCHER_X + (self.power * math.cos(math.radians(self.angle)) * 0.3) * t
            pred_y = ARCHER_Y - (self.power * math.sin(math.radians(self.angle)) * 0.3) * t + 0.5 * 0.2 * t * t
            
            if pred_y >= WINDOW_HEIGHT - GROUND_HEIGHT:
                break
                
            pygame.draw.circle(screen, YELLOW, (int(pred_x), int(pred_y)), 2)
    
    def draw_ui(self, screen, font):
        # Angle display
        angle_text = font.render(f"Angle: {self.angle}°", True, WHITE)
        screen.blit(angle_text, (20, 20))
        
        # Power display
        power_text = font.render(f"Power: {self.power}%", True, WHITE)
        screen.blit(power_text, (20, 50))
        
        # Score
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (20, 80))
        
        # Arrows shot
        arrows_text = font.render(f"Arrows: {self.arrows_shot}", True, WHITE)
        screen.blit(arrows_text, (20, 110))
        
        # Level
        level_text = font.render(f"Level: {self.level}", True, WHITE)
        screen.blit(level_text, (20, 140))
        
        # Speed tracking - ALWAYS VISIBLE
        speed_title = font.render("Arrow Speed Tracker:", True, YELLOW)
        screen.blit(speed_title, (20, 180))
        
        # Status
        status_color = GREEN if self.active_arrow and self.active_arrow.active else GRAY
        status_text = font.render(f"Status: {self.arrow_status}", True, status_color)
        screen.blit(status_text, (20, 205))
        
        # Speed values (show last known values even when no arrow is active)
        if self.arrows_shot > 0:  # Only show if at least one arrow has been shot
            h_speed_text = font.render(f"Horizontal: {self.last_h_speed:.1f} units/s", True, GREEN)
            screen.blit(h_speed_text, (20, 230))
            
            v_speed_text = font.render(f"Vertical: {self.last_v_speed:.1f} units/s", True, RED)
            screen.blit(v_speed_text, (20, 255))
            
            total_speed_text = font.render(f"Total Speed: {self.last_total_speed:.1f} units/s", True, WHITE)
            screen.blit(total_speed_text, (20, 280))
            
            direction_text = font.render(f"Direction: {self.last_direction}", True, ORANGE)
            screen.blit(direction_text, (20, 305))
        else:
            # Show predicted values based on current angle and power
            predicted_h = self.power * math.cos(math.radians(self.angle)) * 3
            predicted_v = self.power * math.sin(math.radians(self.angle)) * 3
            predicted_total = math.sqrt(predicted_h**2 + predicted_v**2)
            
            pred_h_text = font.render(f"Predicted H: {predicted_h:.1f} units/s", True, GREEN)
            screen.blit(pred_h_text, (20, 230))
            
            pred_v_text = font.render(f"Predicted V: {predicted_v:.1f} units/s", True, RED)
            screen.blit(pred_v_text, (20, 255))
            
            pred_total_text = font.render(f"Predicted Total: {predicted_total:.1f} units/s", True, WHITE)
            screen.blit(pred_total_text, (20, 280))
            
            ready_text = font.render("Direction: Ready to shoot", True, ORANGE)
            screen.blit(ready_text, (20, 305))
        
        # Controls
        controls = [
            "Controls:",
            "↑/↓ - Adjust Angle",
            "←/→ - Adjust Power", 
            "SPACE - Shoot Arrow",
            "R - Reset Game",
            "ESC - Quit"
        ]
        
        start_y = WINDOW_HEIGHT - 180
        for i, text in enumerate(controls):
            color = YELLOW if i == 0 else WHITE
            control_text = font.render(text, True, color)
            screen.blit(control_text, (20, start_y + i * 25))
        
        # Physics info
        physics_info = [
            "Physics Concepts:",
            f"Launch Angle: {self.angle}° affects range",
            f"Initial Velocity: {self.power}% affects distance",
            "Gravity: Pulls arrow down over time",
            "Trajectory: Parabolic path",
            "",
            "Speed Components:",
            "Horizontal speed stays constant",
            "Vertical speed changes due to gravity",
            "Total speed = √(H² + V²)"
        ]
        
        info_start_y = 200
        for i, text in enumerate(physics_info):
            if text == "":
                continue
            color = GREEN if i == 0 or i == 6 else WHITE
            info_text = font.render(text, True, color)
            screen.blit(info_text, (WINDOW_WIDTH - 400, info_start_y + i * 25))

def draw_ground(screen):
    """Draw the ground"""
    pygame.draw.rect(screen, GREEN, (0, WINDOW_HEIGHT - GROUND_HEIGHT, WINDOW_WIDTH, GROUND_HEIGHT))

def main():
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Angle Archer - Physics Learning Game")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 24)
    
    game = ArcherGame()
    
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_UP:  # Increase angle
                    game.angle = min(90, game.angle + 2)
                elif event.key == pygame.K_DOWN:  # Decrease angle
                    game.angle = max(0, game.angle - 2)
                elif event.key == pygame.K_RIGHT:  # Increase power
                    game.power = min(100, game.power + 2)
                elif event.key == pygame.K_LEFT:  # Decrease power
                    game.power = max(10, game.power - 2)
                elif event.key == pygame.K_SPACE:  # Shoot arrow
                    game.shoot_arrow()
                elif event.key == pygame.K_r:  # Reset game
                    game = ArcherGame()
        
        # Update game
        game.update()
        
        # Clear screen
        screen.fill(BLACK)
        
        # Draw everything
        draw_ground(screen)
        
        # Draw targets
        for target in game.targets:
            target.draw(screen)
        
        # Draw arrows
        for arrow in game.arrows:
            arrow.draw(screen)
        
        # Draw archer and UI
        game.draw_archer(screen)
        game.draw_ui(screen, font)
        
        pygame.display.flip()
        clock.tick(60)  # 60 FPS
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
