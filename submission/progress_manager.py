#This file defines the ProgressManager class, which only handles reading and writing the save file (progress.json)
#It doesn't touch Tkinter at all, its only job is turning the program's data into a file and back again using the json module
#This is what actually satisfies the requirement to store and load the student's progress using a file

import json #This imports the json module which is used to save and load data as a file
import os #This imports the os module which is used to check if the save file exists

from constants import FilePaths #This imports FilePaths from constants.py, which stores the location of the save file

class ProgressManager: #This class handles saving and loading the student's progress to and from a JSON file
    def save_progress(self, student_profile, level_manager, leaderboard, mission_statistics): #This function saves everything to the file
        progress_data = { #This puts all the important data into one dictionary so it can be saved
            "student_name": student_profile.student_name, #This saves the student's name
            "rocket_choice_id": student_profile.rocket_choice_id, #This saves which rocket they picked
            "unlocked_level_ids": sorted(level_manager.unlocked_level_ids), #This saves which levels are unlocked, sorted into order
            "leaderboard": leaderboard.get_entries(), #This saves the current leaderboard entries
            "mission_statistics": mission_statistics.to_dict(), #This saves all the mission statistics
        }
        with open(FilePaths.SAVE_FILE_PATH, "w") as save_file: #This opens the save file ready to write to it
            json.dump(progress_data, save_file, indent=2) #This actually writes progress_data into the file as JSON, indent=2 just makes it easier to read if opened manually

    def load_progress(self): #This function loads everything back from the file
        if not os.path.exists(FilePaths.SAVE_FILE_PATH): #This only applies if the save file doesn't exist yet
            return None #This returns None because there's nothing to load

        try: #This tries to open and read the save file
            with open(FilePaths.SAVE_FILE_PATH, "r") as save_file: #This opens the save file ready to read from it
                return json.load(save_file) #This reads the file and turns it back into a dictionary, then returns it
        except (json.JSONDecodeError, OSError): #This only applies if the file is broken or can't be read for some reason
            return None #This returns None instead of crashing the program, since the program gets tested on a different computer where the file could easily be missing or corrupted
