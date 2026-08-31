#This file defines the LevelManager class, which keeps track of which levels are unlocked

class LevelManager: #This class keeps track of every level and which ones are currently unlocked
    def __init__(self, levels): #This function sets up the LevelManager when it gets created
        self.levels = levels #This stores the full list of levels that was passed in
        first_level = levels[0] #This identifies the first level in the list
        self.unlocked_level_ids = {first_level.level_id} #This starts the unlocked levels off with just the first level unlocked, everything else stays locked until it's earned

    def is_unlocked(self, level_id): #This function checks if a given level is unlocked
        return level_id in self.unlocked_level_ids #This returns True if the level_id is in the set of unlocked levels, otherwise False

    def get_level_by_id(self, level_id): #This function finds and returns the Level object that matches the given level_id
        for level in self.levels: #This loop applies for each level in the list of levels
            if level.level_id == level_id: #This only applies if the current level's id matches the one being searched for
                return level #This returns that level
        return None #This only applies if the loop finished without finding a match, so None is returned instead

    def get_next_level(self, current_level_id): #This function finds whichever level comes right after current_level_id
        for index, level in enumerate(self.levels): #This loop applies for each level in the list, and enumerate also gives the position number of each level
            if level.level_id == current_level_id: #This only applies once the current level in the loop matches current_level_id
                is_last_level = index + 1 >= len(self.levels) #This checks if the level found is the very last one in the list
                if is_last_level: #This only applies if there is no level after this one
                    return None #This returns None because there's nothing left to unlock
                return self.levels[index + 1] #This returns the level that comes straight after the one that was found
        return None #This only applies if current_level_id wasn't found in the list at all

    def unlock_next_level(self, current_level_id): #This function unlocks the level that comes after current_level_id
        next_level = self.get_next_level(current_level_id) #This finds whatever level comes next using the function above
        if next_level is not None: #This only applies if there actually was a next level to unlock
            self.unlocked_level_ids.add(next_level.level_id) #This adds that level's id into the set of unlocked levels

    def reset(self): #This function locks every level except the first one again, used when a brand new name is typed in on NameEntryScreen so the new player doesn't start out with levels the previous player had already unlocked
        first_level = self.levels[0] #This identifies the first level in the list, the same one __init__ uses
        self.unlocked_level_ids = {first_level.level_id} #This resets the unlocked levels back to just the first one
