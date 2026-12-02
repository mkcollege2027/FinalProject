from settings import *
from pytmx.util_pygame import load_pygame
from os.path import join

class Game: 
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Woodland Forager')

        self.tmx_maps = {0: load_pygame(join('..', 'data', 'tmx', 'basic.tmx'))}

        self.level = Level(self.tmx_maps[0])

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.level.run()

            pygame.display.update()

class Level:
    def __init__(self, tmx_map):
        self.display_surface = pygame.display.get_surface()

        self.setup(tmx_map)

    def setup(self, tmx_map):
        for x, y, surf in tmx_map.get_layer_by_name('Terrain').tiles():
            print(x)
            print(y)
            print(surf)

    def run(self):
        self.display_surface.fill('pink')

if __name__ == '__main__':
    game = Game()
    game.run()


