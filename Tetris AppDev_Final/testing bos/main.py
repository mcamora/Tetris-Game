import pygame
import sys
from game import TetrisGame
from menu import MainMenu
from settings import key_settings_menu
from pause import PauseMenu
from game_over import GameOverOverlay
from music_overlay import MusicOverlay
from BratOverlay import BratOverlay

class GameManager:
    def __init__(self): 
        pygame.init()
        
        # --- MUSIC PLAYLIST SETUP ---
        self.playlist = [
            {"file": "Tetris AppDev_Final/anaheim.mp3",
              "title": "Anaheim", 
              "artist": "NIKI"
            },
            {"file": "Tetris Appdev_Final/backburner.mp3", 
             "title": "Backburner", 
             "artist": "NIKI"
            },
            {"file": "Tetris AppDev_Final/oceans&engines.mp3", 
             "title": "Oceans & Engines", 
             "artist": "NIKI"
            },
            {"file": "Tetris AppDev_Final/thewayilovedyou.mp3",
                "title": "The Way I Loved You", 
                "artist": "Taylor Swift"
            },
            {"file": "Tetris AppDev_Final/alltoowell.mp3",
                "title": "All Too Well", 
                "artist": "Taylor Swift"
            },
            {
                "file": "Tetris AppDev_Final/cardigan.mp3",
                "title": "Cardigan",
                "artist": "Taylor Swift"
            }
        ]
        self.current_track = 0
        self.is_paused = False

        self.screen_width = 800
        self.screen_height = 680
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Tetris")

        self.music_overlay = MusicOverlay(self.screen_width, self.screen_height)
        self.brat_overlay = BratOverlay(
            self.screen_width, self.screen_height, lyric_text="backburner?", font_size=40
        )
        
        self.music_overlay = MusicOverlay(800, 680)
        
        # Set a custom event for when a song ends
        pygame.mixer.music.set_endevent(pygame.USEREVENT + 1)
        self.play_music()
        # --------------------------------
        
        self.screen_width = 800
        self.screen_height = 680  # Increased from 600 to fit full board
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Tetris")
        self.clock = pygame.time.Clock()
        
        self.pause_menu = PauseMenu(self.screen_width, self.screen_height)
        self.state = "MENU"  # MENU, PLAYING, PAUSED, GAME_OVER
        self.menu = MainMenu(self.screen_width, self.screen_height)
        self.game = None
        self.game_over_overlay = None
    
    def play_music(self):
        """Play the current track and move to the next in the playlist"""
        track = self.playlist[self.current_track]
        pygame.mixer.music.load(track["file"])
        pygame.mixer.music.play()
        # Advance track index (loop back to start if at end)
        self.music_overlay.set_song(track["title"], track["artist"])  # Display only the file name

    def next_track(self):
        """Advance to the next track in the playlist"""
        self.current_track = (self.current_track + 1) % len(self.playlist)
        self.play_music()

    def prev_track(self):
        """Go back to the previous track in the playlist"""
        self.current_track = (self.current_track - 1) % len(self.playlist)
        self.play_music()

    def toggle_pause_music(self):
        if self.is_paused:
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()
        self.is_paused = not self.is_paused
    
    def run(self):
        """Main game loop with state management"""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m:  # Pause/Unpause music
                        self.toggle_pause_music()
                    elif event.key == pygame.K_n:  # Next track
                        self.next_track()
                    elif event.key == pygame.K_b:  # Pause/Unpause music
                        self.prev_track()
                
                # Check for music end event
                if event.type == pygame.USEREVENT + 1:
                    self.play_music()
                
                if self.state == "MENU":
                    action = self.menu.handle_input(event)
                    if action == "PLAY":
                        self.state = "PLAYING"
                        self.game = TetrisGame()
                    elif action == "QUIT":
                        running = False
                
                elif self.state == "PLAYING":
                    if self.game:
                        game_result = self.game.handle_event(event)
                        if game_result == "QUIT":
                            self.state = "MENU"
                            self.game = None
                        elif game_result == "PAUSE":
                            self.state = "PAUSED"
                
                elif self.state == "PAUSED":
                    action = self.pause_menu.handle_input(event)
                    if action == "CONTINUE":
                        self.state = "PLAYING"
                    elif action == "QUIT":
                        self.state = "MENU"
                        self.game = None
                elif self.state == "GAME_OVER":
                    if self.game_over_overlay:
                        self.game_over_overlay.draw(self.screen)
                    self.brat_overlay.draw(self.screen)
                    action = self.game_over_overlay.handle_input(event)
                    if action == "RETRY":
                        self.game = TetrisGame()
                        self.state = "PLAYING"
                        self.game_over_overlay = None
                    elif action == "HOME":
                        self.state = "MENU"
                        self.game_over_overlay = None
            
            # Update and draw based on state
            if self.state == "MENU":
                self.menu.draw(self.screen)
            
            elif self.state == "PLAYING":
                if self.game:
                    self.game.update()
                    if self.game.game_over:
                        self.game_over_overlay = GameOverOverlay(
                            self.screen_width, self.screen_height, self.game.score
                        )
                        self.game_over_overlay.save_high_scores()
                        self.menu.add_score(self.game.score)
                        self.state = "GAME_OVER"
                        self.game = None
                    else:
                        self.game.draw(self.screen)
            
            elif self.state == "PAUSED":
                if self.game:
                    self.game.draw(self.screen)
                self.pause_menu.draw(self.screen)
            
            elif self.state == "GAME_OVER":
                if self.game_over_overlay:
                    self.game_over_overlay.draw(self.screen)

            self.music_overlay.draw(self.screen)
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()


def main():
    """Initialize and start the game manager"""
    try:
        game_manager = GameManager()
        game_manager.run()
    except Exception as e:
        print(f"Error running Tetris game: {e}")
        pygame.quit()
        sys.exit(1)


if __name__ == "__main__":
    main()
