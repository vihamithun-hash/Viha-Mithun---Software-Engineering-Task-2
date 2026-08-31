#This file defines the Question class and its two subclasses, AdditionQuestion and SubtractionQuestion
#Question is the parent class, it stores the prompt, the correct answer, and the answer options, and can check a submitted answer against the correct one
#AdditionQuestion and SubtractionQuestion each work out their own kind of maths problem in their constructor, then pass it up to Question's constructor using super().__init__(...)
#Both subclasses also override get_topic() so it returns a different word depending on which one it actually is. This means other code can call question.get_topic() on any question without needing to check which type it is first, Python just runs the correct version automatically
#None of this file uses Tkinter, keeping the maths completely separate from the screens means the questions could be tested on their own without needing to touch the GUI at all

import random #This imports random so random numbers can be generated for the questions

def generate_distractors(correct_answer, count=3, min_value=0): #This function builds the wrong answers that get shown alongside the correct one
    distractors = set() #This creates an empty set to store the wrong answers, a set is used because it automatically ignores duplicates
    possible_offsets = [-3, -2, -1, 1, 2, 3] #This is the list of numbers that could be added or subtracted from the correct answer to make a wrong answer

    while len(distractors) < count: #This loop keeps running until there are enough wrong answers
        offset = random.choice(possible_offsets) #This picks a random offset from the list
        candidate_answer = correct_answer + offset #This works out what the wrong answer would actually be
        if candidate_answer >= min_value and candidate_answer != correct_answer: #This only applies if the wrong answer isn't negative and isn't accidentally the same as the correct answer
            distractors.add(candidate_answer) #This adds the wrong answer into the set

    return list(distractors) #This turns the set back into a list and returns it

class Question: #This is the parent class for every question type in the game
    def __init__(self, prompt, correct_answer, answer_options): #This function sets up a Question with all its info
        self.prompt = prompt #This is the actual question text shown on screen, like "What is 6 + 4?"
        self.correct_answer = correct_answer #This is the right answer to the question
        self.answer_options = answer_options #This is the list of four answers shown as buttons

    def check_answer(self, selected_answer): #This function checks if a submitted answer is correct
        return selected_answer == self.correct_answer #This returns True if the answer matches, otherwise False

    def get_topic(self): #This function returns a short label for what kind of question this is
        return "General" #This is just the generic label used by the base class, the subclasses below override this with the real answer

class AdditionQuestion(Question): #This class makes an addition question, like "What is 6 + 4?"
    def __init__(self, max_number=10): #This function generates a random addition question when it gets created
        first_number = random.randint(0, max_number) #This picks a random first number
        second_number = random.randint(0, max_number) #This picks a random second number
        correct_answer = first_number + second_number #This works out the correct answer by adding the two numbers

        prompt = f"What is {first_number} + {second_number}?" #This builds the question text
        distractors = generate_distractors(correct_answer) #This generates the three wrong answers
        answer_options = distractors + [correct_answer] #This combines the wrong answers and the correct answer into one list
        random.shuffle(answer_options) #This shuffles the list so the correct answer isn't always in the same spot

        super().__init__(prompt, correct_answer, answer_options) #This passes everything up to the parent Question class to actually store it

    def get_topic(self): #This overrides get_topic so it correctly says this is an addition question
        return "Addition"

class SubtractionQuestion(Question): #This class makes a subtraction question, like "What is 9 - 4?"
    def __init__(self, max_number=10): #This function generates a random subtraction question when it gets created
        first_number = random.randint(0, max_number) #This picks a random first number
        second_number = random.randint(0, first_number) #This picks a random second number that can never be bigger than the first number, so the answer never goes negative, which would just be confusing for a young kid
        correct_answer = first_number - second_number #This works out the correct answer by subtracting the two numbers

        prompt = f"What is {first_number} - {second_number}?" #This builds the question text
        distractors = generate_distractors(correct_answer) #This generates the three wrong answers
        answer_options = distractors + [correct_answer] #This combines the wrong answers and the correct answer into one list
        random.shuffle(answer_options) #This shuffles the list so the correct answer isn't always in the same spot

        super().__init__(prompt, correct_answer, answer_options) #This passes everything up to the parent Question class to actually store it

    def get_topic(self): #This overrides get_topic so it correctly says this is a subtraction question
        return "Subtraction"
