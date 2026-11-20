from settings import *

class Level:
    def __init__(self):
        self.display_surface = pygame.display.get_surface()

    def run(self):
        self.display_surface.fill('pink')

class Game: 
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Woodland Forager')

        self.level = Level()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.level.run()

            pygame.display.update()

if __name__ == '__main__':
    game = Game()
    game.run()


