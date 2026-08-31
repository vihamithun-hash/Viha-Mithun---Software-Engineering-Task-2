#This file has the LevelSession class, which manages one playthrough of a level from start to finish
#There is no Tkinter code in this file at all, on purpose. GameplayScreen in screens.py handles showing things and responding to clicks, but it asks LevelSession for the actual answers, like "is this right" or "is the round over", instead of working it out itself

import random #This imports the random module, used for picking between addition and subtraction on mixed levels

from constants import GameplayConstants #This imports the settings like how many questions per level and how many hearts to start with
from question import AdditionQuestion, SubtractionQuestion #This imports the two question types


#This class is for managing everything about one playthrough of a level
class LevelSession:

    def __init__(self, topic, addition_max, subtraction_max, #This function sets up a new playthrough of a level
                 num_questions=GameplayConstants.QUESTIONS_PER_LEVEL,
                 starting_hearts=GameplayConstants.STARTING_HEARTS):
        self.topic = topic #This identifies the topic for this level, "addition", "subtraction" or "mixed"
        self.questions = self._build_question_list( #This builds the full list of questions ahead of time
            topic, addition_max, subtraction_max, num_questions
        )
        self.current_index = 0 #This keeps track of which question the student is up to
        self.score = 0 #This keeps track of how many correct answers so far
        self.questions_answered = 0 #This keeps track of how many questions have actually been answered
        self.hearts_remaining = starting_hearts #This keeps track of how many hearts are left

    def _build_question_list(self, topic, addition_max, subtraction_max, num_questions): #This function builds the whole list of questions for this level ahead of time
        question_list = []
        for _ in range(num_questions): #This command runs once for each question that needs to be created
            question_list.append(
                self._create_one_question(topic, addition_max, subtraction_max)
            )
        return question_list

    def _create_one_question(self, topic, addition_max, subtraction_max): #This function builds one question of the right type
        if topic == "addition": #This if statement runs when the topic is addition
            return AdditionQuestion(addition_max)
        elif topic == "subtraction": #This runs instead if the topic is subtraction
            return SubtractionQuestion(subtraction_max)
        elif topic == "mixed": #This runs instead if the topic is mixed
            question_class = random.choice([AdditionQuestion, SubtractionQuestion]) #This randomly picks whether this question will be addition or subtraction
            if question_class is AdditionQuestion: #This if statement checks which one got picked, so the right number cap gets used
                return AdditionQuestion(addition_max)
            else:
                return SubtractionQuestion(subtraction_max)
        else: #This only runs if the topic given does not match any of the above, which should not normally happen
            raise ValueError(f"Unknown question topic: {topic}")

    def get_current_question(self): #This function returns whichever question the student is meant to answer right now
        return self.questions[self.current_index]

    def submit_answer(self, selected_answer): #This function records an answer, updates score or hearts, then moves on to the next question
        current_question = self.get_current_question()
        is_correct = current_question.check_answer(selected_answer) #This identifies whether the answer given was correct

        self.questions_answered += 1 #This adds 1 to the count of questions answered
        if is_correct: #This if statement only runs if the answer was correct
            self.score += 1 #This adds 1 to the score
        else: #This runs instead if the answer was wrong
            self.hearts_remaining -= 1 #This takes away 1 heart

        self.current_index += 1 #This moves on to the next question
        return is_correct #This returns whether the answer was correct, in case the screen wants to show feedback

    def is_round_over(self): #This function checks if the round has finished
        ran_out_of_questions = self.current_index >= len(self.questions) #This checks if every question has been answered
        ran_out_of_hearts = self.hearts_remaining <= 0 #This checks if all the hearts are gone
        return ran_out_of_questions or ran_out_of_hearts #This returns True if either one of those has happened

    def has_passed(self): #This function checks if the score is high enough to pass the level
        return self.score >= GameplayConstants.PASS_MARK

    def get_accuracy_percent(self): #This function works out accuracy as a percentage
        #This divides by the full 10 questions rather than just however many were actually answered, so the percentage always matches the "Score: X/10" shown next to it, even if the round ended early from running out of hearts
        return round((self.score / len(self.questions)) * 100)
