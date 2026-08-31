#This file has the MathsQuestApp class, the main application class
#It owns the actual Tkinter window, keeps track of the current StudentProfile, and handles switching between screens. It does not know or care what is inside any individual screen, it just holds them all and shows one at a time. The app manages navigation, each screen manages its own content, that split is what keeps the class structure clean

import tkinter as tk #This imports Tkinter

from constants import WindowConstants, ImagePaths
from student_profile import StudentProfile
from level_manager import LevelManager
from levels import LEVELS
from leaderboard import Leaderboard
from progress_manager import ProgressManager
from mission_statistics import MissionStatistics
from assets import AssetManager
from screens import (
    TitleScreen,
    MainMenuScreen,
    HowToPlayScreen,
    NameEntryScreen,
    LevelSelectScreen,
    LoadMissionScreen,
    LeaderboardScreen,
    GameplayScreen,
    ResultsScreen,
    ChooseRocketScreen,
    StatisticsScreen,
)


#This class is for the main application window and controlling which screen is shown
class MathsQuestApp(tk.Tk):

    def __init__(self): #This function sets up the whole app when it first opens
        super().__init__()

        self.title(WindowConstants.TITLE)
        self.geometry(f"{WindowConstants.WIDTH}x{WindowConstants.HEIGHT}")
        self.resizable(False, False)

        #On some computers, macOS especially, the very first click on a freshly opened window just brings the window into focus and does not actually reach the button underneath it. That is why the Start button seemed to do nothing on the very first click. Forcing focus onto the window as soon as it opens fixes this, so the first real click already works normally
        self.lift()
        self.focus_force()

        self.student_profile = StudentProfile() #This is the one shared StudentProfile for the whole session, screens read and write to it through self.controller instead of keeping their own separate copy

        self.level_manager = LevelManager(LEVELS) #This is the one shared LevelManager, it tracks which levels are unlocked for the whole session

        self.leaderboard = Leaderboard() #This tracks the top scoring attempts across all levels
        self.progress_manager = ProgressManager() #This handles actually reading and writing the save file

        self.mission_statistics = MissionStatistics(LEVELS) #This tracks attempt history for every level, used by the Statistics screen. This is separate from Leaderboard because Leaderboard only remembers the very top scores, while this remembers every level's full history, whether the student passed or not

        #The leaderboard works like a shared high score table, so it gets loaded straight away here if a save file already exists, instead of waiting for the player to click Load Mission
        #The student's own name, rocket, unlocked levels, and mission statistics are NOT restored here on purpose, those stay private until the player actually clicks Load Mission themselves, so a fresh launch never shows a different player's name, levels, or stats by surprise
        existing_save_data = self.progress_manager.load_progress()
        if existing_save_data is not None: #This if statement only runs if a save file was actually found
            self.apply_loaded_leaderboard_and_stats(existing_save_data)

        self.asset_manager = AssetManager(ImagePaths.IMAGE_DIR) #This is the one shared AssetManager that loads and remembers every image, so no image gets loaded from disk more than once

        self.selected_level_id = None #This is which level the player just picked on Level Select, GameplayScreen reads this when it is built. It stays None until a level is actually chosen

        self.last_completed_session = None #This holds the LevelSession from whatever level was just finished, so Results can show the score, hearts and accuracy
        self.last_completed_level = None #This holds which Level was just finished

        self.last_result_made_leaderboard = False #This identifies if the last attempt made it onto the leaderboard, so Results knows whether to show the extra See Leaderboard button

        self.last_load_succeeded = False #This identifies if the last Load Mission click actually found a save file, so LoadMissionScreen knows which message to show. This gets set by MainMenuScreen's button instead of LoadMissionScreen itself, see screens.py for why

        #This container frame is used to stack every screen on top of each other, only one is ever raised (shown) at a time
        self._container = tk.Frame(self, width=WindowConstants.WIDTH, height=WindowConstants.HEIGHT)
        self._container.pack(fill="both", expand=True)
        self._container.pack_propagate(False)

        self._screens = {} #This dictionary stores every screen that has been created, so they do not need to be rebuilt from scratch every single time
        self._register_screen(TitleScreen)
        self._register_screen(MainMenuScreen)
        self._register_screen(HowToPlayScreen)
        self._register_screen(NameEntryScreen)
        self._register_screen(LevelSelectScreen)
        self._register_screen(LoadMissionScreen)
        self._register_screen(LeaderboardScreen)
        self._register_screen(GameplayScreen)
        self._register_screen(ResultsScreen)
        self._register_screen(ChooseRocketScreen)
        self._register_screen(StatisticsScreen)

        self.show_screen("TitleScreen") #This shows the Title screen first, since that is the very first thing the player should see

    def _register_screen(self, screen_class): #This function creates one instance of a screen, stacks it in the container, and remembers it for later
        screen_instance = screen_class(parent=self._container, controller=self)
        screen_name = screen_class.__name__
        self._screens[screen_name] = screen_instance
        screen_instance.place(x=0, y=0, relwidth=1, relheight=1)

    def show_screen(self, screen_name): #This function brings the requested screen to the front
        #Some screens need to be rebuilt fresh every time they are shown instead of reusing whatever they last had, for example NameEntryScreen needs to clear old input, and GameplayScreen needs a brand new attempt
        screens_that_reset_on_every_visit = (
            "NameEntryScreen",
            "MainMenuScreen",
            "LevelSelectScreen",
            "LeaderboardScreen",
            "LoadMissionScreen",
            "GameplayScreen",
            "ResultsScreen",
            "ChooseRocketScreen",
            "StatisticsScreen",
        )
        if screen_name in screens_that_reset_on_every_visit: #This if statement only rebuilds the screen if it is one of the ones listed above
            self._rebuild_screen(screen_name)

        target_screen = self._screens[screen_name] #This finds the screen that needs to be shown
        target_screen.tkraise() #This brings that screen to the front, on top of every other screen

    def _rebuild_screen(self, screen_name): #This function destroys a screen and creates a brand new one in its place, so it starts fresh
        old_screen = self._screens[screen_name]
        screen_class = type(old_screen) #This identifies which class the old screen was, so a new one of the same type can be made
        old_screen.destroy()

        new_screen = screen_class(parent=self._container, controller=self)
        new_screen.place(x=0, y=0, relwidth=1, relheight=1)
        self._screens[screen_name] = new_screen

    def quit_program(self): #This function closes the application window
        self.destroy()

    def save_progress(self): #This function saves the student's current progress to file. GameplayScreen calls this every time a level ends, so nothing gets lost even if the program is closed straight after playing
        self.progress_manager.save_progress(
            self.student_profile, self.level_manager, self.leaderboard, self.mission_statistics
        )

    def load_progress(self): #This function reads the save file and returns it as a dictionary, or None if there is nothing saved yet
        return self.progress_manager.load_progress()

    def apply_loaded_leaderboard_and_stats(self, progress_data): #This function restores just the leaderboard from a loaded save file
        #This is kept separate from apply_loaded_personal_progress because these are genuinely different kinds of data. The leaderboard should already be showing on screen the moment the program opens, like a shared high score table, while the student's own name, unlocked levels, and mission statistics are personal to whoever is currently playing, and should only load when that player clicks Load Mission themselves
        self.leaderboard.entries = progress_data.get("leaderboard", [])

    def apply_loaded_personal_progress(self, progress_data): #This function restores the parts of a save file that belong to one specific student, their name, rocket, unlocked levels, and mission statistics. This only gets called from the Load Mission button
        self.student_profile.set_name(progress_data["student_name"])
        self.student_profile.set_rocket_choice(
            progress_data.get("rocket_choice_id", self.student_profile.rocket_choice_id)
        )

        valid_level_ids = {level.level_id for level in self.level_manager.levels} #This is every level id that actually exists in the current version of the game
        loaded_level_ids = set(progress_data.get("unlocked_level_ids", [])) #This is every level id saved in the file
        self.level_manager.unlocked_level_ids = loaded_level_ids & valid_level_ids #This only keeps level ids that exist in both, so an old save file cannot unlock a level that has since been removed

        #This is a safety check, if the save file was somehow missing every unlocked level, for example a corrupted file, this makes sure the first level stays unlocked so the student is not stuck with nothing to play
        if not self.level_manager.unlocked_level_ids:
            first_level = self.level_manager.levels[0]
            self.level_manager.unlocked_level_ids = {first_level.level_id}

        saved_statistics = progress_data.get("mission_statistics", {}) #This is the stats that were saved for whichever student this save file belongs to
        self.mission_statistics.load_from_dict(saved_statistics) #This restores those stats, moved here from apply_loaded_leaderboard_and_stats since stats belong to one specific student, not to everyone
