from settings import *
from pytmx.util_pygame import load_pygame
from os.path import join
from random import choice


# notes to self :
# make player able to jump over boar
# make boar range less sensitive
# make boar not detect player when behind

class Game: 
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Kings Coin')
        self.clock = pygame.time.Clock()
        self.start_screen = True
        self.start_font = pygame.font.Font(join('..', 'graphics', 'UI', 'ScrollPixel.ttf'), 60)
        self.death_fade = 0
        self.death_fade_speed = 150
        self.death_font = pygame.font.Font(
            join('..', 'graphics', 'UI', 'ScrollPixel.ttf'), 100)

        self.tmx_maps = {0: load_pygame(join('..', 'data', 'tmx', 'basic.tmx'), invert_y=False)}
        self.import_assets()
        self.data = Data()
        self.ui = UI(self.font, self.ui_frames, self.data, self.level_frames['items'])
        self.level = Level(self.tmx_maps[0], self.level_frames, self.helicopter_image, self.data)

    def import_assets(self):
        self.level_frames = {
            'player' : import_sub_folders('..', 'graphics', 'Warrior'),
            'boar' : import_sub_folders('..', 'graphics', 'Enemies', 'Boar'),
            'bee' : import_sub_folders('..', 'graphics', 'Enemies', 'Bee'),
            'items' : import_sub_folders('..', 'graphics', 'Items'),
            'particles' : import_sub_folders('..', 'graphics', 'Particles')
        }

        self.font = pygame.font.Font(join('..', 'graphics', 'UI', 'ScrollPixel.ttf'), 40)

        self.ui_frames = {
            'heart' : import_folder('..', 'graphics', 'UI', 'heart'),
            'coin': import_folder('..', 'graphics', 'UI', 'coin')

        }
        
        self.helicopter_image = pygame.image.load(
        join('..', 'graphics', 'Assets', 'Helicopter.png')).convert_alpha()

        self.helicopter_image = pygame.transform.scale(
        self.helicopter_image, (200, 50))

    def restart_game(self):
        self.data = Data()
        self.level = Level(
            self.tmx_maps[0],
            self.level_frames,
            self.helicopter_image,
            self.data
        )
        self.ui = UI(self.font, self.ui_frames, self.data, self.level_frames['items'])

        self.death_fade = 0

    def run(self):
        while True:
            dt = self.clock.tick() / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    if self.start_screen:
                        self.start_screen = False

                    elif self.level.player.dying and self.level.player.death_animation_finished:
                        self.restart_game()

            if self.start_screen:
                self.display_surface.fill('black')

                 # Title
                title = self.start_font.render(
                    'Collect the Kings stolen treasure', True, 'white'
                )
                title_rect = title.get_rect(
                    center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 100)
                )

                # Attack instructions
                attack_text = self.font.render('X TO ATTACK', True, 'white')
                attack_rect = attack_text.get_rect(
                    center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
                )

                # Start instructions
                start_text = self.font.render('PRESS ENTER TO START', True, 'white')
                start_rect = start_text.get_rect(
                    center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 + 80)
                )

                self.display_surface.blit(title, title_rect)
                self.display_surface.blit(attack_text, attack_rect)
                self.display_surface.blit(start_text, start_rect)

            else:
                self.level.run(dt)
                self.ui.update(dt)

                # Death screen
                if self.level.player.dying and self.level.player.death_animation_finished:
                    self.death_fade = min(
                        255, self.death_fade + self.death_fade_speed * dt
                    )

                    fade_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
                    fade_surface.fill('black')
                    fade_surface.set_alpha(int(self.death_fade))

                    self.display_surface.blit(fade_surface, (0, 0))

                    if self.death_fade >= 255:
                        death_text = self.death_font.render(
                            'You Died', True, 'white'
                        )
                        death_rect = death_text.get_rect(
                            center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 60)
                        )

                        restart_text = self.font.render(
                            'PRESS ENTER TO RESTART', True, 'white'
                        )
                        restart_rect = restart_text.get_rect(
                            center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 + 60)
                        )

                        self.display_surface.blit(death_text, death_rect)
                        self.display_surface.blit(restart_text, restart_rect)

            pygame.display.update()

class UI:
    def __init__(self, font, frames, data, item_frames):
        self.display_surface = pygame.display.get_surface()
        self.sprites = pygame.sprite.Group()
        self.font = font
        self.data = data

        # health
        self.heart_frames = frames['heart']
        self.heart_surf_width = self.heart_frames[0].get_width()
        self.heart_padding = 20
        self.hearts = []

        self.update_hearts()

        # coins
        self.coin_image = pygame.transform.scale(frames['coin'][0], (40, 40))
        self.coin_rect = self.coin_image.get_rect(topleft=(10, 65))

    def update_hearts(self):
        health = max(0, self.data.health)

        while len(self.hearts) > health:
            heart = self.hearts.pop()
            heart.kill()

        while len(self.hearts) < health:
            heart_number = len(self.hearts)
            x = 10 + heart_number * (self.heart_surf_width + self.heart_padding)
            y = 10

            heart = Heart((x, y), self.heart_frames, self.sprites)
            self.hearts.append(heart)

    def update(self, dt):
        self.update_hearts()

        # draw hearts
        self.sprites.update(dt)
        self.sprites.draw(self.display_surface)

        # draw coin
        self.display_surface.blit(self.coin_image, self.coin_rect)

        # draw coin count
        coin_text = self.font.render(str(self.data.coins), True, 'white')
        coin_x = self.coin_rect[0] + self.coin_image.get_width() + 10
        coin_y = self.coin_rect[1]

        self.display_surface.blit(coin_text, (coin_x, coin_y))

class Data:
    def __init__(self):
        self.coins = 0
        self._health = 5
        self.has_key = False

    @property
    def health(self):
        return self._health

    @health.setter
    def health(self, value):
        self._health = value


class Level:
    def __init__(self, tmx_map, level_frames, helicopter_image, data):
        self.display_surface = pygame.display.get_surface()
        self.helicopter_image = helicopter_image
        self.data = data
        self.map_bottom = tmx_map.height * TILE_SIZE

         # Scaling
        self.scale_factor = TILE_SIZE / tmx_map.tilewidth

        # groups
        self.all_sprites = AllSprites()
        # Camera boundaries (based on map size)
        self.all_sprites.camera_min_x = 0
        self.all_sprites.camera_min_y = 0

        self.all_sprites.camera_max_x = max(0, tmx_map.width * TILE_SIZE - WINDOW_WIDTH)
        self.all_sprites.camera_max_y = max(0, tmx_map.height * TILE_SIZE - WINDOW_HEIGHT)
        self.collision_sprites = pygame.sprite.Group()
        self.damage_sprites = pygame.sprite.Group()
        self.boar_sprites = pygame.sprite.Group()
        self.bee_sprites = pygame.sprite.Group()
        self.item_sprites = pygame.sprite.Group()

        self.setup(tmx_map, level_frames)

        self.particle_frames = level_frames['particles']

    def setup(self, tmx_map, level_frames):
        # tiles

        tile_colliders = {
            gid: colliders
            for gid, colliders in tmx_map.get_tile_colliders()
            }
        layers = ['Distance', 'FarBack', 'Background', 'Midground', 'Opacity1', 'Terrain', 'Foreground', 'Opacity2', 'Opacity3']
        for layer_name in layers:
            layer = tmx_map.get_layer_by_name(layer_name)

            for x, y, surf in layer.tiles():
                # Draw tile normally
                pos = (x * TILE_SIZE, y * TILE_SIZE)
                if layer.opacity < 1:
                    surf = surf.copy()
                    surf.set_alpha(int(layer.opacity * 255))
                
                # Get custom collision objects
                match layer_name:
                    case 'Background' | 'Distance' | 'FarBack' | 'Opacity2': z = Z_LAYERS['Background']
                    case 'Foreground' | 'Opacity3' : z = Z_LAYERS['Foreground']
                    case __: z = Z_LAYERS['Main']

                sprite = Sprite(pos, surf, (self.all_sprites,), z)
                if layer.name == 'Opacity1':
                    sprite.blend_mode = True

                match layer_name:
                    case 'Terrain':
                        gid = layer.data[y][x]
                        colliders = tile_colliders.get(gid, [])
                        

                        if colliders:
                            for collider in colliders:
                                collision_rect = pygame.FRect(
                                    pos[0] + collider.x * self.scale_factor,
                                    pos[1] + collider.y * self.scale_factor,
                                    collider.width * self.scale_factor,
                                    collider.height * self.scale_factor
                                )

                                CollisionSprite(
                                    collision_rect,
                                    (self.collision_sprites,)
                                )
                        else:
                            CollisionSprite(
                                (*pos, TILE_SIZE, TILE_SIZE),
                                (self.collision_sprites,)
                            )

        # objects
        for obj in tmx_map.get_layer_by_name('Objects'):
            if obj.name == 'player':
                self.player = Player(
                    pos = (obj.x * self.scale_factor, obj.y * self.scale_factor - 300),
                    groups = self.all_sprites,
                    collision_sprites = self.collision_sprites,
                    frames = level_frames['player'], data = self.data)
                self.player.map_bottom = self.map_bottom
            else:
                pass

        # moving objects
        for obj in tmx_map.get_layer_by_name('Moving Objects'):
            if obj.name == 'helicopter':
                if obj.width > obj.height: # horizontal
                    move_dir = 'x'
                    start_pos = (obj.x * self.scale_factor, (obj.y + obj.height / 2) * self.scale_factor)
                    end_pos = ((obj.x + obj.width) * self.scale_factor, (obj.y + obj.height / 2) * self.scale_factor)
                else: # vertical
                    move_dir = 'y'
                    start_pos = ((obj.x + obj.width / 2) * self.scale_factor, obj.y * self.scale_factor)
                    end_pos = ((obj.x + obj.width / 2) * self.scale_factor, (obj.y + obj.height) * self.scale_factor)

                speed = obj.properties['speed']
                MovingSprite((self.all_sprites, self.collision_sprites), start_pos, end_pos, move_dir, speed, self.helicopter_image)

        # enemies
        for obj in tmx_map.get_layer_by_name('Enemies'):
            if obj.name == 'Boar':
                Boar((obj.x * self.scale_factor, obj.y * self.scale_factor), level_frames['boar'], (self.all_sprites, self.damage_sprites,self.boar_sprites), self.collision_sprites, self.player)
            if obj.name == 'Bee':
                Bee((obj.x * self.scale_factor, obj.y * self.scale_factor), level_frames['bee'], (self.all_sprites, self.damage_sprites,self.bee_sprites), obj.properties['Reversed'], self.player)


        # items
        for obj in tmx_map.get_layer_by_name('Items'):
            Item(obj.name, (obj.x * self.scale_factor, obj.y * self.scale_factor), level_frames['items'], (self.all_sprites, self.item_sprites), self.data)

    def hit_collision(self):
        for sprite in self.damage_sprites:
            if sprite.rect.colliderect(self.player.hitbox_rect):

                # Bee only damages player during Attack
                if isinstance(sprite, Bee) and sprite.state == 'Attack':
                    self.player.get_damage()

                # Boar only damages player while charging
                elif isinstance(sprite, Boar) and sprite.attacking:
                    self.player.get_damage()

    def item_collision(self):
        for item in self.item_sprites:
            if item.hitbox.colliderect(self.player.hitbox_rect):

                # Chest requires key
                if item.item_type == 'Chest' and not self.data.has_key:
                    continue

                item.activate()
                ParticleEffectSprite(item.rect.center, self.particle_frames['Collect'], self.all_sprites)
                item.kill()

    def attack_collision(self):
        for target in self.boar_sprites.sprites() + self.bee_sprites.sprites():

            facing_target = (
                self.player.rect.centerx < target.rect.centerx and self.player.facing_right
            ) or (
                self.player.rect.centerx > target.rect.centerx and not self.player.facing_right
            )

            if target.rect.colliderect(self.player.rect) and self.player.attacking and facing_target:

                if not target.dying:
                    target.dying = True
                    target.frame_index = 0



    def run(self, dt):
        self.all_sprites.update(dt)
        self.display_surface.fill('sky blue')
        self.item_collision()
        self.attack_collision()
        self.hit_collision()
        self.all_sprites.draw(self.player.hitbox_rect.center)

        # hitbox visuals
        for sprite in self.collision_sprites:
            rect = sprite.rect.copy()
            rect.topleft += self.all_sprites.offset

            pygame.draw.rect(self.display_surface, 'green', rect, 3)

        player_rect = self.player.hitbox_rect.copy()
        player_rect.topleft += self.all_sprites.offset

        pygame.draw.rect(self.display_surface, 'red', player_rect, 3)

class AllSprites(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = vector()

    def draw(self, target_pos):
        # Calculate camera position
        camera_x = target_pos[0] - WINDOW_WIDTH / 2
        camera_y = target_pos[1] - WINDOW_HEIGHT / 2

        # Keep camera within boundaries
        camera_x = max(self.camera_min_x, min(camera_x, self.camera_max_x))
        camera_y = max(self.camera_min_y, min(camera_y, self.camera_max_y))

        # Set camera offset
        self.offset.x = -camera_x
        self.offset.y = -camera_y

        for sprite in sorted(self, key=lambda sprite: sprite.z):
            offset_pos = sprite.rect.topleft + self.offset

            if hasattr(sprite, 'blend_mode'):
                self.display_surface.blit(
                    sprite.image, offset_pos,
                    special_flags=pygame.BLEND_RGB_MULT
                )
            else:
                self.display_surface.blit(sprite.image, offset_pos)

            if isinstance(sprite, Boar):
                pygame.draw.rect(
                    self.display_surface, 'red',
                    (*offset_pos, sprite.rect.width, sprite.rect.height), 3
                )

class Sprite(pygame.sprite.Sprite):
    scale_image = True
    def __init__(self, pos, surf = pygame.Surface((TILE_SIZE,TILE_SIZE)), groups = None, z = Z_LAYERS['Main']):
        super().__init__(groups)
        self.image = surf
        if self.scale_image:
            self.image = pygame.transform.scale(surf, (TILE_SIZE, TILE_SIZE))
        else:
            self.image = surf

        self.image = self.image.convert_alpha()
        #self.image.fill('maroon')
        
        self.rect = self.image.get_frect(topleft = pos)
        self.old_rect = self.rect.copy()
        self.z = z

class AnimatedSprite(Sprite):
    def __init__(self, pos, frames, groups, z = Z_LAYERS['Main'], animation_speed = ANIMATION_SPEED):
        self.frames, self.frame_index = frames, 0
        super().__init__(pos, self.frames[self.frame_index], groups, z)
        self.animation_speed = animation_speed

    def animate(self, dt):
        self.frame_index += self.animation_speed * dt
        self.image = self.frames[int(self.frame_index % len(self.frames))]

    def update(self, dt):
        self.animate(dt)

class Heart(AnimatedSprite):
    def __init__(self, pos, frames, groups):
        scaled_frames = [
            pygame.transform.scale(frame, (35, 35))
            for frame in frames
        ]
        super().__init__(pos, scaled_frames, groups)

class Item(AnimatedSprite):
    def __init__(self, item_type, pos, frames, groups, data):

        scaled_frames = []

        for frame in frames[item_type]:
            width, height = frame.get_size()
            scale = 0.3  # Adjust this value to change item size
            new_size = (int(width * scale), int(height * scale))
            scaled_frames.append(pygame.transform.scale(frame, new_size))

        super().__init__(pos, scaled_frames, groups)
        self.item_type = item_type
        self.data = data
        self.hitbox = self.rect.inflate(-30, -30)

    def activate(self):
        if self.item_type == 'coin':
            self.data.coins += 1
        if self.item_type == 'Health':
            self.data.health += 1
        if self.item_type == 'key':
            self.data.has_key = True

        if self.item_type == 'Chest':
            if self.data.has_key:
                self.data.has_key = False
                self.data.coins += 1,000,000

class ParticleEffectSprite(AnimatedSprite):
    def __init__(self, pos, frames, groups):
        super().__init__(pos, frames, groups, animation_speed = ANIMATION_SPEED * 2)
        self.rect.center = pos
        self.z = Z_LAYERS['Foreground']

    def animate(self, dt):
        self.frame_index += self.animation_speed * dt
        if self.frame_index < len(self.frames):
            self.image = self.frames[int(self.frame_index)]
        else:
            self.kill()

class CollisionSprite(pygame.sprite.Sprite):
    def __init__(self, rect, groups):
        super().__init__(groups)
        self.rect = pygame.FRect(rect)
        self.old_rect = self.rect.copy()

class MovingSprite(Sprite):
    scale_image = False
    def __init__(self, groups, start_pos, end_pos, move_dir, speed, image):
        surf = pygame.Surface((200, 50))
        super().__init__(start_pos, image, groups)
        if move_dir == 'x':
            self.rect.midleft = start_pos
        else:
            self.rect.midtop = start_pos

        self.old_rect = self.rect.copy()
        self.start_pos = start_pos
        self.end_pos = end_pos

        

        # movement
        self.moving = True
        self.speed = speed * 1.5
        self.direction = vector(1, 0) if move_dir == 'x' else vector(0, 1)
        self.move_dir = move_dir

    def check_border(self):
        if self.move_dir == 'x':
            if self.rect.right >= self.end_pos[0] and self.direction.x == 1:
                self.direction.x = -1
                self.rect.right = self.end_pos[0]
            if self.rect.left <= self.start_pos[0] and self.direction.x == -1:
                self.direction.x = 1
                self.rect.left = self.start_pos[0]
        else: 
            if self.rect.bottom >= self.end_pos[1] and self.direction.y == 1:
                self.direction.y = -1
                self.rect.bottom = self.end_pos[1]
            if self.rect.top <= self.start_pos[1] and self.direction.y == -1:
                self.direction.y = 1
                self.rect.top = self.start_pos[1]

    def update(self, dt):
        self.old_rect = self.rect.copy()
        self.rect.topleft += self.direction * self.speed * dt
        self.check_border()

class Boar(pygame.sprite.Sprite):
    def __init__(self, pos, frames, groups, collision_sprites, player):
        super().__init__(groups)
        self.frames, self.frame_index = frames, 0
        self.state = 'Walk'
        self.player = player

        self.direction = choice((-1, 1))
        self.speed = 100
        self.charge_speed = 450

        self.detection_range = 350
        self.attacking = False
        self.charge_timer = Timer(3000)

        self.charge_duration = 0.6
        self.charge_time = 0

        # scaling
        original_image = self.frames[self.state][self.frame_index]
        original_width, original_height = original_image.get_size()
        scale = 150 / original_height
        new_size = (int(original_width * scale), 150)
        self.frames = {
            state: [
                pygame.transform.scale(frame, new_size)
                for frame in animation_frames
            ]
            for state, animation_frames in self.frames.items()
        }

        self.image = self.frames[self.state][self.frame_index]
        self.rect = self.image.get_frect(bottomleft = pos)
        self.old_rect = self.rect.copy()
        self.z = Z_LAYERS['Main']

        self.direction = choice((-1, 1))
        self.collision_rects = [sprite.rect for sprite in collision_sprites]
        self.speed = 200
        self.detection_range = 450
        self.charge_speed = 450
        self.attacking = False
        self.charge_timer = Timer(2000)
        self.charge_duration = 1
        self.charge_time = 0
        self.dying = False

    def update(self, dt):
        self.charge_timer.update()

        # If dying, play Hit animation
        if self.dying:
            self.frame_index += ANIMATION_SPEED * dt

            if self.frame_index >= len(self.frames['Hit']):
                self.kill()
                return

            self.image = self.frames['Hit'][int(self.frame_index)]

            if self.direction > 0:
                self.image = pygame.transform.flip(self.image, True, False)

            return

        # Find direction and distance to player
        direction_to_player = vector(self.player.hitbox_rect.center) - vector(self.rect.center)
        distance = direction_to_player.length()

        # Detect player and start charging
        if distance < self.detection_range and not self.attacking and not self.charge_timer.active:
            self.attacking = True
            self.state = 'Run'
            self.frame_index = 0
            self.charge_time = 0

            if direction_to_player.x != 0:
                self.direction = 1 if direction_to_player.x > 0 else -1

        # Charging
        if self.attacking:
            self.charge_time += dt

            # Check for a ledge ahead
            if self.direction > 0:
                floor_rect = pygame.FRect(self.rect.right + 1, self.rect.bottom, 2, 5)
            else:
                floor_rect = pygame.FRect(self.rect.left - 3, self.rect.bottom, 2, 5)

            # Stop charging if there is no ground ahead
            if floor_rect.collidelist(self.collision_rects) < 0:
                self.attacking = False
                self.state = 'Walk'
                self.frame_index = 0
                self.charge_timer.activate()
                self.direction *= -1

            else:
                self.rect.x += self.direction * self.charge_speed * dt

            if self.charge_time >= self.charge_duration and self.attacking:
                self.attacking = False
                self.state = 'Walk'
                self.frame_index = 0
                self.charge_timer.activate()

        # Walking patrol
        else:
            self.state = 'Walk'

            # Check for wall and ledge ahead
            if self.direction > 0:
                wall_rect = pygame.FRect(self.rect.right, self.rect.top + 10, 2, self.rect.height - 20)
                floor_rect = pygame.FRect(self.rect.right + 1, self.rect.bottom, 2, 2)
            else:
                wall_rect = pygame.FRect(self.rect.left - 2, self.rect.top + 10, 2, self.rect.height - 20)
                floor_rect = pygame.FRect(self.rect.left - 3, self.rect.bottom, 2, 2)

            # Reverse direction if there's a wall or ledge
            if wall_rect.collidelist(self.collision_rects) >= 0 or \
            floor_rect.collidelist(self.collision_rects) < 0:
                self.direction *= -1

            else:
                self.rect.x += self.direction * self.speed * dt

        # Animation
        self.frame_index += ANIMATION_SPEED * dt
        self.image = self.frames[self.state][
            int(self.frame_index % len(self.frames[self.state]))
        ]

        # Face direction of movement
        if self.direction > 0:
            self.image = pygame.transform.flip(self.image, True, False)

class Bee(pygame.sprite.Sprite):
    def __init__(self, pos, frames, groups, Reversed, player):
        super().__init__(groups)

        if Reversed:
            # flip all frames
            self.frames = {}
            for key, surfs in frames.items():
                self.frames[key] = [pygame.transform.flip(surf, True, False) for surf in surfs]

        else:
            self.frames = frames

        self.frame_index = 0
        self.state = 'Fly'
        self.dying = False

        # scaling
        original_image = self.frames[self.state][self.frame_index]
        original_width, original_height = original_image.get_size()
        scale = 250 / original_height
        new_size = (int(original_width * scale), 250)
        self.frames = {
            state: [
                pygame.transform.scale(frame, new_size)
                for frame in animation_frames
            ]
            for state, animation_frames in self.frames.items()
        }

        self.image = self.frames[self.state][self.frame_index]
        self.rect = self.image.get_frect(topleft = pos)
        self.old_rect = self.rect.copy()
        self.z = Z_LAYERS['Main']
        self.player = player
        self.Reversed = Reversed
        self.speed = 250
        self.detection_range = 400
        self.attack_range = 65
        self.attacking = False
        self.attack_timer = Timer(3000)

    def state_management(self):
        pass

    def update(self, dt):
    # Death animation
        if self.dying:
            self.frame_index += ANIMATION_SPEED * dt

            if self.frame_index >= len(self.frames['Hit']):
                self.kill()
                return

            self.image = self.frames['Hit'][int(self.frame_index)]

            if self.Reversed:
                self.image = pygame.transform.flip(self.image, True, False)

            return
    # Update attack timer
        self.attack_timer.update()

    # Find direction to player
        direction = vector(self.player.hitbox_rect.center) - vector(self.rect.center)
        distance = direction.length()

        # Check if player is within detection range
        if distance < self.detection_range and not self.attacking:

            # Move towards player
            if distance > 0:
                direction = direction.normalize()
                self.rect.center += direction * self.speed * dt

        # Start attack when close enough
        if distance < self.attack_range and not self.attacking and not self.attack_timer.active:
            self.attacking = True
            self.state = 'Attack'
            self.frame_index = 0

        # Flying animation
        if not self.attacking:
            self.state = 'Fly'
            self.frame_index += ANIMATION_SPEED * dt
            self.image = self.frames['Fly'][
                int(self.frame_index % len(self.frames['Fly']))
            ]

        # Attack animation
        else:
            self.frame_index += ANIMATION_SPEED * dt

            if self.frame_index >= len(self.frames['Attack']):
                self.attacking = False
                self.state = 'Fly'
                self.frame_index = 0
                self.attack_timer.activate()

            else:
                self.image = self.frames['Attack'][int(self.frame_index)]

        # Face the player
        if direction.x > 0:
            facing_right = True
        elif direction.x < 0:
            facing_right = False
        else:
            facing_right = self.Reversed

        # Flip depending on original sprite direction
        if facing_right != self.Reversed:
            self.image = pygame.transform.flip(self.image, True, False)

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprites, frames, data):
        # general setup
        super().__init__(groups)
        self.z = Z_LAYERS['Main']
        self.data = data
        self.map_bottom = None

        # image
        self.frames, self.frame_index = frames, 0
        self.state, self.facing_right = 'Idle', True
        self.dying = False
        self.death_animation_finished = False
        self.og_image = self.frames[self.state][self.frame_index]
        #self.og_image = pygame.image.load(join('..', 'graphics', 'Character', 'Idle', '0.png')).convert_alpha()
        self.image = self.scale_image(self.og_image)
        

        # rects
        self.rect = self.image.get_frect(topleft = pos)
        self.hitbox_rect = self.rect.copy()
        self.hitbox_rect.width -= 120
        self.hitbox_rect.height -= 40

        self.hitbox_rect.centerx = self.rect.centerx
        self.hitbox_rect.bottom = self.rect.bottom
        #self.hitbox_rect = self.rect.inflate(-120, -80)
        #self.hitbox_rect.bottom = self.rect.bottom
        self.old_rect = self.hitbox_rect.copy()

    # movement
        self.direction = vector()
        self.speed = 400
        self.gravity = 3100
        self.jump = False
        self.jump_height = 1100
        self.attacking = False

    # collision
        self.collision_sprites = collision_sprites
        self.on_surface = {'floor': False, 'left': False, 'right': False}
        self.platform = None

        # timer
        self.timers = {
            'wall jump': Timer(400),
            'wall slide block': Timer(250),
            'attack block' : Timer(500),
            'hit' : Timer(400)
        }

    def input(self):
        keys = pygame.key.get_pressed()
        input_vector = vector(0, 0)

        if not self.timers['wall jump'].active:

            if keys[pygame.K_RIGHT]:
                input_vector.x += 1
                self.facing_right = True

            if keys[pygame.K_LEFT]:
                input_vector.x -= 1
                self.facing_right = False

            if keys[pygame.K_x]:
                self.attack()

            self.direction.x = input_vector.normalize().x if input_vector else input_vector.x

        if keys[pygame.K_SPACE]:
            self.jump = True

    def attack(self):
        if not self.timers['attack block'].active:
            self.attacking = True
            self.frame_index = 0
            self.timers['attack block'].activate()

    def move(self, dt):
        # horizontal
        self.hitbox_rect.x += self.direction.x * self.speed * dt
        self.collision('horizontal')
        # vertical
        if not self.on_surface['floor'] and any((self.on_surface['left'], self.on_surface['right'])) and not self.timers['wall slide block'].active:
            self.direction.y = 0
            self.hitbox_rect.y += self.gravity / 10 * dt
        else:
            self.direction.y += self.gravity /2 * dt
            self.hitbox_rect.y += self.direction.y * dt
            self.direction.y += self.gravity /2 * dt

        if self.jump:
            if self.on_surface['floor']:
                self.direction.y = -self.jump_height
                self.timers['wall slide block'].activate()
                self.hitbox_rect.bottom -= 1
            elif any((self.on_surface['left'], self.on_surface['right'])) and not self.timers['wall slide block'].active:
                self.timers['wall jump'].activate()
                self.direction.y = -self.jump_height
                self.direction.x = 1 if self.on_surface['left'] else -1
            self.jump = False

        self.collision('vertical')
        self.rect.midbottom = self.hitbox_rect.midbottom

    def platform_move(self, dt):
        if self.platform:
            self.hitbox_rect.topleft += self.platform.direction * self.platform.speed * dt

    def check_contact(self):
        floor_rect = pygame.Rect(self.hitbox_rect.bottomleft, (self.hitbox_rect.width, 5))
        right_rect = pygame.Rect(self.hitbox_rect.topright + vector(0, self.hitbox_rect.height / 4), (2, self.hitbox_rect.height / 2))
        left_rect = pygame.Rect(self.hitbox_rect.topleft + vector(-2, self.hitbox_rect.height / 4), (2, self.hitbox_rect.height / 2))
        collide_rects = [sprite.rect for sprite in self.collision_sprites]

        # collisions
        self.on_surface['floor'] = True if floor_rect.collidelist(collide_rects) >= 0 else False
        self.on_surface['right'] = True if right_rect.collidelist(collide_rects) >= 0 else False
        self.on_surface['left']  = True if left_rect.collidelist(collide_rects) >= 0 else False

        self.platform = None
        for sprite in [sprite for sprite in self.collision_sprites.sprites() if hasattr(sprite, 'moving')]:
            if sprite.rect.colliderect(floor_rect):
                self.platform = sprite
        
    def collision(self, axis):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if axis == 'horizontal':
                    # left
                     if self.hitbox_rect.left <= sprite.rect.right and int(self.old_rect.left) >= int(sprite.old_rect.right):
                        self.hitbox_rect.left = sprite.rect.right
                    # right
                     if self.hitbox_rect.right >= sprite.rect.left and int(self.old_rect.right) <= int(sprite.old_rect.left):
                        self.hitbox_rect.right = sprite.rect.left
                else: # vertical
                    # top
                    if self.hitbox_rect.top <= sprite.rect.bottom and int(self.old_rect.top) >= int(sprite.old_rect.bottom):
                        self.hitbox_rect.top = sprite.rect.bottom
                        if hasattr(sprite, 'moving'):
                            self.hitbox_rect.top += 6
                    # bottom
                    if self.hitbox_rect.bottom >= sprite.rect.top and int(self.old_rect.bottom) <= int(sprite.old_rect.top + 5):
                        self.hitbox_rect.bottom = sprite.rect.top
                        self.direction.y = 0

    def update_timers(self):
        for timer in self.timers.values():
            timer.update()

    def scale_image(self, image):
        original_width, original_height = image.get_size()

        scale = 200 / original_height
        new_size = (int(original_width * scale), 200)

        return pygame.transform.scale(image, new_size)

    def animate(self, dt):

        # Death animation
        if self.dying:
            self.frame_index += ANIMATION_SPEED * dt

            if self.frame_index >= len(self.frames['Dead']):
                self.frame_index = len(self.frames['Dead']) - 1
                self.death_animation_finished = True

            self.og_image = self.frames['Dead'][int(self.frame_index)]
            self.image = self.scale_image(self.og_image)
            self.image = self.image if self.facing_right else pygame.transform.flip(self.image, True, False)
            return

        if self.timers['hit'].active:
            self.flicker(dt)
            return
    
        animation_speed = ANIMATION_SPEED * 2 if self.state == 'Attack' else ANIMATION_SPEED
        self.frame_index += animation_speed * dt
        if self.state == 'Attack' and self.frame_index >= len(self.frames[self.state]):
            self.state = 'Idle'
        self.og_image = self.frames[self.state][int(self.frame_index % len(self.frames[self.state]))]
        self.image = self.scale_image(self.og_image)
        self.image = self.image if self.facing_right else pygame.transform.flip(self.image, True, False)

        if self.attacking and self.frame_index > len(self.frames[self.state]):
            self.attacking = False    

    def get_state(self):

            if self.timers['hit'].active:
                return

            if self.attacking:
                self.state = 'Attack'
            elif self.on_surface['floor']:
                self.state = 'Idle' if self.direction.x == 0 else 'Run'
            else:
                if any((self.on_surface['left'], self.on_surface['right'])):
                    self.state = 'WallSlide'
                else:
                    self.state = 'Jump' if self.direction.y < 0 else 'Fall'

    def get_damage(self):
        if not self.timers['hit'].active and not self.dying:
            self.data.health -= 1

            if self.data.health <= 0:
                self.data.health = 0
                self.dying = True
                self.state = 'Dead'
                self.frame_index = 0
                self.attacking = False
                return

            self.timers['hit'].activate()
            self.frame_index = 0
            self.state = 'Damage'

    def flicker(self, dt):
            self.state = 'Damage'
            self.frame_index += ANIMATION_SPEED * 2 * dt

            self.og_image = self.frames['Damage'][
                int(self.frame_index % len(self.frames['Damage']))
            ]

            self.image = self.scale_image(self.og_image)
            self.image = self.image if self.facing_right else pygame.transform.flip(self.image, True, False)

    def update(self, dt):
        self.old_rect = self.hitbox_rect.copy()
        self.update_timers()

        # If dead, only play death animation
        if self.dying:
            self.animate(dt)
            return

        self.input()
        self.move(dt)
        self.platform_move(dt)
        self.check_contact()

        # Die if player falls off the map
        if self.map_bottom is not None and self.hitbox_rect.top > self.map_bottom + 200:
            self.dying = True
            self.state = 'Dead'
            self.frame_index = 0
            self.attacking = False
            self.animate(dt)
            return

        self.get_state()
        self.animate(dt)

if __name__ == '__main__':
    game = Game()
    game.run()


