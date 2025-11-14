import pygame as p
import sys

def main():
    p.init()

    # Window settings
    WIDTH, HEIGHT = 800, 600
    screen = p.display.set_mode((WIDTH, HEIGHT))
    p.display.set_caption("My Totally Not Empty Game")

    clock = p.time.Clock()

    # Game loop
    running = True
    while running:
        # Handle events
        for event in p.event.get():
            if event.type == p.QUIT:
                running = False

        # Logic (add your genius here)

        # Draw
        screen.fill((30, 30, 30))  # background color
        p.display.flip()

        clock.tick(60)  # limit to 60 FPS

    p.quit()
    sys.exit()

if __name__ == "__main__":
    main()
