# building.py
import pygame as p

class Building:
    def __init__(self, building_type, x, ground_y):
        self.type = building_type
        self.x = x
        self.ground_y = ground_y
        self.health = 100
        self.max_health = 100
        
        # Define base properties for new and old building types
        if building_type == "wall":
            self.width, self.height, self.color = 40, 80, (100, 100, 100)
            self.max_health = 200 # Walls are stronger
        elif building_type == "tower":
            self.width, self.height, self.color = 50, 100, (80, 80, 120)
        elif building_type == "barracks":
            self.width, self.height, self.color = 60, 70, (120, 80, 60)
        elif building_type == "market": # Money generation
            self.width, self.height, self.color = 50, 60, (255, 200, 0)
        elif building_type == "lumberjack": # Wood generation
            self.width, self.height, self.color = 60, 50, (100, 70, 0)
        elif building_type == "farm": # Wheat generation
            self.width, self.height, self.color = 70, 40, (200, 200, 100)
        elif building_type == "mine": # Gold generation
            self.width, self.height, self.color = 40, 60, (150, 150, 150)
        elif building_type == "boat": # Objective
            self.width, self.height, self.color = 120, 100, (150, 100, 50)
            
        self.health = self.max_health
        self.y = ground_y  # Bottom of building is ON the ground
    
    def take_damage(self, amount):
        self.health -= amount
        return self.health <= 0
        
    def draw(self, surface):
        # Draw building standing ON ground line (existing logic preserved)
        rect = p.Rect(int(self.x - self.width/2), 
                      int(self.y - self.height), 
                      self.width, self.height)
        p.draw.rect(surface, self.color, rect)
        p.draw.rect(surface, (0, 0, 0), rect, 2)
        
        # Health bar (existing logic preserved)
        if self.health < self.max_health:
            hp_width = 40
            hp_rect = p.Rect(int(self.x - hp_width/2), int(self.y - self.height - 10), 
                             hp_width, 5)
            p.draw.rect(surface, (200, 50, 50), hp_rect)
            hp_fill = p.Rect(hp_rect.x, hp_rect.y, 
                             int(hp_width * (self.health/self.max_health)), 5)
            p.draw.rect(surface, (50, 200, 50), hp_fill)