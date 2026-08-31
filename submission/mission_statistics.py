#This file defines LevelStatistics and MissionStatistics, which track how the student has done over time across every level and attempt
#This is different to what LevelSession or Leaderboard track. LevelSession only knows about the one attempt happening right now and forgets it once it's over
#Leaderboard only remembers the best ever scores, and only the top few, with no breakdown per level
#MissionStatistics keeps a running history for every level, how many times it's been attempted, the best score ever on it, and how many stars have been earned on it in total across every attempt, whether it was passed or not

class LevelStatistics: #This class tracks the attempt history for one single level
    def __init__(self, attempts=0, best_score=0, stars_earned=0): #This function sets the starting values when a new LevelStatistics is created
        self.attempts = attempts #This is how many times this level has been attempted
        self.best_score = best_score #This is the highest score ever achieved on this level
        self.stars_earned = stars_earned #This is the total correct answers ever given on this level, added up across every attempt, not just the best one

    def record_attempt(self, score): #This function updates the stats after one attempt is finished
        self.attempts += 1 #This adds 1 to the attempts count
        self.stars_earned += score #This adds this attempt's score onto the running total of stars earned
        if score > self.best_score: #This only applies if this attempt's score beats the current best score
            self.best_score = score #This updates the best score to the new higher one

    def to_dict(self): #This function turns this object into a plain dictionary so it can be saved as JSON
        return {
            "attempts": self.attempts,
            "best_score": self.best_score,
            "stars_earned": self.stars_earned,
        }

    @classmethod
    def from_dict(cls, data): #This function rebuilds a LevelStatistics object from a dictionary that was loaded out of JSON
        return cls(
            attempts=data.get("attempts", 0), #This gets the attempts value out of the dictionary, or 0 if it's missing
            best_score=data.get("best_score", 0), #This gets the best_score value out of the dictionary, or 0 if it's missing
            stars_earned=data.get("stars_earned", 0), #This gets the stars_earned value out of the dictionary, or 0 if it's missing
        )

class MissionStatistics: #This class tracks the attempt history across every level in the game
    def __init__(self, levels): #This function sets up a fresh LevelStatistics for every level when MissionStatistics is created
        self.level_stats = {level.level_id: LevelStatistics() for level in levels} #This creates a dictionary with one entry per level, so every level has stats starting at 0 even if it's never been attempted yet

    def record_attempt(self, level_id, score): #This function records one finished attempt against a level
        if level_id in self.level_stats: #This only applies if the level actually exists in the dictionary
            self.level_stats[level_id].record_attempt(score) #This tells that level's LevelStatistics to update itself with the new attempt

    def get_stats_for_level(self, level_id): #This function returns the LevelStatistics for one specific level
        return self.level_stats.get(level_id) #This looks the level up in the dictionary and returns it, or None if it doesn't exist

    def get_total_attempts(self): #This function adds up the total attempts across every level
        return sum(stats.attempts for stats in self.level_stats.values()) #This loops through every level's stats and adds up all the attempts

    def get_total_stars(self): #This function adds up the total stars earned across every level
        return sum(stats.stars_earned for stats in self.level_stats.values()) #This loops through every level's stats and adds up all the stars earned

    def to_dict(self): #This function turns every level's stats into one dictionary ready to be saved as JSON
        return {
            str(level_id): stats.to_dict() #JSON keys have to be strings, so level_id gets converted from a number into text here
            for level_id, stats in self.level_stats.items()
        }

    def load_from_dict(self, data): #This function restores previously saved stats from a dictionary that was loaded out of JSON
        for level_id_str, level_data in data.items(): #This loop applies for each level found in the saved data
            level_id = int(level_id_str) #This converts the level_id back from text into a number, since JSON only stores it as text
            if level_id in self.level_stats: #This only applies if this level still actually exists in the current version of the game, so an old save file with different levels can't break the current one
                self.level_stats[level_id] = LevelStatistics.from_dict(level_data) #This replaces the fresh empty stats with the loaded ones

    def reset(self): #This function wipes every level's stats back to zero, used when a brand new name is typed in on NameEntryScreen so the new player doesn't start out with the previous player's totals still attached
        for level_id in self.level_stats: #This loop applies for every level that already has an entry in this dictionary
            self.level_stats[level_id] = LevelStatistics() #This replaces that level's stats with a fresh, empty LevelStatistics, the same as what a brand new MissionStatistics starts with
