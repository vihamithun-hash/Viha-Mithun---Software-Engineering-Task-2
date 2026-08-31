#This file defines the Leaderboard class, which keeps the best score each student got on each level

#Only the top MAX_ENTRIES scores are kept, once a lower score gets pushed off the list it's gone completely
#Each student only shows up once per level, so a new attempt only replaces the leaderboard entry if it beats that same student's previous best on that level, it doesn't just add another row every time

class Leaderboard: #This class keeps each student's best score per level, across all the levels
    MAX_ENTRIES = 5 #This is the maximum number of entries the leaderboard will ever keep at once

#These default entries allow the game's leaderboard to be more realistic by having entries before the student has played to make it seem like the game has been played/is currently being played by other people
    DEFAULT_ENTRIES = [
        {"name": "Player 1", "score": 8, "level_name": "Addition Asteroid"},
        {"name": "Player 2", "score": 8, "level_name": "Minus Moon"},
        {"name": "Player 3", "score": 8, "level_name": "Cosmic Challenge"},
    ]

    def __init__(self, entries=None): #This function sets up the Leaderboard when it gets created
        #This lets a saved leaderboard get loaded back in from a file, if there isn't one yet it just starts with the default entries
        if entries is not None:
            self.entries = entries
        else:
            self.entries = [dict(entry) for entry in Leaderboard.DEFAULT_ENTRIES]

    def add_entry(self, name, score, level_name): #This function records a new attempt onto the leaderboard
        existing_entry = next( #This searches through the current entries to see if this student already has one for this level
            (entry for entry in self.entries
             if entry["name"] == name and entry["level_name"] == level_name),
            None, #This is what gets returned if no matching entry was found
        )

        if existing_entry is not None: #This only applies if the student already had an entry for this level
            if score > existing_entry["score"]: #This only applies if the new score is actually higher than what they already had
                existing_entry["score"] = score #This replaces their old score with the new higher one
            #If the new score isn't higher, nothing happens and their old entry stays the same
        else: #This only applies if the student didn't have an entry for this level yet
            self.entries.append({"name": name, "score": score, "level_name": level_name}) #This adds a brand new entry for them

        self.entries.sort(key=lambda entry: entry["score"], reverse=True) #This sorts all the entries from highest score to lowest
        self.entries = self.entries[:self.MAX_ENTRIES] #This cuts the list down to only keep the top MAX_ENTRIES scores

        return any( #This checks whether this exact attempt is still showing on the leaderboard after the sorting and cutting above
            entry["name"] == name and entry["level_name"] == level_name and entry["score"] == score
            for entry in self.entries
        )

    def get_entries(self): #This function just returns the current leaderboard entries
        return self.entries #This returns the list, already sorted with the highest score first
