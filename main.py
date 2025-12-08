import pygame as p
from template import Character, load_animation_frames

p.init()
SCREEN_WIDTH = 1152
SCREEN_HEIGHT = 672
screen = p.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
p.display.set_caption("Blue Allies vs Red Enemies")
clock = p.time.Clock()
FPS = 60

# Load frames
knight_frames   = load_animation_frames("knight")
archer_frames   = load_animation_frames("archer")
bonfire_frames  = load_animation_frames("fire")   # ← must be "bonfire", not "fire"!

print("Knight :", len(knight_frames))
print("Archer :", len(archer_frames))
print("Bonfire:", len(bonfire_frames))

# ==============================
# CREATE UNITS (only once, outside the loop!)
# ==============================

# ALLIES → blue tint
knight_char = Character(
    health=100, damage=20, speed=0, direction="right", atk_range=80,
    state="idle", animation_frames=knight_frames,
    position=(200, 300), team="ally"
)

archer_char = Character(
    health=80, damage=15, speed=0, direction="right", atk_range=150,
    state="idle", animation_frames=archer_frames,
    position=(400, 300), team="ally"
)

bonfire = Character(
    health=999, damage=0, speed=0, direction="right", atk_range=0,
    state="idle", animation_frames=bonfire_frames,
    position=(600, 300), team="ally"   # or "neutral" if you prefer no tint
)

# ENEMIES → red tint
enemy_knight = Character(
    health=100, damage=25, speed=40, direction="left", atk_range=80,
    state="move", animation_frames=knight_frames,
    position=(900, 300), team="enemy"
)

enemy_archer = Character(
    health=80, damage=18, speed=35, direction="left", atk_range=150,
    state="move", animation_frames=archer_frames,
    position=(1000, 300), team="enemy"
)

# ==============================
# MAIN GAME LOOP
# ==============================
running = True
while running:
    dt = clock.tick(FPS) / 1000.0

    for event in p.event.get():
        if event.type == p.QUIT:
            running = False

    # Update all units
    knight_char.state_machine(dt)
    archer_char.state_machine(dt)
    bonfire.state_machine(dt)
    enemy_knight.state_machine(dt)
    enemy_archer.state_machine(dt)

    # Draw everything
    screen.fill((30, 30, 50))          # dark background

    knight_char.draw(screen)
    archer_char.draw(screen)
    bonfire.draw(screen)
    enemy_knight.draw(screen)
    enemy_archer.draw(screen)

    p.display.flip()

p.quit()