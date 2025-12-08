# template.py  ←  FINAL CLEAN WORKING VERSION
import os
from PIL import Image
import pygame as p


class SpriteSheetHandler:

    def image_picker(self, image_name, path="assets/"):
        filepath = os.path.join(path, image_name + ".png")
        try:
            img = Image.open(filepath)
            print(f"Loaded: {filepath} → {img.size}")
            return img
        except FileNotFoundError:
            print(f"Missing: {filepath}")
            return None

    def extract_animation(self, sprite_name, sprite_path, frame_width, frame_height, scale=3, dir="col"):
        sprite = self.image_picker(sprite_name, sprite_path)
        if not sprite:
            return []

        frames = []
        w, h = sprite.size

        if dir == "col":
            count = h // frame_height
            for i in range(count):
                box = (0, i * frame_height, frame_width,
                       (i + 1) * frame_height)
                frame = sprite.crop(box)
                if scale != 1:
                    frame = frame.resize(
                        (frame_width * scale, frame_height * scale), Image.NEAREST)
                frames.append(frame)
        else:  # row
            count = w // frame_width
            for i in range(count):
                box = (i * frame_width, 0, (i + 1) * frame_width, frame_height)
                frame = sprite.crop(box)
                if scale != 1:
                    frame = frame.resize(
                        (frame_width * scale, frame_height * scale), Image.NEAREST)
                frames.append(frame)
        return frames


animation_ext_data = {
    "knight": {"sprite_name": "knight-sprite", "sprite_path": "assets/characters/", "frame_width": 16, "frame_height": 16, "scale": 3, "dir": "col"},
    "archer": {"sprite_name": "archer-sprite", "sprite_path": "assets/characters/", "frame_width": 16, "frame_height": 16, "scale": 3, "dir": "col"},
    "lancer": {"sprite_name": "lancer-sprite", "sprite_path": "assets/characters/", "frame_width": 16, "frame_height": 16, "scale": 3, "dir": "col"},
    "fire": {"sprite_name": "fire-sprite", "sprite_path": "assets/tileset/", "frame_width": 28, "frame_height": 53, "scale": 2, "dir": "row"},
    "flag": {"sprite_name": "flag-sprite", "sprite_path": "assets/tileset/", "frame_width": 18, "frame_height": 16, "scale": 2, "dir": "row"},
}

frame_data = {
    "archer": {"move": [0, 1], "attack": [2, 3, 4, 5, 6], "die": [7, 8, 9, 10, 11, 12],},
    "knight": {"move": [0, 1], "attack": [2, 3, 4, 5], "die": [6, 7, 8, 9, 10]},
    "lancer": {"move": [0, 1], "attack": [2, 3, 4], "die": [5, 6, 7, 8],}
    
}

def load_animation_frames(character_type):
    if character_type not in animation_ext_data:
        print(f"No data not found for {character_type}")
        return []
    data = animation_ext_data[character_type]
    handler = SpriteSheetHandler()
    return handler.extract_animation(**data)


class Character:
    def __init__(self, health, damage, speed, direction, atk_range, state, animation_frames, position=(100, 300), team="ally"):
        self.health = health
        self.dmg = damage
        self.speed = speed
        self.dir = 1 if direction in ("right", 1) else -1
        self.atk_range = atk_range
        self.state = state
        self.position = list(position)
        self.team = team                               # ← NEW: "ally" or "enemy"

        self.frame_index = 0
        self.animation_speed = 0.10
        self.accumulator = 0.0

        # Convert frames once
        self.pygame_frames = []
        for pil_img in animation_frames:
            surf = p.image.fromstring(pil_img.tobytes(), pil_img.size, pil_img.mode).convert_alpha()
            self.pygame_frames.append(surf)

        # ←←← CREATE TINTED VERSIONS (blue for ally, red for enemy)
        self.tinted_frames = []
        color = (80, 120, 255, 180) if team == "ally" else (255, 80, 80, 180)   # blue / red tint
        for surf in self.pygame_frames:
            tinted = surf.copy()
            tinted.fill(color, special_flags=p.BLEND_RGBA_MULT)   # beautiful soft tint
            self.tinted_frames.append(tinted)

    def state_machine(self, dt):
        if not self.pygame_frames:
            return

        # THIS LINE FIXES FREEZING FOREVER
        dt = min(dt, 0.25)                                 # ←←← THE MAGIC LINE

        self.accumulator += dt
        while self.accumulator >= self.animation_speed:
            self.accumulator -= self.animation_speed
            self.frame_index = (self.frame_index + 1) % len(self.pygame_frames)

        if self.state == "move":
            self.position[0] += self.speed * self.dir * dt

    def draw(self, surface):
        if self.pygame_frames:
            surface.blit(self.pygame_frames[self.frame_index], self.position)