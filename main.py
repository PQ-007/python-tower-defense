import pygame as p
import sys


def main():
    p.init()

    # Window settings
    WIDTH, HEIGHT = 1000, 700
    screen = p.display.set_mode((WIDTH, HEIGHT))
    p.display.set_caption("Ultimate TD")

    clock = p.time.Clock()

    # Game loop
    running = True
    while running:
        # Handle events
        for event in p.event.get():
            if event.type == p.QUIT:
                running = False

        # Draw
        rectangle = p.Rect(width=1000, height=350)
        screen.blit(rectangle, 0, 0)
        screen.fill((30, 30, 30))  # background color
        p.display.flip()

        clock.tick(60)  # limit to 60 FPS

    p.quit()
    sys.exit()


if __name__ == "__main__":
    main()
