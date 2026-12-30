
import pygame
import sys
import random
import math

# --------------------------------------------------
# 1. INITIALISE THE GAME
# --------------------------------------------------

pygame.init()

WIDTH = 900
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mochi's Little Garden")

clock = pygame.time.Clock()

# Colours
DARK_BROWN = (75, 48, 45)
WHITE = (255, 255, 255)
PINK = (255, 170, 190)
RED = (220, 65, 75)

# --------------------------------------------------
# 2. LOAD THE BACKGROUND
# --------------------------------------------------

background = pygame.image.load(
    "assets/backgrounds/garden_background.png"
).convert()

background = pygame.transform.scale(
    background, (WIDTH, HEIGHT)
)

# --------------------------------------------------
# 3. LOAD MOCHI'S SPRITES
# --------------------------------------------------

mochi_front = pygame.image.load(
    "assets/sprites/mochi_front.png"
).convert_alpha()

mochi_back = pygame.image.load(
    "assets/sprites/mochi_back.png"
).convert_alpha()

mochi_side = pygame.image.load(
    "assets/sprites/mochi_side.png"
).convert_alpha()

SPRITE_SIZE = (128, 128)

mochi_front = pygame.transform.scale(
    mochi_front, SPRITE_SIZE
)

mochi_back = pygame.transform.scale(
    mochi_back, SPRITE_SIZE
)

mochi_side = pygame.transform.scale(
    mochi_side, SPRITE_SIZE
)

mochi_side_flipped = pygame.transform.flip(
    mochi_side, True, False
)

# --------------------------------------------------
# 4. LOAD STRAWBERRY AND SNAIL
# --------------------------------------------------

strawberry = pygame.image.load(
    "assets/sprites/strawberry.png"
).convert_alpha()

snail_image = pygame.image.load(
    "assets/sprites/snail.png"
).convert_alpha()

# Remove pure black backgrounds from generated sprites
strawberry.set_colorkey((0, 0, 0))
snail_image.set_colorkey((0, 0, 0))

strawberry = pygame.transform.scale(
    strawberry, (42, 42)
)

snail_image = pygame.transform.scale(
    snail_image, (90, 75)
)

# --------------------------------------------------
# 5. GAME SETTINGS
# --------------------------------------------------

PLAYER_SPEED = 230
SNAIL_SPEED = 70

MAX_STRAWBERRIES = 7
NUMBER_OF_SNAILS = 2

# --------------------------------------------------
# 6. OBSTACLES
# --------------------------------------------------

# These are invisible rectangles that Mochi cannot walk through.
#
# IMPORTANT:
# These coordinates are initial estimates.
# We will adjust them to match your actual garden artwork.

obstacles = [

    # Example tree collision areas
    pygame.Rect(40, 30, 110, 100),
    pygame.Rect(730, 30, 130, 100),

    # Example bushes / scenery
    pygame.Rect(40, 430, 130, 100),
    pygame.Rect(740, 430, 120, 100),

    # Example pond
    pygame.Rect(350, 40, 180, 110),

    # Example fence sections
    pygame.Rect(200, 20, 130, 25),
    pygame.Rect(560, 20, 130, 25),
]

# --------------------------------------------------
# 7. RANDOM SPAWNING
# --------------------------------------------------

def find_random_position(size, avoid_player=True, player_rect=None):

    for attempt in range(1000):

        x = random.randint(30, WIDTH - size - 30)
        y = random.randint(30, HEIGHT - size - 30)

        new_rect = pygame.Rect(x, y, size, size)

        # Avoid obstacles
        blocked = False

        for obstacle in obstacles:
            if new_rect.colliderect(obstacle.inflate(20, 20)):
                blocked = True
                break

        if blocked:
            continue

        # Avoid spawning directly on Mochi
        if avoid_player and player_rect is not None:
            if new_rect.colliderect(player_rect.inflate(150, 150)):
                continue

        return x, y

    # Fallback position if a suitable location cannot be found
    return WIDTH // 2, HEIGHT // 2


# --------------------------------------------------
# 8. CREATE STRAWBERRIES
# --------------------------------------------------

def create_strawberry(player_rect):

    x, y = find_random_position(
        42,
        avoid_player=True,
        player_rect=player_rect
    )

    return strawberry.get_rect(topleft=(x, y))


def create_strawberries(player_rect):

    return [
        create_strawberry(player_rect)
        for _ in range(MAX_STRAWBERRIES)
    ]


# --------------------------------------------------
# 9. CREATE SNAILS
# --------------------------------------------------

def create_snail(player_rect):

    x, y = find_random_position(
        70,
        avoid_player=True,
        player_rect=player_rect
    )

    return {
        "rect": pygame.Rect(x, y, 70, 70),
        "image": snail_image
    }


def create_snails(player_rect):

    return [
        create_snail(player_rect)
        for _ in range(NUMBER_OF_SNAILS)
    ]


# --------------------------------------------------
# 10. RESET THE GAME
# --------------------------------------------------

def reset_game():

    global mochi_rect
    global current_sprite
    global strawberries
    global snails
    global score
    global game_over

    current_sprite = mochi_front

    # Mochi starts in the middle
    mochi_rect = pygame.Rect(
        WIDTH // 2 - 25,
        HEIGHT // 2 - 30,
        50,
        60
    )

    score = 0
    game_over = False

    strawberries = create_strawberries(mochi_rect)
    snails = create_snails(mochi_rect)


# --------------------------------------------------
# 11. MOVE MOCHI WITHOUT WALKING THROUGH OBSTACLES
# --------------------------------------------------

def move_player(dx, dy):

    # Move horizontally first
    mochi_rect.x += dx

    for obstacle in obstacles:

        if mochi_rect.colliderect(obstacle):

            if dx > 0:
                mochi_rect.right = obstacle.left

            elif dx < 0:
                mochi_rect.left = obstacle.right

    # Move vertically
    mochi_rect.y += dy

    for obstacle in obstacles:

        if mochi_rect.colliderect(obstacle):

            if dy > 0:
                mochi_rect.bottom = obstacle.top

            elif dy < 0:
                mochi_rect.top = obstacle.bottom

    # Keep Mochi inside the game window
    mochi_rect.clamp_ip(screen.get_rect())


# --------------------------------------------------
# 12. DRAW GAME OVER SCREEN
# --------------------------------------------------

def draw_game_over():

    # Dark transparent overlay
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(170)
    overlay.fill(DARK_BROWN)

    screen.blit(overlay, (0, 0))

    # Draw text on a small surface to give it a pixelated look
    small_surface = pygame.Surface((300, 100))
    small_surface.fill(DARK_BROWN)

    pixel_font = pygame.font.SysFont(
        "monospace", 25, bold=True
    )

    text = pixel_font.render(
        "GAME OVER", True, WHITE
    )

    text_rect = text.get_rect(
        center=(150, 50)
    )

    small_surface.blit(text, text_rect)

    pixelated_text = pygame.transform.scale(
        small_surface, (600, 200)
    )

    screen.blit(
        pixelated_text,
        pixelated_text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 - 40)
        )
    )

    # Restart instruction
    instruction_font = pygame.font.SysFont(
        "monospace", 20, bold=True
    )

    instruction = instruction_font.render(
        "CLICK ANYWHERE TO RESTART",
        True,
        PINK
    )

    instruction_rect = instruction.get_rect(
        center=(WIDTH // 2, HEIGHT // 2 + 110)
    )

    screen.blit(instruction, instruction_rect)


# --------------------------------------------------
# 13. START THE GAME
# --------------------------------------------------

reset_game()

running = True

while running:

    dt = clock.tick(60) / 1000

    # --------------------------------------------------
    # HANDLE EVENTS
    # --------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Restart after game over
        if event.type == pygame.MOUSEBUTTONDOWN:

            if game_over:
                reset_game()

    # --------------------------------------------------
    # GAMEPLAY
    # --------------------------------------------------

    if not game_over:

        # Keyboard input
        keys = pygame.key.get_pressed()

        dx = 0
        dy = 0

        # Default idle direction
        current_sprite = mochi_front

        # Movement and direction
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
            current_sprite = mochi_side_flipped

        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
            current_sprite = mochi_side

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -1
            current_sprite = mochi_back

        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = 1
            current_sprite = mochi_front

        # Normalise diagonal movement
        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        # Move Mochi
        move_player(
            int(dx * PLAYER_SPEED * dt),
            int(dy * PLAYER_SPEED * dt)
        )

        # --------------------------------------------------
        # STRAWBERRY COLLECTION
        # --------------------------------------------------

        for berry in strawberries[:]:

            if mochi_rect.colliderect(berry):

                strawberries.remove(berry)
                score += 1

                # Spawn a replacement strawberry
                strawberries.append(
                    create_strawberry(mochi_rect)
                )

        # --------------------------------------------------
        # SNAIL MOVEMENT
        # --------------------------------------------------

        for snail in snails:

            snail_rect = snail["rect"]

            # Find direction from snail to Mochi
            difference_x = (
                mochi_rect.centerx - snail_rect.centerx
            )

            difference_y = (
                mochi_rect.centery - snail_rect.centery
            )

            distance = math.hypot(
                difference_x,
                difference_y
            )

            # Move towards Mochi
            if distance > 0:

                movement_x = (
                    difference_x / distance
                ) * SNAIL_SPEED * dt

                movement_y = (
                    difference_y / distance
                ) * SNAIL_SPEED * dt

                snail_rect.x += int(movement_x)
                snail_rect.y += int(movement_y)

            # Keep snails inside the window
            snail_rect.clamp_ip(screen.get_rect())

            # Check collision with Mochi
            if mochi_rect.colliderect(
                snail_rect.inflate(-15, -15)
            ):

                game_over = True

        # --------------------------------------------------
        # MAINTAIN THE NUMBER OF SNAILS
        # --------------------------------------------------

        while len(snails) < NUMBER_OF_SNAILS:

            snails.append(
                create_snail(mochi_rect)
            )

    # --------------------------------------------------
    # DRAW EVERYTHING
    # --------------------------------------------------

    # Draw garden
    screen.blit(background, (0, 0))

    # Draw strawberries
    for berry in strawberries:

        screen.blit(
            strawberry,
            berry
        )

    # Draw snails
    for snail in snails:

        screen.blit(
            snail["image"],
            snail["rect"]
        )

    # Draw Mochi
    mochi_draw_rect = current_sprite.get_rect(
        center=mochi_rect.center
    )

    screen.blit(
        current_sprite,
        mochi_draw_rect
    )

    # --------------------------------------------------
    # SCORE
    # --------------------------------------------------

    score_font = pygame.font.SysFont(
        "monospace", 24, bold=True
    )

    score_text = score_font.render(
        f"STRAWBERRIES: {score}",
        True,
        DARK_BROWN
    )

    screen.blit(
        score_text,
        (20, 20)
    )

    # --------------------------------------------------
    # GAME OVER
    # --------------------------------------------------

    if game_over:

        draw_game_over()

    pygame.display.flip()


# --------------------------------------------------
# 14. CLOSE THE GAME
# --------------------------------------------------

pygame.quit()
sys.exit()
