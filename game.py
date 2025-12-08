import pygame as p
import random
import time
import math
import os
from PIL import Image

# --- CONFIGURATION ---
SCREEN_WIDTH = 1152
SCREEN_HEIGHT = 672
GROUND_Y = 450
BASE_CENTER_X = SCREEN_WIDTH // 2
FPS = 60
GRAVITY = 980 # Pixels per second squared, used for projectile arc
SCORE_FILE = "scores.txt"

# Colors
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
GREEN = (50, 200, 50)
GRAY = (100, 100, 100)
BROWN = (139, 90, 43)
RED = (255, 0, 0) 
BLUE = (100, 100, 255)

p.init()

# ==============================================================================
# 1. ASSET AND ANIMATION DATA (UNCHANGED)
# ==============================================================================

# Define frame indices for animation states
frame_data = {
    "archer": {"move": [0, 1], "attack": [2, 3, 4, 5, 6], "die": [7, 8, 9, 10, 11, 12], "idle": [0]},
    "knight": {"move": [0, 1], "attack": [2, 3, 4, 5], "die": [6, 7, 8, 9, 10], "idle": [0]},
    "lancer": {"move": [0, 1], "attack": [2, 3, 4], "die": [5, 6, 7, 8], "idle": [0]}
}

# Define sprite sheet details for loading
animation_ext_data = {
    "knight": {"sprite_name": "knight-sprite", "sprite_path": "assets/characters/", "frame_width": 16, "frame_height": 16, "scale": 3, "dir": "col"},
    "archer": {"sprite_name": "archer-sprite", "sprite_path": "assets/characters/", "frame_width": 16, "frame_height": 16, "scale": 3, "dir": "col"},
    "lancer": {"sprite_name": "lancer-sprite", "sprite_path": "assets/characters/", "frame_width": 16, "frame_height": 16, "scale": 3, "dir": "col"},
    "bonfire_anim": {"sprite_name": "fire-sprite", "sprite_path": "assets/tileset/", "frame_width": 28, "frame_height": 53, "scale": 2, "dir": "row"},
}

_building_image_cache = {}
_frame_cache = {}


class SpriteSheetHandler:
    def image_picker(self, image_name, path="assets/buildings/"):
        filepath = os.path.join(path, image_name + ".png")
        try:
            if path == "assets/tileset/items/":
                img_surf = p.image.load(filepath).convert_alpha()
                return img_surf
            
            img = Image.open(filepath)
            return img
        
        except FileNotFoundError:
            if path == "assets/tileset/items/":
                surf = p.Surface((48, 48), p.SRCALPHA)
                surf.fill((255, 0, 0))
                return surf
            else:
                return Image.new('RGBA', (48, 48), color=(255, 0, 0, 255))


    def extract_animation(self, sprite_name, sprite_path, frame_width, frame_height, scale=3, dir="col"):
        sprite = self.image_picker(sprite_name, sprite_path)
        
        if isinstance(sprite, p.Surface):
            return []
            
        frames = []
        w, h = sprite.size
        
        if dir == "col":
            count = h // frame_height
            for i in range(count):
                box = (0, i * frame_height, frame_width, (i + 1) * frame_height)
                frame = sprite.crop(box)
                if scale != 1:
                    frame = frame.resize((frame_width * scale, frame_height * scale), Image.NEAREST)
                frames.append(frame)
        else:
            count = w // frame_width
            for i in range(count):
                box = (i * frame_width, 0, (i + 1) * frame_width, frame_height)
                frame = sprite.crop(box)
                if scale != 1:
                    frame = frame.resize((frame_width * scale, frame_height * scale), Image.NEAREST)
                frames.append(frame)
        return frames

def load_animation_frames(character_type):
    if character_type in _frame_cache:
        return _frame_cache[character_type]
        
    data = animation_ext_data.get(character_type)
    if not data and character_type == "bonfire_anim":
        data = animation_ext_data["bonfire_anim"]

    if not data: return []
        
    handler = SpriteSheetHandler()
    pil_frames = handler.extract_animation(**data)
    
    pygame_frames = []
    for pil_img in pil_frames:
        surf = p.image.fromstring(pil_img.tobytes(), pil_img.size, pil_img.mode).convert_alpha()
        pygame_frames.append(surf)
        
    _frame_cache[character_type] = pygame_frames
    return pygame_frames

def load_static_image_with_scale(sprite_name, scale=2):
    cache_key = f"{sprite_name}_scale{scale}"
    if cache_key in _building_image_cache:
        return _building_image_cache[cache_key]
        
    handler = SpriteSheetHandler()
    raw_surf = handler.image_picker(sprite_name, "assets/tileset/items/") 
    
    if raw_surf and raw_surf.get_width() > 1:
        new_width = raw_surf.get_width() * scale
        new_height = raw_surf.get_height() * scale
        scaled_surf = p.transform.scale(raw_surf, (new_width, new_height))
        _building_image_cache[cache_key] = scaled_surf
        return scaled_surf
    
    _building_image_cache[cache_key] = raw_surf
    return raw_surf


class Character(p.sprite.Sprite):
    def __init__(self, health, damage, speed, direction, atk_range, state, character_type, all_frames, position, team="ally"):
        super().__init__()
        
        self.health = health
        self.dmg = damage
        self.speed = speed
        # Direction: 1 for Right, -1 for Left
        self.dir = 1 if direction == "right" else -1 
        self.atk_range = atk_range
        self.state = state
        self.position = list(position)
        self.team = team 
        self.character_type = character_type

        self.frame_index = 0
        self.animation_speed = 0.10
        self.accumulator = 0.0
        
        self.is_flashing = False
        self.flash_timer = 0.0
        self.flash_duration = 0.15

        self.all_pygame_frames = all_frames
        self.state_frames = {} 
        self.tinted_frames = {}
        
        if character_type in frame_data:
            frame_map = frame_data[character_type]
            
            for anim_state, indices in frame_map.items():
                self.state_frames[anim_state] = [self.all_pygame_frames[i] for i in indices if i < len(self.all_pygame_frames)]
            
            color = (80, 120, 255, 150) if team == "ally" else (255, 80, 80, 150)
            
            for state, frames in self.state_frames.items():
                self.tinted_frames[state] = []
                for surf in frames:
                    tinted = surf.copy()
                    tinted.fill(color, special_flags=p.BLEND_RGBA_MULT)
                    self.tinted_frames[state].append(tinted)

        if character_type == "bonfire_anim":
            self.state_frames["idle"] = all_frames
        
        current_frames = self.get_current_frame_list()
        if current_frames:
            self.image = current_frames[0]
            # FIX: Source asset faces LEFT. 
            # If we want to face RIGHT (1), we must flip.
            # If we want to face LEFT (-1), we use the original.
            if self.dir == 1: 
                self.image = p.transform.flip(self.image, True, False)
            self.rect = self.image.get_rect(midbottom=self.position)
        else:
            self.image = p.Surface((48, 48), p.SRCALPHA)
            self.image.fill((255, 0, 255))
            self.rect = self.image.get_rect(midbottom=self.position)

    def set_state(self, new_state):
        if self.state != new_state:
            self.state = new_state
            self.frame_index = 0
            self.accumulator = 0.0
            
    def take_damage(self):
        self.is_flashing = True
        self.flash_timer = self.flash_duration

    def get_current_frame_list(self):
        state_key = self.state if self.state in self.tinted_frames else "idle"
        
        if self.character_type == "bonfire_anim":
            return self.state_frames["idle"]
        
        if self.is_flashing:
            if state_key in self.state_frames:
                return self.state_frames[state_key]
        
        if self.tinted_frames and state_key in self.tinted_frames:
             return self.tinted_frames[state_key]
        
        if state_key in self.state_frames:
            return self.state_frames[state_key]
            
        return []

    def state_machine(self, dt):
        
        current_frames = self.get_current_frame_list()
        
        if not current_frames:
            self.rect.midbottom = self.position
            return

        dt = min(dt, 0.25)
        
        if self.is_flashing:
            self.flash_timer -= dt
            if self.flash_timer <= 0:
                self.is_flashing = False

        self.accumulator += dt
        while self.accumulator >= self.animation_speed:
            self.accumulator -= self.animation_speed
            self.frame_index = (self.frame_index + 1) % len(current_frames) 

        if self.state == "move":
            self.position[0] += self.speed * self.dir * dt
        
        image_to_use = current_frames[self.frame_index].copy()
        
        if self.is_flashing:
            flash_surf = p.Surface(image_to_use.get_size(), p.SRCALPHA)
            flash_surf.fill(RED)
            flash_surf.set_alpha(150) 
            image_to_use.blit(flash_surf, (0, 0), special_flags=p.BLEND_RGBA_MULT)
        
        # FIX: Source asset faces LEFT.
        # If dir is 1 (Right), FLIP the image to face Right.
        # If dir is -1 (Left), use original image (already faces Left).
        if self.dir == 1: 
            self.image = p.transform.flip(image_to_use, True, False)
        else: 
            self.image = image_to_use
            
        self.rect = self.image.get_rect(midbottom=self.position)

    def draw(self, surface):
        surface.blit(self.image, self.rect)

# ==============================================================================
# 2. PROJECTILE CLASS (UNCHANGED)
# ==============================================================================

class ArrowProjectile(p.sprite.Sprite):
    def __init__(self, start_pos, target_unit, damage):
        super().__init__()
        
        self.damage = damage
        self.target = target_unit
        self.start_pos = start_pos
        
        if hasattr(target_unit, 'character') and target_unit.character.rect:
             self.end_pos = (target_unit.x, target_unit.character.rect.top)
        else:
             self.end_pos = (target_unit.x, target_unit.ground_y) 
             
        self.is_hit = False
        
        self.start_time = time.time()
        dist = abs(self.end_pos[0] - self.start_pos[0])
        self.flight_time = max(0.4, min(1.0, dist / 400)) 
        
        dx = self.end_pos[0] - self.start_pos[0]
        dy = self.end_pos[1] - self.start_pos[1]
        
        self.vx = dx / self.flight_time
        self.vy0 = (dy - 0.5 * GRAVITY * self.flight_time**2) / self.flight_time
        
        self.pos = list(start_pos)
        self.image = p.Surface((10, 2), p.SRCALPHA)
        self.image.fill(BROWN)
        self.rect = self.image.get_rect(center=self.pos)
        
    def update(self, dt):
        if self.is_hit:
            return
            
        t = time.time() - self.start_time
        
        if t >= self.flight_time:
            self.is_hit = True
            if self.target and hasattr(self.target, 'alive') and self.target.alive: 
                 self.target.take_damage(self.damage)
            return

        new_x = self.start_pos[0] + self.vx * t
        new_y = self.start_pos[1] + self.vy0 * t + 0.5 * GRAVITY * t**2
        
        self.pos = [new_x, new_y]
        self.rect.center = (int(new_x), int(new_y))
        
    def draw(self, surface):
        if not self.is_hit:
            p.draw.line(surface, BROWN, (self.pos[0] - 5, self.pos[1]), (self.pos[0] + 5, self.pos[1]), 2)


# ==============================================================================
# 3. GAME LOGIC CLASSES (Economy, Building, Spawner) (Building, Economy, Spawner UNCHANGED)
# ==============================================================================

class Economy:
    def __init__(self):
        self.money = 500.0
        self.base_money_rate = 10.0 
        
    def update(self, dt, buildings):
        money_rate = self.base_money_rate
        
        for building in buildings:
            if building.type == "market":
                money_rate += 3.0
        
        self.money += money_rate * dt
        
    def can_afford(self, cost, resource='money'):
        return self.money >= cost
    
    def spend(self, cost, resource='money'):
        if self.can_afford(cost, resource):
            self.money -= cost
            return True
        return False


class Building:
    def __init__(self, building_type, x, ground_y, all_units):
        self.type = building_type
        self.x = x
        self.ground_y = ground_y
        self.garrison_unit = None
        
        building_defs = {
            "wall": {"hp": 200, "sprite": "wall"},
            "tower": {"hp": 180, "sprite": "tall_tower"}, 
            "barracks": {"hp": 100, "sprite": "archer_barracks"}, 
            "market": {"hp": 70, "sprite": "market_stall"}, 
        }
        
        def_ = building_defs.get(building_type, building_defs["wall"])
              
        self.max_health = def_["hp"]
        self.sprite_name = def_["sprite"]
        self.health = self.max_health
        self.y = ground_y

        self.image = load_static_image_with_scale(self.sprite_name, scale=2)
        
        if self.image:
            self.width = self.image.get_width()
            self.height = self.image.get_height()
        else:
            self.width, self.height = 80, 160 

        if self.type == "tower" and self.garrison_unit is None:
            archer_dir_str = "left" if self.x > BASE_CENTER_X else "right"
            
            archer_x = self.x + (10 if archer_dir_str == "right" else -10)
            archer_y = self.ground_y - self.height + 25 
            
            self.garrison_unit = Unit(
                unit_type="archer", 
                x=archer_x, 
                ground_y=archer_y, 
                team="ally", 
                is_garrisoned=True,
                garrison_parent=self
            )
            all_units.append(self.garrison_unit)
    
    def take_damage(self, amount):
        self.health -= amount
        
        if self.health <= 0:
            if self.type == "tower" and self.garrison_unit:
                self.garrison_unit.take_damage(self.garrison_unit.health)
            return True
        return False
        
    def draw(self, surface):
        if self.image:
            rect = self.image.get_rect(midbottom=(int(self.x), int(self.ground_y)))
            surface.blit(self.image, rect)
        else:
            rect = p.Rect(int(self.x - self.width/2), int(self.y - self.height), self.width, self.height)
            p.draw.rect(surface, (150, 50, 50), rect)
            p.draw.rect(surface, (0, 0, 0), rect, 2)
        
        if self.health < self.max_health:
            hp_width = 40
            hp_rect = p.Rect(int(self.x - hp_width/2), int(self.y - self.height - 10), hp_width, 5) 
            p.draw.rect(surface, (200, 50, 50), hp_rect)
            hp_fill = p.Rect(hp_rect.x, hp_rect.y, int(hp_width * (self.health/self.max_health)), 5)
            p.draw.rect(surface, (50, 200, 50), hp_fill)

class Unit:
    def __init__(self, unit_type, x, ground_y, team, direction_str=None, is_garrisoned=False, garrison_parent=None):
        self.type = unit_type
        self.x = x
        self.ground_y = ground_y
        self.team = team
        self.is_garrisoned = is_garrisoned
        self.garrison_parent = garrison_parent
        
        unit_stats = {
            "knight": {"hp": 100, "dmg": 25, "speed": 100, "range": 60, "cooldown": 1.5},
            "archer": {"hp": 70, "dmg": 15, "speed": 80 if not is_garrisoned else 0, 
                        "range": 250 if not is_garrisoned else 400, "cooldown": 1.0},
            "lancer": {"hp": 120, "dmg": 30, "speed": 90, "range": 70, "cooldown": 1.7},
        }
        
        stats = unit_stats.get(unit_type, unit_stats["knight"])
        
        self.health = stats["hp"]
        self.max_health = stats["hp"]
        self.damage = stats["dmg"]
        self.speed = stats["speed"]
        self.attack_range = stats["range"]
        self.attack_cooldown = stats["cooldown"]
        
        if team == "enemy":
            self.damage *= 0.5
            self.health *= 0.8
            self.max_health = self.health

        self.attack_timer = 0
        self.target = None
        self.alive = True
        
        all_frames = load_animation_frames(unit_type)
        
        # Determine initial direction
        if direction_str:
            direction = direction_str
        elif self.is_garrisoned:
            direction = "left" if x > BASE_CENTER_X else "right" 
        else:
            direction = "right" if team == "ally" else "left"
        
        self.character = Character(
            health=self.health, damage=self.damage, speed=self.speed, direction=direction, atk_range=self.attack_range,
            state="idle", character_type=unit_type, all_frames=all_frames,
            position=(self.x, self.ground_y), team=team
        )
        if self.character.rect:
            self.x = self.character.rect.centerx
        
    def update(self, dt, opposite_units, buildings, base_center_x):
        
        if not self.alive:
            self.character.set_state("die")
            return
            
        if self.is_garrisoned and self.garrison_parent and self.garrison_parent.health <= 0:
            self.alive = False
            self.character.set_state("die")
            return
        
        self.attack_timer = max(0, self.attack_timer - dt)
        
        self.target = None
        min_dist = float('inf')
        
        for enemy in opposite_units:
            if enemy.alive:
                dist = abs(self.x - enemy.x)
                if dist < min_dist and dist < self.attack_range * 2:
                    min_dist = dist
                    self.target = enemy
        
        if self.team == "enemy" and not self.target:
            for building in buildings:
                dist = abs(self.x - building.x)
                if dist < min_dist and dist < self.attack_range * 2:
                    min_dist = dist
                    self.target = building
        
        if self.target and min_dist < self.attack_range:
            # Set the direction towards the target for attack animation
            self.character.dir = 1 if self.target.x > self.x else -1 
            self.character.set_state("attack") 

            if self.attack_timer == 0:
                projectile = self.attack() 
                self.attack_timer = self.attack_cooldown
                return projectile
            
            # The character is already in the "attack" state from the previous frame 
            # and is facing the target due to the fix above.
            
        elif not self.is_garrisoned and (self.target or (self.team == "enemy" and abs(self.x - base_center_x) > 50)):
            target_x = self.target.x if self.target else base_center_x
            direction = 1 if target_x > self.x else -1
            self.x += self.speed * direction * dt
            
            self.character.set_state("move") 
            self.character.dir = direction
        else:
            self.character.set_state("idle") 

        if not self.is_garrisoned:
            self.x = max(0, min(self.x, SCREEN_WIDTH))
            self.character.position[0] = self.x
        
        self.character.state_machine(dt)
        self.health = self.character.health
    
    def attack(self):
        if self.target is None:
            return None
            
        if self.type == "archer":
            start_y = self.ground_y - 10 if not self.is_garrisoned else self.ground_y 
            
            return ArrowProjectile(
                start_pos=(self.x, start_y), 
                target_unit=self.target, 
                damage=self.damage
            )
        else:
            if isinstance(self.target, Unit):
                self.target.take_damage(self.damage)
            elif isinstance(self.target, Building):
                self.target.take_damage(self.damage)
            return None
    
    def take_damage(self, amount):
        self.health -= amount
        self.character.health = self.health
        self.character.take_damage()
        if self.health <= 0:
            self.alive = False
    
    def draw(self, surface):
        self.character.draw(surface)
        
        if self.health < self.max_health and self.health > 0:
            hp_width = 40
            head_y = self.character.rect.top - 10
            
            hp_rect = p.Rect(int(self.x - hp_width/2), int(head_y), hp_width, 5)
            p.draw.rect(surface, (200, 50, 50), hp_rect)
            hp_fill = p.Rect(hp_rect.x, hp_rect.y, int(hp_width * (self.health/self.max_health)), 5)
            p.draw.rect(surface, (50, 200, 50), hp_fill)

class EnemySpawner:
    def __init__(self, screen_width):
        self.screen_width = screen_width
        self.spawn_timer = 0
        self.spawn_interval = 8.0
        self.wave_number = 0
        
    def update(self, dt):
        self.spawn_timer += dt
        
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            self.wave_number += 1
            self.spawn_interval = max(3.0, 8.0 - (self.wave_number * 0.5))
            return True
        return False
        
    def get_spawn_positions(self):
        enemy_count = 2 + (self.wave_number // 2)
        spawns = []
        unit_pool = ["knight", "archer", "lancer"] 
        if self.wave_number > 5:
            unit_pool.append("knight") 

        for _ in range(enemy_count):
            side = random.choice(["left", "right"])
            x = -50 if side == "left" else self.screen_width + 50
            unit_type = random.choice(unit_pool)
            spawns.append((x, unit_type))
            
        return spawns


# ==============================================================================
# 4. MAIN GAME CLASS (MODIFIED)
# ==============================================================================

class Game:
    def __init__(self):
        self.screen = p.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        p.display.set_caption("Kingdom Defense")
        
        self.font = p.font.Font(None, 32)
        self.small_font = p.font.Font(None, 24)
        
        self.game_start_time = 0
        self.current_game_time = 0.0
        self.player_name = ""
        self.leaderboard_scores = self.load_scores()
        
        # Game states: "name_input", "playing", "defeat", "leaderboard" (Added for flow)
        self.state = "name_input" 
        self.score_saved = False # Flag to prevent saving multiple times

        self.economy = Economy()
        self.spawner = EnemySpawner(SCREEN_WIDTH)
        self.bonfire = self._init_bonfire()
        self.base_health = 500
        self.max_base_health = 500
        
        self.buildings = []
        self.units = []
        self.projectiles = []
        
        self.costs = {
            "wall": 30, "tower": 150, "barracks": 100, "market": 50,
            "knight": 50, "archer": 40, "lancer": 60 
        }
        
        self.selected_item = None
        self.build_side = "right"
        self.create_buttons()
    
    # NEW METHOD for restarting the game
    def reset_game(self):
        self.economy = Economy()
        self.spawner = EnemySpawner(SCREEN_WIDTH)
        self.bonfire = self._init_bonfire()
        self.base_health = self.max_base_health
        self.buildings = []
        self.units = []
        self.projectiles = []
        self.selected_item = None
        self.build_side = "right"
        self.current_game_time = 0.0
        self.game_start_time = time.time()
        self.state = "playing"
        self.score_saved = False # Reset flag

    def _init_bonfire(self):
          bonfire_frames = load_animation_frames("bonfire_anim")
          return Character(
              health=500, damage=0, speed=0, direction="right", atk_range=0,
              state="idle", character_type="bonfire_anim", all_frames=bonfire_frames,
              position=(BASE_CENTER_X, GROUND_Y), team="ally"
          )

    def load_scores(self):
        scores = []
        try:
            with open(SCORE_FILE, 'r') as f:
                for line in f:
                    name, time_str = line.strip().split(',')
                    try:
                        # Scores are saved as seconds, convert to minutes:seconds for display
                        score_time = float(time_str)
                        scores.append((name, score_time))
                    except ValueError:
                        continue 
        except FileNotFoundError:
            pass
            
        # Sort by score_time (ascending, since it's time survived) and return top 10
        scores.sort(key=lambda x: x[1], reverse=True) 
        return scores[:10]

    def save_score(self, name, score_time):
        self.leaderboard_scores.append((name, score_time))
        self.leaderboard_scores.sort(key=lambda x: x[1], reverse=True)
        self.leaderboard_scores = self.leaderboard_scores[:10]
        
        try:
            with open(SCORE_FILE, 'w') as f:
                for n, s in self.leaderboard_scores:
                    f.write(f"{n},{s}\n")
        except Exception as e:
            print(f"Error saving scores: {e}")

    def create_buttons(self):
        self.buttons = []
        button_width, button_height, spacing = 80, 40, 10
        start_x, start_y = 20, 20
        
        buildings = ["wall", "tower", "barracks", "market"] 
        units = ["knight", "archer", "lancer"] 

        for i, b_type in enumerate(buildings):
            rect = p.Rect(start_x + i * (button_width + spacing), start_y, button_width, button_height)
            self.buttons.append({"type": b_type, "rect": rect, "cost": self.costs[b_type], "item_type": "building"})
            
        start_y += button_height + spacing
        for i, u_type in enumerate(units):
            rect = p.Rect(start_x + i * (button_width + spacing), start_y, button_width, button_height)
            self.buttons.append({"type": u_type, "rect": rect, "cost": self.costs[u_type], "item_type": "unit"})

    def handle_events(self):
        for event in p.event.get():
            if event.type == p.QUIT:
                return False
            
            if self.state == "name_input":
                if event.type == p.KEYDOWN:
                    if event.key == p.K_RETURN:
                        if len(self.player_name) == 0:
                            self.player_name = "Player" # Default name if empty
                        self.state = "playing"
                        self.game_start_time = time.time()
                    elif event.key == p.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                    else:
                        if event.unicode.isalnum() or event.unicode.isspace():
                            if len(self.player_name) < 10:
                                self.player_name += event.unicode
                continue
            
            # Restart on 'R' key press (regardless of defeat or playing state)
            if event.type == p.KEYDOWN:
                if event.key == p.K_r: # FIX for restarting
                    self.reset_game()
                    return True
                
                if self.state == "defeat" and event.key == p.K_ESCAPE:
                    self.state = "leaderboard"
                    return True
            
            if self.state != "playing":
                continue
            
            if event.type == p.MOUSEBUTTONDOWN:
                mouse_pos = event.pos
                
                for button in self.buttons:
                    if button["rect"].collidepoint(mouse_pos):
                        if self.economy.can_afford(button["cost"]):
                            self.selected_item = button["type"]
                            return True
                
                if self.selected_item:
                    self.place_item(mouse_pos)
            
            if event.type == p.KEYDOWN:
                if event.key == p.K_a: self.build_side = "left"
                elif event.key == p.K_d: self.build_side = "right"
                elif event.key == p.K_ESCAPE: self.selected_item = None
        
        return True
    
    def place_item(self, mouse_pos):
        x, y = mouse_pos
        
        is_unit = self.selected_item in ["knight", "archer", "lancer"]
        cost = self.costs[self.selected_item]

        if not self.economy.can_afford(cost): 
            return
        
        # Free Deployment Logic: Only restrict near base and on the ground line
        valid_y = (GROUND_Y - 50 < y < GROUND_Y + 50)
        valid_x = (abs(x - BASE_CENTER_X) >= 100)
        
        if not valid_y or not valid_x: 
            return

        if self.economy.spend(cost):
            direction_str = self.build_side
            
            if is_unit:
                unit = Unit(self.selected_item, x, GROUND_Y, "ally", direction_str=direction_str)
                self.units.append(unit)
            else:
                building = Building(self.selected_item, x, GROUND_Y, self.units)
                self.buildings.append(building)
        
        self.selected_item = None
    
    def update(self, dt):
        if self.state == "name_input" or self.state == "leaderboard" or self.state == "defeat":
            return
            
        if self.state == "playing":
            self.current_game_time = time.time() - self.game_start_time
        
            self.economy.update(dt, self.buildings)
            self.bonfire.state_machine(dt) 
            
            if self.spawner.update(dt):
                spawns = self.spawner.get_spawn_positions()
                for spawn_x, unit_type in spawns:
                    enemy = Unit(unit_type, spawn_x, GROUND_Y, "enemy")
                    self.units.append(enemy)
            
            ally_units = [u for u in self.units if u.team == "ally"]
            enemy_units = [u for u in self.units if u.team == "enemy"]
            
            for unit in self.units[:]:
                opposite_units = enemy_units if unit.team == "ally" else ally_units
                buildings_target = self.buildings if unit.team == "enemy" else []
                
                projectile = unit.update(dt, opposite_units, buildings_target, BASE_CENTER_X) 
                if projectile:
                    self.projectiles.append(projectile)
                
                if not unit.alive:
                    if unit.garrison_parent and unit.garrison_parent.garrison_unit == unit:
                         unit.garrison_parent.garrison_unit = None
                    self.units.remove(unit)
            
            for proj in self.projectiles[:]:
                proj.update(dt)
                if proj.is_hit:
                    self.projectiles.remove(proj)

            for building in self.buildings[:]:
                if building.health <= 0:
                    self.buildings.remove(building)

            for unit in enemy_units:
                if unit.alive and abs(unit.x - BASE_CENTER_X) < 50: 
                    self.base_health -= unit.damage * dt
                    if self.base_health <= 0:
                        self.state = "defeat"
                        # FIX for saving score multiple times: save only once
                        if not self.score_saved:
                            self.save_score(self.player_name, self.current_game_time)
                            self.score_saved = True
                    
            
    
    def draw(self):
        self.screen.fill((40, 60, 50))
        p.draw.line(self.screen, BROWN, (0, GROUND_Y), (SCREEN_WIDTH, GROUND_Y), 4)
        
        if self.state == "name_input":
             self.draw_name_input_screen()
        elif self.state == "defeat":
             self.draw_defeat_screen()
        elif self.state == "leaderboard":
             self.draw_leaderboard()
        elif self.state == "playing":
             self.draw_game_elements()
             self.draw_ui()

    def draw_game_elements(self):
        # Draw Base Bonfire
        self.bonfire.draw(self.screen)
        
        # Draw Buildings
        for building in self.buildings:
            building.draw(self.screen)
            
        # Draw Units
        # Sort units by y-coordinate (depth sorting) to ensure units in front draw over those behind.
        # Since all units are on the same ground_y, we can skip complex depth sorting for this basic game.
        for unit in self.units:
            unit.draw(self.screen)

        # Draw Projectiles
        for proj in self.projectiles:
            proj.draw(self.screen)
            
    def draw_ui(self):
        # Draw Buttons
        for button in self.buttons:
            # Draw Button Background
            color = BLUE if self.economy.can_afford(button["cost"]) else GRAY
            p.draw.rect(self.screen, color, button["rect"], border_radius=5)
            p.draw.rect(self.screen, WHITE, button["rect"], 2, border_radius=5)

            # Draw Item Type Text
            text_surf = self.small_font.render(button["type"].capitalize(), True, WHITE)
            text_rect = text_surf.get_rect(center=(button["rect"].centerx, button["rect"].centery - 10))
            self.screen.blit(text_surf, text_rect)
            
            # Draw Cost
            cost_surf = self.small_font.render(f"${button['cost']}", True, GOLD)
            cost_rect = cost_surf.get_rect(center=(button["rect"].centerx, button["rect"].centery + 10))
            self.screen.blit(cost_surf, cost_rect)

        # Money Display
        money_surf = self.font.render(f"Money: ${self.economy.money:.0f}", True, GOLD)
        self.screen.blit(money_surf, (SCREEN_WIDTH - 200, 20))
        
        # Base Health Bar
        p.draw.rect(self.screen, GRAY, (BASE_CENTER_X - 100, 10, 200, 20))
        health_fill_width = int(200 * (self.base_health / self.max_base_health))
        p.draw.rect(self.screen, GREEN, (BASE_CENTER_X - 100, 10, health_fill_width, 20))
        health_text = self.small_font.render(f"HP: {int(self.base_health)}", True, WHITE)
        self.screen.blit(health_text, health_text.get_rect(center=(BASE_CENTER_X, 20)))

        # Wave/Time Display
        time_text = time.strftime("Time: %M:%S", time.gmtime(self.current_game_time))
        time_surf = self.font.render(time_text, True, WHITE)
        self.screen.blit(time_surf, (20, 110))

        wave_surf = self.font.render(f"Wave: {self.spawner.wave_number}", True, WHITE)
        self.screen.blit(wave_surf, (20, 140))
        
        # Selected Item Hint
        if self.selected_item:
            hint_surf = self.font.render(f"Placing: {self.selected_item.capitalize()}. Side (A/D): {self.build_side.upper()}. ESC to Cancel.", True, WHITE)
            self.screen.blit(hint_surf, (SCREEN_WIDTH // 2 - hint_surf.get_width() // 2, 630))
            
            # Draw Ghost Image (building/unit preview)
            mouse_x, mouse_y = p.mouse.get_pos()
            preview_surf = None
            if self.selected_item in ["wall", "tower", "barracks", "market"]:
                 building_sprites = {
                    "wall": "wall", "tower": "tall_tower", "barracks": "archer_barracks", "market": "market_stall",
                 }
                 preview_surf = load_static_image_with_scale(building_sprites.get(self.selected_item, "wall"), scale=2)
            else: # Unit preview
                 unit_frames = load_animation_frames(self.selected_item)
                 if unit_frames:
                      preview_surf = unit_frames[0].copy()
                      # FIX: Source asset faces LEFT. Flip preview if deploying to RIGHT side.
                      if self.build_side == "right": 
                           preview_surf = p.transform.flip(preview_surf, True, False)

            if preview_surf:
                 preview_surf.set_alpha(150)
                 rect = preview_surf.get_rect(midbottom=(mouse_x, GROUND_Y))
                 self.screen.blit(preview_surf, rect)

    def draw_name_input_screen(self):
        title = self.font.render("Enter Your Name:", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)))
        
        input_box_rect = p.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2, 200, 40)
        p.draw.rect(self.screen, WHITE, input_box_rect, 2)
        
        name_surf = self.font.render(self.player_name + ("|" if int(time.time() * 2) % 2 == 0 else ""), True, WHITE)
        self.screen.blit(name_surf, (input_box_rect.x + 5, input_box_rect.y + 5))
        
        hint = self.small_font.render("Press ENTER to start", True, GRAY)
        self.screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60)))

    def draw_defeat_screen(self):
        defeat_surf = self.font.render("DEFEAT", True, RED)
        self.screen.blit(defeat_surf, defeat_surf.get_rect(center=(BASE_CENTER_X, SCREEN_HEIGHT // 2 - 50)))
        
        time_survived_text = time.strftime("Time Survived: %M:%S", time.gmtime(self.current_game_time))
        time_surf = self.font.render(time_survived_text, True, WHITE)
        self.screen.blit(time_surf, time_surf.get_rect(center=(BASE_CENTER_X, SCREEN_HEIGHT // 2 + 10)))
        
        restart_hint = self.small_font.render("Press 'R' to Play Again or 'ESC' for Leaderboard", True, GOLD)
        self.screen.blit(restart_hint, restart_hint.get_rect(center=(BASE_CENTER_X, SCREEN_HEIGHT // 2 + 80)))

    def draw_leaderboard(self):
        title = self.font.render("Leaderboard", True, GOLD)
        self.screen.blit(title, title.get_rect(center=(BASE_CENTER_X, 50)))
        
        y_offset = 100
        rank_font = p.font.Font(None, 28)
        
        for i, (name, score_time) in enumerate(self.leaderboard_scores):
            time_str = time.strftime("%M:%S", time.gmtime(score_time))
            text = f"#{i+1}. {name}: {time_str}"
            
            score_surf = rank_font.render(text, True, WHITE)
            self.screen.blit(score_surf, score_surf.get_rect(center=(BASE_CENTER_X, y_offset + i * 40)))
            
        restart_hint = self.small_font.render("Press 'R' to Play Again", True, GOLD)
        self.screen.blit(restart_hint, restart_hint.get_rect(center=(BASE_CENTER_X, SCREEN_HEIGHT - 50)))


def run_game():
    game = Game()
    clock = p.time.Clock()
    running = True
    
    while running:
        dt = clock.tick(FPS) / 1000.0
        
        running = game.handle_events()
        if not running: break
        
        game.update(dt)
        game.draw()
        
        p.display.flip()

    p.quit()

if __name__ == '__main__':
    run_game()