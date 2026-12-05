import pygame
import sys

def key_settings_menu(screen, screen_width, screen_height):
    font = pygame.font.SysFont(None, 36)
    title_font = pygame.font.SysFont(None, 56, bold=True)

    # === Default key bindings ===
    key_bindings = {
        "Move Left": pygame.K_a,
        "Move Right": pygame.K_d,
        "Rotate": pygame.K_w,
        "Soft Drop": pygame.K_s,
        "Hard Drop": pygame.K_SPACE,
        "Hold": pygame.K_LSHIFT,
        "Pause": pygame.K_p
    }

    # === Default volumes ===
    music_volume = 0.5
    sfx_volume = 0.5
    pygame.mixer.music.set_volume(music_volume)

    # Options (order shown in menu)
    options = list(key_bindings.keys()) + ["Music Volume", "SFX Volume", "Done"]

    selected = 0
    waiting_for_key = None
    clock = pygame.time.Clock()
    running = True

    while running:
        screen.fill((50, 50, 100))

        # === Draw settings panel ===
        panel_width, panel_height = 550, 650
        panel_rect = pygame.Rect(
            (screen_width - panel_width) // 2,
            (screen_height - panel_height) // 2,
            panel_width,
            panel_height
        )
        pygame.draw.rect(screen, (20, 20, 30), panel_rect, border_radius=20)
        pygame.draw.rect(screen, (100, 100, 120), panel_rect, 4, border_radius=20)

        # Title
        title = title_font.render("OPTIONS", True, (255, 255, 255))
        screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_rect.top + 20))

        # === Draw options ===
        start_y = panel_rect.top + 100
        spacing = 50

        for i, option in enumerate(options):
            color = (255, 200, 50) if i == selected else (220, 220, 220)

            if option == "Done":
                text = font.render("DONE", True, color)
                screen.blit(text, (panel_rect.centerx - text.get_width() // 2,
                                   start_y + i * spacing))

            elif option == "Music Volume":
                # Label
                label = font.render("Music Volume", True, color)
                screen.blit(label, (panel_rect.left + 40, start_y + i * spacing))

                # Value
                value = font.render(f"{int(music_volume * 100)}%", True, color)
                screen.blit(value, (panel_rect.right - 140, start_y + i * spacing))

                # +/- indicators
                minus = font.render("-", True, (255, 100, 100))
                plus = font.render("+", True, (100, 255, 100))
                screen.blit(minus, (panel_rect.right - 190, start_y + i * spacing))
                screen.blit(plus, (panel_rect.right - 70, start_y + i * spacing))

            elif option == "SFX Volume":
                # Label
                label = font.render("SFX Volume", True, color)
                screen.blit(label, (panel_rect.left + 40, start_y + i * spacing))

                # Value
                value = font.render(f"{int(sfx_volume * 100)}%", True, color)
                screen.blit(value, (panel_rect.right - 140, start_y + i * spacing))

                # +/- indicators
                minus = font.render("-", True, (255, 100, 100))
                plus = font.render("+", True, (100, 255, 100))
                screen.blit(minus, (panel_rect.right - 190, start_y + i * spacing))
                screen.blit(plus, (panel_rect.right - 70, start_y + i * spacing))

            else:
                # Key bindings
                label = font.render(option, True, color)
                key_name = pygame.key.name(key_bindings[option])
                value = font.render(key_name, True, color)

                screen.blit(label, (panel_rect.left + 40, start_y + i * spacing))
                screen.blit(value, (panel_rect.right - 140, start_y + i * spacing))

        # "Press new key" prompt
        if waiting_for_key is not None:
            msg = font.render("Press a new key...", True, (255, 255, 255))
            screen.blit(msg, (panel_rect.centerx - msg.get_width() // 2, panel_rect.bottom - 50))

        pygame.display.flip()

        # === Input handling ===
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if waiting_for_key is not None:
                if event.type == pygame.KEYDOWN:
                    key_bindings[options[waiting_for_key]] = event.key
                    waiting_for_key = None
            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        selected = (selected - 1) % len(options)
                    elif event.key == pygame.K_DOWN:
                        selected = (selected + 1) % len(options)
                    elif event.key == pygame.K_RETURN:
                        if options[selected] == "Done":
                            running = False
                        elif options[selected] in ["Music Volume", "SFX Volume"]:
                            pass  # Use arrows to change
                        else:
                            waiting_for_key = selected

                    # Music Volume
                    elif event.key == pygame.K_LEFT and options[selected] == "Music Volume":
                        music_volume = max(0.0, music_volume - 0.1)
                        pygame.mixer.music.set_volume(music_volume)
                    elif event.key == pygame.K_RIGHT and options[selected] == "Music Volume":
                        music_volume = min(1.0, music_volume + 0.1)
                        pygame.mixer.music.set_volume(music_volume)

                    # SFX Volume
                    elif event.key == pygame.K_LEFT and options[selected] == "SFX Volume":
                        sfx_volume = max(0.0, sfx_volume - 0.1)
                    elif event.key == pygame.K_RIGHT and options[selected] == "SFX Volume":
                        sfx_volume = min(1.0, sfx_volume + 0.1)

        clock.tick(60)

    return key_bindings, music_volume, sfx_volume
