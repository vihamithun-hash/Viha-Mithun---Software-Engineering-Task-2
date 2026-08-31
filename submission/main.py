#This is the file that starts the whole program running
#Everything else (constants.py, student_profile.py, screens.py, app.py, etc) is imported and used from here

from app import MathsQuestApp #This imports the MathsQuestApp class from app.py, which is the class that controls the whole window

if __name__ == "__main__": #This only applies if this file is being run directly (not imported into another file)
    app = MathsQuestApp() #This creates the app by calling the MathsQuestApp class
    app.mainloop() #This starts Tkinter's main loop so the window actually stays open and keeps listening for clicks
