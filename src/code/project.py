from settings import *
from pytmx.util_pygame import load_pygame
from os.path import join

class Game: 
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Woodland Forager')

        self.tmx_maps = {0: load_pygame(join('..', 'data', 'tmx', 'basic.tmx'), invert_y=False)}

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

         # Scaling
        self.scale_factor = TILE_SIZE / tmx_map.tilewidth

        # groups
        self.all_sprites = pygame.sprite.Group()

        self.setup(tmx_map)

    def setup(self, tmx_map):
        for x, y, surf in tmx_map.get_layer_by_name('Terrain').tiles():
            Sprite((x * TILE_SIZE,y * TILE_SIZE), surf, self.all_sprites)

        for obj in tmx_map.get_layer_by_name('Objects'):
            if obj.name == 'player':
                pos = (obj.x * self.scale_factor, obj.y * self.scale_factor -60)

                Player(pos, self.all_sprites)

    def run(self):
        self.all_sprites.update()
        self.display_surface.fill('pink')
        self.all_sprites.draw(self.display_surface)

        

class Sprite(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = pygame.Surface((TILE_SIZE,TILE_SIZE))
        self.image.fill('maroon')
        self.rect = self.image.get_frect(topleft = pos)

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.Surface((140,192))
        self.image.fill('navy')
        self.rect = self.image.get_frect(topleft = pos)

    # movement
        self.direction = vector()
        self.speed = 0.1

    def input(self):
        keys = pygame.key.get_pressed()
        input_vector = vector(0, 0)

        if keys[pygame.K_RIGHT]:
            input_vector.x += 1
        if keys[pygame.K_LEFT]:
            input_vector.x -= 1

        self.direction = input_vector

    def move(self):
        self.rect.topleft += self.direction * self.speed

    def update(self):
        self.input()
        self.move()


if __name__ == '__main__':
    game = Game()
    game.run()


