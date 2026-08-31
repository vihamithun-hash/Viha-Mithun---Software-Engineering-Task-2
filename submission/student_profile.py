#This file defines the StudentProfile class, which stores the info about whoever is currently playing the game

from constants import DEFAULT_ROCKET_ID #This imports DEFAULT_ROCKET_ID from constants.py, which is the rocket picked by default before the player chooses one

class StudentProfile: #This class stores the student's name and which rocket they picked, instead of having these as separate loose variables everywhere
    def __init__(self, student_name="", rocket_choice_id=DEFAULT_ROCKET_ID): #This function runs automatically when a new StudentProfile is created, and sets the starting values
        self.student_name = student_name #This sets the student's name to whatever was given, or blank if nothing was given
        self.rocket_choice_id = rocket_choice_id #This sets which rocket the student has, this is only cosmetic and doesn't change the difficulty or scoring at all

    def set_name(self, new_name): #This function is for updating the student's name after the object has already been created
        self.student_name = new_name #This replaces the old name with the new one

    def set_rocket_choice(self, new_rocket_id): #This function is for updating which rocket the student picked
        self.rocket_choice_id = new_rocket_id #This replaces the old rocket choice with the new one

    def __repr__(self): #This function only runs when the object gets printed, it's just for testing so I can see what's actually stored inside it
        return f"StudentProfile(name={self.student_name!r}, rocket={self.rocket_choice_id!r})" #This returns a text version showing the name and rocket so it's readable when printed
