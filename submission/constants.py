#This file has every fixed value used across the program, so nothing has to be typed twice in different files
#If something needs to change, like the window size or a colour, it only has to change here in one place

import os #This imports the os module, used to build file paths

#This class is for the window's size and title
class WindowConstants:
    WIDTH = 900
    HEIGHT = 600
    TITLE = "Milky Way Maths"


#This class is for file locations, used by ProgressManager to save and load the student's progress
class FilePaths:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__)) #This works out the folder this program is running from, so the save file always saves to the right place no matter which computer runs it
    SAVE_FILE_PATH = os.path.join(BASE_DIR, "progress.json") #This is the actual location of the save file


#This class is for the gameplay settings, like how many questions are in a level
class GameplayConstants:
    QUESTIONS_PER_LEVEL = 10
    STARTING_HEARTS = 3
    PASS_MARK = 8 #This is the score needed out of 10 to unlock the next level


#This class is for every image filename the game uses, kept in one place so no screen has to type a filename itself
class ImagePaths:

    IMAGE_DIR = os.path.join(FilePaths.BASE_DIR, "images") #This is the folder every image below actually lives in

    BACKGROUND = "background_space.jpg"

    HEART_FULL = "heart_full.png"
    HEART_EMPTY = "heart_empty.png"

    STAR = "star_icon.png"

    ASTEROID_ICON = "asteroid_icon.png"
    MOON_ICON = "moon_icon.png"
    GALAXY_ICON = "galaxy_icon.png"


#This class is for the standard pixel sizes images get resized to before being shown
class IconSize:
    BACKGROUND = (WindowConstants.WIDTH, WindowConstants.HEIGHT)
    HEART = (28, 28)
    STAR_SMALL = (28, 28)
    STAR_MEDIUM = (40, 40)
    STAR_LARGE = (56, 56)
    LEVEL_ICON = (64, 64)
    LEVEL_ICON_SMALL = (36, 36)
    ROCKET_CHOICE = (72, 72)
    ROCKET_HEADER = (40, 40)
    ROCKET_PROGRESS = (36, 36)


#This class is for the colours used across the game
#Every screen shows its buttons and text inside a solid panel on top of the space background, rather than right on top of the image itself, because plain Tkinter widgets cannot be see through, and text placed straight over a busy background can be hard to read
class ThemeColors:
    PANEL_BACKGROUND = "#160f2b"      #This is a deep space navy/purple
    PANEL_TEXT = "#f5f0ff"            #This is a near white colour, easy to read on the panel
    ACCENT_GOLD = "#ffcf4d"           #This matches the star and asteroid icon colours
    BUTTON_BACKGROUND = "#2b1f4d"
    BUTTON_TEXT = "#f5f0ff"
    LOCKED_BUTTON_TEXT = "#8a80a8"
    BAR_SEGMENT_FILLED = "#ffcf4d"    #This is the same gold as the accent colour
    BAR_SEGMENT_EMPTY = "#3a2f5c"     #This is a darker, muted panel shade


#This class is for the rocket progress bar shown during gameplay
class ProgressBarConstants:
    SEGMENT_COUNT = 8 #This matches GameplayConstants.PASS_MARK, so the bar fills up exactly when the student reaches the score needed to pass
    SEGMENT_WIDTH = 22
    SEGMENT_HEIGHT = 28
    SEGMENT_GAP = 4


#This class is for one rocket the student can choose, this is just cosmetic and does not change how hard the game is
class RocketOption:

    def __init__(self, rocket_id, filename, display_name): #This function sets up one rocket option
        self.rocket_id = rocket_id
        self.filename = filename
        self.display_name = display_name


#This is the list of every rocket the student can pick from on the Choose My Rocket screen
ROCKET_OPTIONS = [
    RocketOption("pink", "rocket_pink.png", "Star Streaker"),
    RocketOption("red", "rocket_red.png", "Comet Cruiser"),
    RocketOption("purple", "rocket_purple.png", "Galaxy Glider"),
]

DEFAULT_ROCKET_ID = ROCKET_OPTIONS[0].rocket_id #This is whichever rocket is picked by default before the student chooses one themselves


def get_rocket_option(rocket_id): #This function finds the RocketOption matching the given id
    for rocket_option in ROCKET_OPTIONS: #This command applies for each rocket option in the list
        if rocket_option.rocket_id == rocket_id: #This if statement checks if this is the one being searched for
            return rocket_option
    return ROCKET_OPTIONS[0] #This falls back to the first rocket if nothing matched, for example if an old save file points at a rocket that has since been removed
