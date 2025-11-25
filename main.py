import pygame as p
import sys
from game import TDGame

def main():
    p.init()
      
    # Window settings
    WIDTH, HEIGHT = 1024, 768
    screen = p.display.set_mode((WIDTH, HEIGHT))
    p.display.set_caption("Ultimate TD")
    td_game = TDGame(screen)  
    clock = p.time.Clock()

    # Game loop
    running = True
    while running:
        # Handle events
        for event in p.event.get():
            if event.type == p.QUIT:
                running = False

        # Draw
        screen.fill((200, 195, 190))  # background color
        p.display.flip()

        clock.tick(60)  # limit to 60 FPS

    p.quit()
    sys.exit()


if __name__ == "__main__":
    main()
