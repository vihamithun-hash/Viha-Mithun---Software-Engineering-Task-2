#This file defines the Level class, which stores the info for one planet mission, and LEVELS, the list of every level in the game

from constants import ImagePaths #This imports ImagePaths from constants.py, which stores the filenames for all the images

#Levels unlock in the order they are listed in LEVELS below
#Addition and subtraction need different number caps because of how they work. AdditionQuestion picks two random numbers up to the cap and adds them together, so a cap of 10 actually lets answers go up to 20
#Subtraction never goes higher than its own cap because the second number can't be bigger than the first, so a cap of 10 just stays at 0-10
#This is why addition_max is 5 while subtraction_max is 10, so both operations end up with a similar 0-10 answer range and neither one is secretly harder

class Level: #This class just stores the info about one level, it doesn't do anything with it
    def __init__(self, level_id, display_name, topic, addition_max, subtraction_max, icon_filename): #This function sets up all the info for one level when it gets created
        self.level_id = level_id #This is the number used to identify this level, like 1, 2 or 3
        self.display_name = display_name #This is the name shown on screen, like "Addition Asteroid"
        self.topic = topic #This is which type of question this level uses, either "addition", "subtraction" or "mixed"
        self.addition_max = addition_max #This is the highest number allowed for addition questions on this level
        self.subtraction_max = subtraction_max #This is the highest number allowed for subtraction questions on this level
        self.icon_filename = icon_filename #This is which image file represents this level on the level select screen and results screen

    def __repr__(self): #This function only runs when the object gets printed, it's just for testing
        return f"Level({self.level_id}, {self.display_name!r}, topic={self.topic!r})" #This returns a readable text version of the level

LEVELS = [ #This is the list of every level in the game, in the order they unlock
    Level(level_id=1, display_name="Addition Asteroid", topic="addition",
          addition_max=5, subtraction_max=10, icon_filename=ImagePaths.ASTEROID_ICON), #This is level 1, addition only
    Level(level_id=2, display_name="Minus Moon", topic="subtraction",
          addition_max=5, subtraction_max=10, icon_filename=ImagePaths.MOON_ICON), #This is level 2, subtraction only
    Level(level_id=3, display_name="Cosmic Challenge", topic="mixed",
          addition_max=5, subtraction_max=10, icon_filename=ImagePaths.GALAXY_ICON), #This is level 3, a mix of both addition and subtraction
]
