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
        
        # Physics with air resistance
        self.velocity_x = power * math.cos(self.angle) * 0.3
        self.velocity_y = -power * math.sin(self.angle) * 0.3  # Negative because y increases downward
        self.gravity = 0.2
        
        # Air resistance parameters
        self.air_density = 1.225  # kg/m³ (air density at sea level)
        self.drag_coefficient = 0.47  # Drag coefficient for a sphere (arrow approximation)
        self.cross_sectional_area = 0.0001  # m² (cross-sectional area of arrow)
        self.mass = 0.02  # kg (mass of arrow ~20 grams)
        self.air_resistance_factor = 0.001  # Scaling factor for game balance
        
        self.active = True
        self.trail = []
        
    def update(self):
        if not self.active:
            return
            
        # Store position for trail
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 30:  # Limit trail length
            self.trail.pop(0)
        
        # Calculate current speed for air resistance
        speed = math.sqrt(self.velocity_x**2 + self.velocity_y**2)
        
        # Calculate air resistance force
        # F_drag = 0.5 * ρ * Cd * A * v²
        if speed > 0:  # Avoid division by zero
            drag_force = 0.5 * self.air_density * self.drag_coefficient * self.cross_sectional_area * speed**2
            drag_force *= self.air_resistance_factor  # Scale for game balance
            
            # Calculate drag acceleration components (opposite to velocity direction)
            drag_acceleration_x = -(drag_force / self.mass) * (self.velocity_x / speed)
            drag_acceleration_y = -(drag_force / self.mass) * (self.velocity_y / speed)
            
            # Apply air resistance to velocity
            self.velocity_x += drag_acceleration_x
            self.velocity_y += drag_acceleration_y
        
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
            # Arrow tip (points in direction of velocity)
            if self.velocity_x != 0 or self.velocity_y != 0:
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
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Generate random targets
        self.generate_targets()
        
    def generate_targets(self):
        self.targets = []
        for _ in range(5):
            x = random.randint(300, WINDOW_WIDTH - 100)
            y = random.randint(100, WINDOW_HEIGHT - GROUND_HEIGHT - 100)
            size = random.randint(25, 50)
            self.targets.append(Target(x, y, size))
    
    def shoot_arrow(self):
        arrow = Arrow(ARCHER_X, ARCHER_Y, self.angle, self.power)
        self.arrows.append(arrow)
    
    def update(self):
        # Update arrows
        for arrow in self.arrows[:]:  # Use slice to avoid modification during iteration
            arrow.update()
            
            # Check for target hits
            if arrow.active:
                for target in self.targets:
                    points = target.check_hit(arrow.x, arrow.y)
                    if points > 0:
                        self.score += points
                        arrow.active = False  # Stop arrow on hit
            
            # Remove inactive arrows that have no trail
            if not arrow.active and not arrow.trail:
                self.arrows.remove(arrow)
    
    def draw(self, screen):
        # Clear screen
        screen.fill(WHITE)
        
        # Draw ground
        pygame.draw.rect(screen, GREEN, (0, WINDOW_HEIGHT - GROUND_HEIGHT, WINDOW_WIDTH, GROUND_HEIGHT))
        
        # Draw archer (simple stick figure)
        pygame.draw.circle(screen, BLACK, (ARCHER_X, ARCHER_Y - 20), 10)  # Head
        pygame.draw.line(screen, BLACK, (ARCHER_X, ARCHER_Y - 10), (ARCHER_X, ARCHER_Y + 20), 3)  # Body
        pygame.draw.line(screen, BLACK, (ARCHER_X, ARCHER_Y), (ARCHER_X - 15, ARCHER_Y + 10), 2)  # Left arm
        pygame.draw.line(screen, BLACK, (ARCHER_X, ARCHER_Y), (ARCHER_X + 15, ARCHER_Y + 10), 2)  # Right arm
        pygame.draw.line(screen, BLACK, (ARCHER_X, ARCHER_Y + 20), (ARCHER_X - 10, ARCHER_Y + 40), 2)  # Left leg
        pygame.draw.line(screen, BLACK, (ARCHER_X, ARCHER_Y + 20), (ARCHER_X + 10, ARCHER_Y + 40), 2)  # Right leg
        
        # Draw bow
        bow_end_x = ARCHER_X + 30 * math.cos(math.radians(self.angle))
        bow_end_y = ARCHER_Y - 30 * math.sin(math.radians(self.angle))
        pygame.draw.line(screen, BROWN, (ARCHER_X, ARCHER_Y), (bow_end_x, bow_end_y), 3)
        
        # Draw angle indicator
        angle_line_x = ARCHER_X + 50 * math.cos(math.radians(self.angle))
        angle_line_y = ARCHER_Y - 50 * math.sin(math.radians(self.angle))
        pygame.draw.line(screen, BLUE, (ARCHER_X, ARCHER_Y), (angle_line_x, angle_line_y), 2)
        
        # Draw targets
        for target in self.targets:
            target.draw(screen)
        
        # Draw arrows
        for arrow in self.arrows:
            arrow.draw(screen)
        
        # Draw UI
        angle_text = self.font.render(f"Angle: {self.angle}°", True, BLACK)
        power_text = self.font.render(f"Power: {self.power}%", True, BLACK)
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        
        screen.blit(angle_text, (10, 10))
        screen.blit(power_text, (10, 50))
        screen.blit(score_text, (10, 90))
        
        # Draw air resistance info
        air_resistance_text = self.small_font.render("WITH AIR RESISTANCE", True, RED)
        physics_text = self.small_font.render("Drag Force = 0.5 * ρ * Cd * A * v²", True, BLUE)
        screen.blit(air_resistance_text, (WINDOW_WIDTH - 200, 10))
        screen.blit(physics_text, (WINDOW_WIDTH - 250, 30))
        
        # Draw controls
        controls = [
            "Controls:",
            "↑/↓ - Adjust angle",
            "←/→ - Adjust power", 
            "SPACE - Shoot arrow",
            "R - Reset targets",
            "Q - Quit"
        ]
        
        for i, control in enumerate(controls):
            color = BLACK if i == 0 else GRAY
            control_text = self.small_font.render(control, True, color)
            screen.blit(control_text, (10, WINDOW_HEIGHT - 150 + i * 20))
    
    def handle_input(self, keys):
        if keys[pygame.K_UP] and self.angle < 90:
            self.angle += 1
        if keys[pygame.K_DOWN] and self.angle > 0:
            self.angle -= 1
        if keys[pygame.K_RIGHT] and self.power < 100:
            self.power += 1
        if keys[pygame.K_LEFT] and self.power > 0:
            self.power -= 1

def main():
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Archer Game - With Air Resistance")
    clock = pygame.time.Clock()
    
    game = ArcherGame()
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    game.shoot_arrow()
                elif event.key == pygame.K_r:
                    game.generate_targets()
                    game.arrows = []
                    game.score = 0
                elif event.key == pygame.K_q:
                    running = False
        
        # Handle continuous key presses
        keys = pygame.key.get_pressed()
        game.handle_input(keys)
        
        # Update game
        game.update()
        
        # Draw everything
        game.draw(screen)
        
        # Update display
        pygame.display.flip()
        clock.tick(60)  # 60 FPS
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
