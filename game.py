# game_economy.py
import time

class GameEconomy:
    """Manages all economic and resource systems"""
    
    def __init__(self):
        # Starting resources
        self.money = 100
        self.wood = 0
        self.wheat = 0
        self.gold = 0
        
        # Income rates (per second)
        self.base_money_rate = 2.0
        self.money_bonus_rate = 0
        
        self.wood_rate = 0
        self.wheat_rate = 0
        self.gold_rate = 0
        
        # Time tracking
        self.last_update = time.time()
        
        # Building costs
        self.building_costs = {
            "market_stall": 50,
            "archer_barracks": 100,
            "knight_barracks": 150,
            "lumberjack_camp": 80,
            "farm": 80,
            "mine": 120,
            "wall": 20,
            "tower": 200,
        }
        
        # Boat requirements
        self.boat_requirements = {
            "wood": 500,
            "wheat": 500,
            "gold": 500
        }
    
    def update(self, dt):
        """Update resources based on time elapsed"""
        # Money generation
        total_money_rate = self.base_money_rate + self.money_bonus_rate
        self.money += total_money_rate * dt
        
        # Resource generation
        self.wood += self.wood_rate * dt
        self.wheat += self.wheat_rate * dt
        self.gold += self.gold_rate * dt
    
    def can_afford(self, building_type):
        """Check if player can afford a building"""
        cost = self.building_costs.get(building_type, 0)
        return self.money >= cost
    
    def purchase(self, building_type):
        """Deduct cost and return success"""
        cost = self.building_costs.get(building_type, 0)
        if self.money >= cost:
            self.money -= cost
            return True
        return False
    
    def add_building_bonus(self, building_type):
        """Add passive income from buildings"""
        if building_type == "market_stall":
            self.money_bonus_rate += 1.0
        elif building_type == "lumberjack_camp":
            self.wood_rate += 1.0
        elif building_type == "farm":
            self.wheat_rate += 1.0
        elif building_type == "mine":
            self.gold_rate += 1.0
    
    def can_build_boat(self):
        """Check if player has enough resources for boat"""
        return (self.wood >= self.boat_requirements["wood"] and
                self.wheat >= self.boat_requirements["wheat"] and
                self.gold >= self.boat_requirements["gold"])


# enemy.py
import pygame as p
import random

class Enemy:
    """Individual enemy unit"""
    
    def __init__(self, spawn_side, x, y, enemy_type="basic"):
        self.x = x
        self.y = y
        self.spawn_side = spawn_side  # "left" or "right"
        self.enemy_type = enemy_type
        
        # Stats based on type
        if enemy_type == "basic":
            self.max_hp = 50
            self.hp = 50
            self.damage = 10
            self.speed = 30
            self.color = (200, 50, 50)
        elif enemy_type == "fast":
            self.max_hp = 30
            self.hp = 30
            self.damage = 5
            self.speed = 60
            self.color = (255, 100, 100)
        elif enemy_type == "tank":
            self.max_hp = 150
            self.hp = 150
            self.damage = 25
            self.speed = 15
            self.color = (150, 20, 20)
        
        # Movement direction
        self.direction = 1 if spawn_side == "left" else -1
        
        # Combat
        self.attack_cooldown = 1.0
        self.attack_timer = 0
        self.target = None
        
        self.alive = True
        self.size = 24
    
    def update(self, dt, defenders):
        """Update enemy position and combat"""
        if not self.alive:
            return
        
        self.attack_timer = max(0, self.attack_timer - dt)
        
        # Check for nearby defenders to attack
        self.target = None
        for defender in defenders:
            if defender.alive:
                dist = abs(self.x - defender.x)
                if dist < 50:  # Attack range
                    self.target = defender
                    break
        
        # Move or attack
        if self.target and self.attack_timer == 0:
            self.attack(self.target)
            self.attack_timer = self.attack_cooldown
        else:
            # Move towards center
            self.x += self.speed * self.direction * dt
    
    def attack(self, target):
        """Deal damage to target"""
        target.take_damage(self.damage)
    
    def take_damage(self, amount):
        """Receive damage"""
        self.hp -= amount
        if self.hp <= 0:
            self.alive = False
    
    def draw(self, surface):
        """Draw enemy"""
        if not self.alive:
            return
        
        # Draw enemy body
        rect = p.Rect(int(self.x - self.size/2), int(self.y - self.size/2), 
                      self.size, self.size)
        p.draw.rect(surface, self.color, rect)
        p.draw.rect(surface, (100, 20, 20), rect, 2)
        
        # Draw health bar
        hp_width = 30
        hp_height = 4
        hp_rect = p.Rect(int(self.x - hp_width/2), int(self.y - self.size/2 - 8), 
                         hp_width, hp_height)
        p.draw.rect(surface, (50, 50, 50), hp_rect)
        
        hp_percent = self.hp / self.max_hp
        hp_fill = p.Rect(hp_rect.x, hp_rect.y, int(hp_width * hp_percent), hp_height)
        p.draw.rect(surface, (0, 255, 0), hp_fill)


class EnemyManager:
    """Manages enemy spawning and waves"""
    
    def __init__(self, screen_width, screen_height):
        self.enemies = []
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Spawn settings
        self.spawn_timer = 0
        self.spawn_interval = 5.0  # seconds between spawns
        self.wave_number = 0
        self.enemies_per_wave = 3
        
        self.spawn_y = screen_height // 2  # Middle of screen
    
    def update(self, dt, defenders):
        """Update all enemies and spawning"""
        self.spawn_timer += dt
        
        # Spawn new wave
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_wave()
            self.spawn_timer = 0
        
        # Update all enemies
        for enemy in self.enemies[:]:
            enemy.update(dt, defenders)
            
            # Remove dead enemies
            if not enemy.alive:
                self.enemies.remove(enemy)
            
            # Remove enemies that went off screen
            if enemy.x < -50 or enemy.x > self.screen_width + 50:
                self.enemies.remove(enemy)
    
    def spawn_wave(self):
        """Spawn a new wave of enemies"""
        self.wave_number += 1
        
        # Increase difficulty over time
        enemy_count = self.enemies_per_wave + (self.wave_number // 3)
        
        for i in range(enemy_count):
            # Randomize spawn side
            side = random.choice(["left", "right"])
            x = 50 if side == "left" else self.screen_width - 50
            y = self.spawn_y + random.randint(-100, 100)
            
            # Random enemy type (harder enemies in later waves)
            if self.wave_number < 3:
                enemy_type = "basic"
            else:
                enemy_type = random.choices(
                    ["basic", "fast", "tank"],
                    weights=[5, 3, 2]
                )[0]
            
            enemy = Enemy(side, x, y, enemy_type)
            self.enemies.append(enemy)
    
    def draw(self, surface):
        """Draw all enemies"""
        for enemy in self.enemies:
            enemy.draw(surface)


# defender.py
class Defender:
    """Defensive unit (archer, knight, etc.)"""
    
    def __init__(self, x, y, unit_type="archer"):
        self.x = x
        self.y = y
        self.unit_type = unit_type
        
        # Stats based on type
        if unit_type == "archer":
            self.max_hp = 60
            self.hp = 60
            self.damage = 15
            self.attack_range = 200
            self.attack_cooldown = 1.0
            self.color = (50, 100, 200)
        elif unit_type == "knight":
            self.max_hp = 100
            self.hp = 100
            self.damage = 25
            self.attack_range = 50
            self.attack_cooldown = 1.5
            self.color = (100, 100, 200)
        
        self.attack_timer = 0
        self.target = None
        self.alive = True
        self.size = 28
    
    def update(self, dt, enemies):
        """Update defender combat"""
        if not self.alive:
            return
        
        self.attack_timer = max(0, self.attack_timer - dt)
        
        # Find nearest enemy in range
        self.target = None
        min_dist = self.attack_range
        
        for enemy in enemies:
            if enemy.alive:
                dist = abs(self.x - enemy.x)
                if dist < min_dist:
                    min_dist = dist
                    self.target = enemy
        
        # Attack if target in range
        if self.target and self.attack_timer == 0:
            self.attack(self.target)
            self.attack_timer = self.attack_cooldown
    
    def attack(self, target):
        """Deal damage to target"""
        target.take_damage(self.damage)
    
    def take_damage(self, amount):
        """Receive damage"""
        self.hp -= amount
        if self.hp <= 0:
            self.alive = False
    
    def draw(self, surface):
        """Draw defender"""
        if not self.alive:
            return
        
        # Draw unit body
        rect = p.Rect(int(self.x - self.size/2), int(self.y - self.size/2), 
                      self.size, self.size)
        p.draw.rect(surface, self.color, rect)
        p.draw.rect(surface, (30, 30, 100), rect, 2)
        
        # Draw health bar
        hp_width = 30
        hp_height = 4
        hp_rect = p.Rect(int(self.x - hp_width/2), int(self.y - self.size/2 - 8), 
                         hp_width, hp_height)
        p.draw.rect(surface, (50, 50, 50), hp_rect)
        
        hp_percent = self.hp / self.max_hp
        hp_fill = p.Rect(hp_rect.x, hp_rect.y, int(hp_width * hp_percent), hp_height)
        p.draw.rect(surface, (0, 255, 0), hp_fill)
        
        # Draw attack range indicator (subtle circle)
        if self.target:
            p.draw.circle(surface, (100, 100, 100), (int(self.x), int(self.y)), 
                         self.attack_range, 1)


# building.py
class Building:
    """Represents a placed building on the map"""
    
    def __init__(self, building_type, grid_x, grid_y, pixel_x, pixel_y):
        self.building_type = building_type
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.pixel_x = pixel_x
        self.pixel_y = pixel_y
        
        # Visual properties
        self.colors = {
            "market_stall": (200, 150, 50),
            "archer_barracks": (100, 100, 150),
            "knight_barracks": (150, 100, 100),
            "lumberjack_camp": (139, 90, 43),
            "farm": (100, 200, 100),
            "mine": (120, 120, 120),
            "wall": (80, 80, 80),
            "tower": (100, 100, 100),
            "bonfire": (255, 150, 50),
        }
        
        self.color = self.colors.get(building_type, (150, 150, 150))
        self.width = 32
        self.height = 32
    
    def draw(self, surface):
        """Draw building"""
        rect = p.Rect(self.pixel_x, self.pixel_y, self.width, self.height)
        p.draw.rect(surface, self.color, rect)
        p.draw.rect(surface, (50, 50, 50), rect, 2)
        
        # Draw building icon/label
        font = p.font.Font(None, 16)
        label = self.building_type[:3].upper()
        text = font.render(label, True, (255, 255, 255))
        text_rect = text.get_rect(center=rect.center)
        surface.blit(text, text_rect)


# main_game.py - Complete integrated game
import pygame as p
import sys

# Initialize Pygame
p.init()
SCREEN_WIDTH = 1152
SCREEN_HEIGHT = 672
screen = p.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
p.display.set_caption("Tower Defense - Escape the Island")
clock = p.time.Clock()
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
GREEN = (50, 200, 50)
RED = (200, 50, 50)
BLUE = (50, 100, 200)
GOLD = (255, 215, 0)

# Game states
STATE_PLAYING = "playing"
STATE_VICTORY = "victory"
STATE_DEFEAT = "defeat"


class TDGame:
    """Main game class"""
    
    def __init__(self):
        self.state = STATE_PLAYING
        
        # Core systems
        self.economy = GameEconomy()
        self.enemy_manager = EnemyManager(SCREEN_WIDTH, SCREEN_HEIGHT)
        
        # Buildings and units
        self.buildings = []
        self.defenders = []
        
        # Initial bonfire
        bonfire_x = SCREEN_WIDTH // 2
        bonfire_y = SCREEN_HEIGHT // 2
        self.bonfire = Building("bonfire", 0, 0, bonfire_x - 16, bonfire_y - 16)
        self.buildings.append(self.bonfire)
        
        # Building mode
        self.build_mode = False
        self.selected_building = None
        self.build_menu_buttons = self.create_build_menu()
        
        # UI
        self.font = p.font.Font(None, 28)
        self.small_font = p.font.Font(None, 20)
        
        # Victory button
        self.boat_button_rect = p.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 60, 140, 50)
    
    def create_build_menu(self):
        """Create building menu buttons"""
        buttons = []
        button_width = 120
        button_height = 35
        start_x = 10
        start_y = 60
        spacing = 5
        
        building_types = [
            "market_stall",
            "archer_barracks",
            "knight_barracks",
            "lumberjack_camp",
            "farm",
            "mine",
            "wall",
            "tower"
        ]
        
        for i, building_type in enumerate(building_types):
            rect = p.Rect(start_x, start_y + i * (button_height + spacing), 
                         button_width, button_height)
            cost = self.economy.building_costs[building_type]
            buttons.append((building_type, rect, cost))
        
        return buttons
    
    def handle_events(self):
        """Handle user input"""
        for event in p.event.get():
            if event.type == p.QUIT:
                return False
            
            if event.type == p.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                
                # Check build menu clicks
                for building_type, rect, cost in self.build_menu_buttons:
                    if rect.collidepoint(mouse_pos):
                        if self.economy.can_afford(building_type):
                            self.selected_building = building_type
                            self.build_mode = True
                
                # Check boat button
                if self.boat_button_rect.collidepoint(mouse_pos):
                    if self.economy.can_build_boat():
                        self.state = STATE_VICTORY
                
                # Place building
                if self.build_mode and self.selected_building:
                    if self.place_building(mouse_pos):
                        self.build_mode = False
                        self.selected_building = None
            
            if event.type == p.KEYDOWN:
                if event.key == p.K_ESCAPE:
                    self.build_mode = False
                    self.selected_building = None
        
        return True
    
    def place_building(self, mouse_pos):
        """Place a building at mouse position"""
        x, y = mouse_pos
        
        # Don't place on UI
        if x < 150 or y < 50:
            return False
        
        # Check if we can afford it
        if not self.economy.can_afford(self.selected_building):
            return False
        
        # Check for overlap with existing buildings
        for building in self.buildings:
            dist = ((x - building.pixel_x) ** 2 + (y - building.pixel_y) ** 2) ** 0.5
            if dist < 40:
                return False
        
        # Purchase and place
        if self.economy.purchase(self.selected_building):
            building = Building(self.selected_building, 0, 0, x - 16, y - 16)
            self.buildings.append(building)
            
            # Add economic bonus
            self.economy.add_building_bonus(self.selected_building)
            
            # Spawn defender for barracks
            if self.selected_building == "archer_barracks":
                defender = Defender(x, y, "archer")
                self.defenders.append(defender)
            elif self.selected_building == "knight_barracks":
                defender = Defender(x, y, "knight")
                self.defenders.append(defender)
            
            return True
        
        return False
    
    def update(self, dt):
        """Update game state"""
        if self.state != STATE_PLAYING:
            return
        
        # Update economy
        self.economy.update(dt)
        
        # Update defenders
        for defender in self.defenders[:]:
            defender.update(dt, self.enemy_manager.enemies)
            if not defender.alive:
                self.defenders.remove(defender)
        
        # Update enemies
        self.enemy_manager.update(dt, self.defenders)
        
        # Check defeat condition (bonfire destroyed)
        for enemy in self.enemy_manager.enemies:
            if enemy.alive:
                dist = ((enemy.x - self.bonfire.pixel_x) ** 2 + 
                       (enemy.y - self.bonfire.pixel_y) ** 2) ** 0.5
                if dist < 30:
                    self.state = STATE_DEFEAT
    
    def draw(self):
        """Draw everything"""
        screen.fill((30, 50, 40))
        
        # Draw buildings
        for building in self.buildings:
            building.draw(screen)
        
        # Draw defenders
        for defender in self.defenders:
            defender.draw(screen)
        
        # Draw enemies
        self.enemy_manager.draw(screen)
        
        # Draw UI
        self.draw_ui()
        
        # Draw build mode preview
        if self.build_mode and self.selected_building:
            mouse_pos = p.mouse.get_pos()
            preview_rect = p.Rect(mouse_pos[0] - 16, mouse_pos[1] - 16, 32, 32)
            p.draw.rect(screen, (100, 255, 100), preview_rect, 2)
        
        # Draw victory/defeat screens
        if self.state == STATE_VICTORY:
            self.draw_victory()
        elif self.state == STATE_DEFEAT:
            self.draw_defeat()
    
    def draw_ui(self):
        """Draw user interface"""
        # Background panel
        panel_rect = p.Rect(0, 0, 150, SCREEN_HEIGHT)
        p.draw.rect(screen, (40, 40, 40), panel_rect)
        p.draw.rect(screen, (80, 80, 80), panel_rect, 2)
        
        # Resources
        y_offset = 10
        resources = [
            (f"Money: ${int(self.economy.money)}", GOLD),
            (f"Wood: {int(self.economy.wood)}", (139, 90, 43)),
            (f"Wheat: {int(self.economy.wheat)}", (200, 180, 100)),
            (f"Gold: {int(self.economy.gold)}", GOLD),
        ]
        
        for text, color in resources:
            surf = self.small_font.render(text, True, color)
            screen.blit(surf, (10, y_offset))
            y_offset += 25
        
        # Build menu
        for building_type, rect, cost in self.build_menu_buttons:
            # Button background
            can_afford = self.economy.can_afford(building_type)
            color = GREEN if can_afford else RED
            p.draw.rect(screen, color, rect)
            p.draw.rect(screen, WHITE, rect, 2)
            
            # Button text
            label = building_type.replace("_", " ").title()
            text = self.small_font.render(label[:12], True, WHITE)
            screen.blit(text, (rect.x + 5, rect.y + 5))
            
            cost_text = self.small_font.render(f"${cost}", True, WHITE)
            screen.blit(cost_text, (rect.x + 5, rect.y + 20))
        
        # Boat build button
        can_build = self.economy.can_build_boat()
        boat_color = GREEN if can_build else GRAY
        p.draw.rect(screen, boat_color, self.boat_button_rect)
        p.draw.rect(screen, WHITE, self.boat_button_rect, 3)
        
        boat_text = self.font.render("BUILD BOAT", True, WHITE)
        text_rect = boat_text.get_rect(center=self.boat_button_rect.center)
        screen.blit(boat_text, text_rect)
        
        # Boat requirements
        req_y = self.boat_button_rect.y - 70
        req_text = self.small_font.render("Boat Needs:", True, WHITE)
        screen.blit(req_text, (self.boat_button_rect.x, req_y))
        
        requirements = [
            (f"Wood: {int(self.economy.wood)}/500", self.economy.wood >= 500),
            (f"Wheat: {int(self.economy.wheat)}/500", self.economy.wheat >= 500),
            (f"Gold: {int(self.economy.gold)}/500", self.economy.gold >= 500),
        ]
        
        for i, (text, complete) in enumerate(requirements):
            color = GREEN if complete else RED
            surf = self.small_font.render(text, True, color)
            screen.blit(surf, (self.boat_button_rect.x, req_y + 20 + i * 15))
        
        # Wave info
        wave_text = self.small_font.render(
            f"Wave: {self.enemy_manager.wave_number}", True, WHITE)
        screen.blit(wave_text, (SCREEN_WIDTH - 120, 10))
    
    def draw_victory(self):
        """Draw victory screen"""
        overlay = p.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 100, 0))
        screen.blit(overlay, (0, 0))
        
        victory_text = self.font.render("VICTORY! You escaped the island!", True, WHITE)
        text_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(victory_text, text_rect)
    
    def draw_defeat(self):
        """Draw defeat screen"""
        overlay = p.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((100, 0, 0))
        screen.blit(overlay, (0, 0))
        
        defeat_text = self.font.render("DEFEAT! The bonfire was destroyed!", True, WHITE)
        text_rect = defeat_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(defeat_text, text_rect)


# Main game loop
def main():
    game = TDGame()
    running = True
    
    while running:
        dt = clock.tick(FPS) / 1000.0
        
        running = game.handle_events()
        game.update(dt)
        game.draw()
        
        p.display.flip()
    
    p.quit()
    sys.exit()


if __name__ == "__main__":
    main()