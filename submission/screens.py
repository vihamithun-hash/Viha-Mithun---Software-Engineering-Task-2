#This file defines every screen in the program as its own class
#All the screens share the same basic setup, like drawing the background image and having a way to add titles, buttons and images, this shared part only gets written once in the BaseScreen parent class
#Each actual screen then inherits from BaseScreen and only has to add what makes it different, this is inheritance
#Every screen overrides the same method, build_content(), but fills it in completely differently. Calling build_content() on any screen runs the right version for that screen automatically, this is polymorphism

#Every screen draws the space background image across the whole screen on a Canvas, then puts its buttons and text inside a solid panel on top of it. This is because plain Tkinter widgets can't be made see through, so text and buttons placed directly on top of a busy photo background would be hard to read. A solid panel keeps everything readable no matter what part of the background is behind it, while the space image still shows around the edges

import tkinter as tk #This imports Tkinter

from constants import (
    WindowConstants, ImagePaths, IconSize, ThemeColors, ROCKET_OPTIONS,
    GameplayConstants, ProgressBarConstants, get_rocket_option, DEFAULT_ROCKET_ID,
)
from level_session import LevelSession
from widgets import ThemedButton


#This class is the parent for every screen in the program
class BaseScreen(tk.Frame):

    def __init__(self, parent, controller): #This function sets up the shared parts every screen needs
        super().__init__(parent, width=WindowConstants.WIDTH, height=WindowConstants.HEIGHT)
        self.controller = controller #This is the main MathsQuestApp, screens use this to switch to other screens and to reach shared data like StudentProfile and AssetManager
        self.pack_propagate(False)

        #This canvas fills the entire screen. The space image gets drawn onto it first, then the content panel gets placed on top of it using create_window, which is the normal way to put regular widgets at an exact spot over canvas graphics
        self.background_canvas = tk.Canvas(
            self,
            width=WindowConstants.WIDTH,
            height=WindowConstants.HEIGHT,
            highlightthickness=0,
        )
        self.background_canvas.pack(fill="both", expand=True)

        background_image = self.controller.asset_manager.load_background_cropped_to_fill(
            ImagePaths.BACKGROUND, IconSize.BACKGROUND
        )
        self._background_image_ref = background_image #This keeps a reference to the image so it doesn't get deleted from the screen, some versions of Tkinter can still delete an image if only the canvas item is holding onto it
        self.background_canvas.create_image(0, 0, anchor="nw", image=background_image)

        self.content_area = tk.Frame(
            self.background_canvas,
            bg=ThemeColors.PANEL_BACKGROUND,
            padx=32,
            pady=24,
        )
        self.background_canvas.create_window(
            WindowConstants.WIDTH // 2,
            WindowConstants.HEIGHT // 2,
            window=self.content_area,
            anchor="center",
        )

        self.build_content() #This calls whichever version of build_content belongs to the actual screen being made

    def build_content(self): #This function is meant to be overridden by every child screen, it's left empty here just so BaseScreen doesn't break if it were ever tested on its own
        pass

    def add_title(self, text, size=22): #This function adds a heading label to the screen
        title_label = tk.Label(
            self.content_area,
            text=text,
            font=("Arial", size, "bold"),
            bg=ThemeColors.PANEL_BACKGROUND,
            fg=ThemeColors.ACCENT_GOLD,
        )
        title_label.pack(pady=(0, 16))
        return title_label

    def add_body_text(self, text, size=15, wraplength=560): #This function adds a paragraph of plain text to the screen
        body_label = tk.Label(
            self.content_area,
            text=text,
            font=("Arial", size),
            justify="left",
            wraplength=wraplength,
            bg=ThemeColors.PANEL_BACKGROUND,
            fg=ThemeColors.PANEL_TEXT,
        )
        body_label.pack(pady=(0, 12))
        return body_label

    def add_button(self, text, command, width=24): #This function adds a clickable button to the screen
        #ThemedButton is used here instead of tk.Button because plain Tkinter buttons don't reliably show custom colours on macOS
        button = ThemedButton(
            self.content_area,
            text=text,
            command=command,
            font=("Arial", 15),
            background_color=ThemeColors.BUTTON_BACKGROUND,
            text_color=ThemeColors.BUTTON_TEXT,
            hover_background_color=ThemeColors.ACCENT_GOLD,
            hover_text_color="#1a1a1a",
        )
        button.pack(pady=6, fill="x")
        return button

    def add_image(self, filename, size=None, parent=None, pack_options=None): #This function adds a plain image with no button behaviour to the screen, or to a different parent widget if one is given, used for rows like the hearts that sit side by side instead of stacked
        target_parent = parent if parent is not None else self.content_area
        image = self.controller.asset_manager.load_image(filename, size=size)
        image_label = tk.Label(target_parent, image=image, bg=ThemeColors.PANEL_BACKGROUND)
        image_label.image = image #This keeps a reference to the image for the same reason as in BaseScreen.__init__ above, otherwise Tkinter can silently delete an image nothing else refers to
        image_label.pack(**(pack_options if pack_options is not None else {"pady": (0, 12)}))
        return image_label


#This class is for the very first screen shown when the program opens, it only has the title and a Start button. Nothing else in the app ever navigates back to this screen once it's left
class TitleScreen(BaseScreen):

    def build_content(self):
        self.add_title("Milky Way Maths", size=28)
        self.add_button("Play", command=self._go_to_name_entry, width=26)

    def _go_to_name_entry(self): #This function moves on to the Name Entry screen
        self.controller.show_screen("NameEntryScreen")


#This class is for the Main Menu screen, with Play, Load Mission, Choose My Rocket, My Stats, Leaderboard, How to Play and Exit
#By the time this screen is shown, the student's name has already been entered, since Name Entry always happens before the Menu is reached for the first time, so Play never needs to ask for the name again
class MainMenuScreen(BaseScreen):

    def build_content(self):
        self.add_title("Main Menu")

        chosen_rocket = get_rocket_option(self.controller.student_profile.rocket_choice_id) #This finds whichever rocket the student currently has picked
        self.add_image( #This shows that rocket at the top of the menu, so the choice actually feels like it means something instead of being picked once and never shown again
            chosen_rocket.filename, size=IconSize.ROCKET_HEADER,
            pack_options={"pady": (0, 12)},
        )

        self.add_button("Start Mission", command=self._play)
        self.add_button("Continue Mission", command=self._load_mission)
        self.add_button("Choose My Rocket", command=self._choose_rocket)
        self.add_button("My Stats", command=self._show_statistics)
        self.add_button("Leaderboard", command=self._show_leaderboard)
        self.add_button("How to Play", command=self._show_how_to_play)
        self.add_button("Exit", command=self.controller.quit_program)

    def _play(self): #This function moves on to the Level Select screen
        self.controller.show_screen("LevelSelectScreen")

    def _choose_rocket(self): #This function moves on to the Choose My Rocket screen
        self.controller.show_screen("ChooseRocketScreen")

    def _show_statistics(self): #This function moves on to the Statistics screen
        self.controller.show_screen("StatisticsScreen")

    def _show_leaderboard(self): #This function moves on to the Leaderboard screen
        self.controller.show_screen("LeaderboardScreen")

    def _load_mission(self): #This function actually does the work of loading the save file
        #This has to happen here, in a button click, and not inside LoadMissionScreen's build_content(). Every screen gets built once automatically the moment the app starts, so if the loading happened inside build_content instead, it would run the second the program opens, before the player has even seen the title screen, and would overwrite a fresh session with old saved data without anyone asking for it
        loaded_data = self.controller.load_progress() #This tries to read the save file
        if loaded_data is not None: #This only applies if a save file was actually found
            self.controller.apply_loaded_personal_progress(loaded_data) #This restores the student's name, rocket and unlocked levels from the file
            self.controller.last_load_succeeded = True #This lets LoadMissionScreen know the load worked
        else: #This only applies if there was no save file to load
            self.controller.last_load_succeeded = False #This lets LoadMissionScreen know there was nothing to load
        self.controller.show_screen("LoadMissionScreen")

    def _show_how_to_play(self): #This function moves on to the How to Play screen
        self.controller.show_screen("HowToPlayScreen")


#This class is for the How to Play screen, it just shows the instructions
class HowToPlayScreen(BaseScreen):

    def build_content(self):
        self.add_title("How to Play")
        instructions = (
            "1. Choose a mission and blast off into space!\n\n"
            "2. Answer 10 questions by picking the right answer from 4 options.\n\n"
            "3. Get it right and earn a shining star!\n\n"
            "4. Get it wrong and you'll lose a heart; you start with 3!\n\n"
            "5. Score 8 out of 10 or higher to complete your mission and unlock the next level!\n\n"
            "6. Try your hardest and you might blast onto the leaderboard!"
        )
        self.add_body_text(instructions)
        self.add_button("Back to Menu", command=self._go_back)

    def _go_back(self): #This function goes back to the Main Menu
        self.controller.show_screen("MainMenuScreen")


#This class is for asking the student their name. This is the only place in the whole program that ever asks, it only shows up once between the title screen and the main menu, so it only gets seen once per program launch, not every time a new mission starts
class NameEntryScreen(BaseScreen):

    def build_content(self):
        self.add_title("Who's Flying Today?", size=20)
        self.add_body_text("Type your name below:")

        self.name_entry = tk.Entry(
            self.content_area,
            font=("Arial", 15),
            justify="center",
            width=20,
        )
        self.name_entry.pack(pady=(0, 12))
        self.name_entry.focus_set() #This puts the cursor straight into the text box so the student can start typing right away
        self.name_entry.bind("<Return>", lambda event: self._continue_to_menu()) #This lets pressing Enter submit the name, same as clicking Continue, so the student doesn't need to reach for the mouse

        self.add_button("Continue", command=self._continue_to_menu)

    def _continue_to_menu(self): #This function runs once the student is ready to move on
        typed_name = self.name_entry.get().strip() #This gets the text out of the entry box and removes any extra spaces
        student_name = typed_name if typed_name else "Astronaut" #This falls back to "Astronaut" if the box was left blank, instead of letting an empty name cause confusing screens later

        #Typing a name here always means starting fresh, as opposed to clicking Load Mission, which means resuming a save file. Without this reset, mission_statistics, unlocked_level_ids, and rocket_choice_id would still be holding onto whatever the previous player left behind, since those are shared objects that only get updated, never recreated, when the app is running
        self.controller.mission_statistics.reset() #This wipes every level's stats back to zero for the new player
        self.controller.level_manager.reset() #This locks every level except the first one again for the new player
        self.controller.student_profile.set_rocket_choice(DEFAULT_ROCKET_ID) #This resets the rocket choice back to the default for the new player

        self.controller.student_profile.set_name(student_name) #This saves the name onto the shared StudentProfile
        #New students pick their rocket straight after typing their name, before they've even seen the Main Menu, they can still change it later from the Main Menu itself
        self.controller.show_screen("ChooseRocketScreen")


#This class is for the Level Select screen, it shows every level as its own button, marked as locked or unlocked depending on the shared LevelManager. Clicking an unlocked level starts it, locked levels are shown but can't be clicked, so the student can see what's still ahead without being able to skip to it early
class LevelSelectScreen(BaseScreen):

    def build_content(self):
        self.add_title("Choose Your Mission", size=22)

        #All three level buttons get sized to whichever label is widest, "Cosmic Challenge (Locked)". This gets measured properly using the font's own metrics instead of guessing a pixel number, and every level's locked length is checked too, not just its unlocked length, so the buttons don't change size later on as more levels get unlocked
        button_font = ("Arial", 15)
        shared_button_width = self._measure_widest_level_button_width(button_font)

        for level in self.controller.level_manager.levels: #This loop applies for each level in the game
            self._add_level_button(level, shared_button_width, button_font)

        self.add_button("Back to Menu", command=self._go_back)

    def _measure_widest_level_button_width(self, button_font): #This function works out how wide the widest possible level button needs to be
        import tkinter.font as tkfont
        measuring_font = tkfont.Font(family=button_font[0], size=button_font[1])

        widest_text_width = max( #This checks every level's locked label and finds the widest one
            measuring_font.measure(f"{level.display_name} (Locked)")
            for level in self.controller.level_manager.levels
        )
        horizontal_padding = 14 * 2
        icon_to_text_gap = 10
        return widest_text_width + IconSize.LEVEL_ICON[0] + icon_to_text_gap + horizontal_padding

    def _add_level_button(self, level, shared_button_width, button_font): #This function builds one level's button
        is_unlocked = self.controller.level_manager.is_unlocked(level.level_id) #This checks if this level is currently unlocked
        button_label = level.display_name if is_unlocked else f"{level.display_name} (Locked)" #This adds "(Locked)" onto the label if the level isn't unlocked yet

        level_icon = self.controller.asset_manager.load_image(
            level.icon_filename, size=IconSize.LEVEL_ICON
        )

        command = (lambda level=level: self._start_level(level)) if is_unlocked else None #This freezes this particular level for this particular button, without it every level button would end up starting whichever level happened to be last in the list

        level_button = ThemedButton(
            self.content_area,
            text=button_label,
            image=level_icon,
            compound="left",
            command=command,
            font=button_font,
            is_enabled=is_unlocked,
            background_color=ThemeColors.BUTTON_BACKGROUND,
            text_color=ThemeColors.BUTTON_TEXT,
            disabled_text_color=ThemeColors.LOCKED_BUTTON_TEXT,
            hover_background_color=ThemeColors.ACCENT_GOLD,
            hover_text_color="#1a1a1a",
            anchor="w",
            padx=14,
            pady=8,
            fixed_width=shared_button_width,
        )
        level_button.pack(pady=6)

    def _start_level(self, level): #This function starts the chosen level
        self.controller.selected_level_id = level.level_id #This tells the controller which level was picked
        self.controller.show_screen("GameplayScreen")

    def _go_back(self): #This function goes back to the Main Menu
        self.controller.show_screen("MainMenuScreen")


#This class is for the actual question answering screen. It shows which mission is being played, hearts, score and the current question number, then four multiple choice answer buttons
#It uses a LevelSession object to work out whether an answer is correct and when the round has ended, this screen only ever shows information and reacts to clicks, it never decides the actual gameplay rules itself
#This class is for the actual question answering screen. It shows which mission is being played, hearts, score and the current question number, then four multiple choice answer buttons
#It uses a LevelSession object to work out whether an answer is correct and when the round has ended, this screen only ever shows information and reacts to clicks, it never decides the actual gameplay rules itself
class GameplayScreen(BaseScreen):

    def build_content(self):
        self.level = self.controller.level_manager.get_level_by_id(
            self.controller.selected_level_id
        )

        #selected_level_id is still None the very first time every screen gets built at startup, before any level has actually been chosen yet, this stops that from crashing the program. In normal play this screen always gets rebuilt with a real level chosen right before it's shown from LevelSelectScreen
        if self.level is None: #This only applies if no level has actually been picked yet
            self.add_title("No Mission Selected", size=20)
            self.add_body_text("Choose a mission from the Level Select screen first.")
            self.add_button("Back to Level Select", command=self._go_to_level_select)
            return

        self.session = LevelSession( #This creates a brand new LevelSession for this attempt, using the topic and number caps from the chosen level
            topic=self.level.topic,
            addition_max=self.level.addition_max,
            subtraction_max=self.level.subtraction_max,
        )

        self.add_title(self.level.display_name, size=20)

        status_row = tk.Frame(self.content_area, bg=ThemeColors.PANEL_BACKGROUND) #This row holds the hearts, score and question counter side by side
        status_row.pack(pady=(0, 10))

        self.hearts_row = tk.Frame(status_row, bg=ThemeColors.PANEL_BACKGROUND) #This is its own separate frame just for the hearts, kept apart from the score and question labels so it can be cleared and redrawn on its own every time a heart is lost, see _update_hearts_display below
        self.hearts_row.pack(side="left", padx=10)

        self.score_label = tk.Label(
            status_row, font=("Arial", 15),
            bg=ThemeColors.PANEL_BACKGROUND, fg=ThemeColors.PANEL_TEXT,
        )
        self.score_label.pack(side="left", padx=10)

        self.question_counter_label = tk.Label(
            status_row, font=("Arial", 15),
            bg=ThemeColors.PANEL_BACKGROUND, fg=ThemeColors.PANEL_TEXT,
        )
        self.question_counter_label.pack(side="left", padx=10)

        #This is the rocket progress bar, the student's chosen rocket on the left, this level's icon on the right, and eight segments in between, one fills in per correct answer
        #Eight segments matches GameplayConstants.PASS_MARK on purpose, so a completely full bar always means the level has actually been passed, not just "nearly there"
        progress_bar_row = tk.Frame(self.content_area, bg=ThemeColors.PANEL_BACKGROUND)
        progress_bar_row.pack(pady=(0, 4))

        chosen_rocket = get_rocket_option(self.controller.student_profile.rocket_choice_id)
        self.add_image(
            chosen_rocket.filename, size=IconSize.ROCKET_PROGRESS, parent=progress_bar_row,
            pack_options={"side": "left", "padx": (0, 8)},
        )

        self.progress_bar_segments = [] #This list stores every segment frame so _update_progress_bar can colour them in one at a time later
        for _ in range(ProgressBarConstants.SEGMENT_COUNT): #This loop runs once for each segment that needs to be created
            segment = tk.Frame(
                progress_bar_row,
                width=ProgressBarConstants.SEGMENT_WIDTH,
                height=ProgressBarConstants.SEGMENT_HEIGHT,
                bg=ThemeColors.BAR_SEGMENT_EMPTY,
            )
            segment.pack_propagate(False) #This stops the segment from shrinking down to nothing, since it has nothing inside it
            segment.pack(side="left", padx=ProgressBarConstants.SEGMENT_GAP // 2)
            self.progress_bar_segments.append(segment)

        self.add_image(
            self.level.icon_filename, size=IconSize.LEVEL_ICON_SMALL, parent=progress_bar_row,
            pack_options={"side": "left", "padx": (8, 0)},
        )

        self.progress_message_label = tk.Label( #This label shows "Amazing!" at 9/10 or "Perfect Mission" at 10/10, it gets updated live as questions are answered, see _update_progress_bar below
            self.content_area,
            text="",
            font=("Arial", 13, "bold"),
            bg=ThemeColors.PANEL_BACKGROUND,
            fg=ThemeColors.ACCENT_GOLD,
        )
        self.progress_message_label.pack(pady=(0, 4))

        self.prompt_label = tk.Label(
            self.content_area, font=("Arial", 22, "bold"),
            bg=ThemeColors.PANEL_BACKGROUND, fg=ThemeColors.PANEL_TEXT,
        )
        self.prompt_label.pack(pady=20)

        #This creates four answer buttons arranged in a 2x2 grid. They start off blank and get their real text and command filled in every time a new question shows up, instead of destroying and rebuilding new buttons for every single question
        self.answer_buttons = []
        buttons_grid = tk.Frame(self.content_area, bg=ThemeColors.PANEL_BACKGROUND)
        buttons_grid.pack()
        for row_index in range(2): #This loop runs for each row in the 2x2 grid
            for column_index in range(2): #This loop runs for each column in that row
                answer_button = ThemedButton(
                    buttons_grid,
                    text="",
                    font=("Arial", 15),
                    background_color=ThemeColors.BUTTON_BACKGROUND,
                    text_color=ThemeColors.BUTTON_TEXT,
                    hover_background_color=ThemeColors.ACCENT_GOLD,
                    hover_text_color="#1a1a1a",
                    fixed_width=120,
                    fixed_height=60,
                )
                answer_button.grid(row=row_index, column=column_index, padx=10, pady=10)
                self.answer_buttons.append(answer_button)

        self._display_current_question() #This shows the very first question straight away

    def _go_to_level_select(self): #This function is used by the "no mission selected" fallback above to go back to Level Select
        self.controller.show_screen("LevelSelectScreen")

    def _update_hearts_display(self):
        #This redraws the row of heart icons to match hearts_remaining. Full hearts always get drawn first, then empty hearts fill up the rest, so the total number of icons shown always equals however many hearts the student started with
        for existing_heart_label in self.hearts_row.winfo_children(): #This loop deletes every heart icon currently shown, so they can be redrawn fresh
            existing_heart_label.destroy()

        total_hearts = GameplayConstants.STARTING_HEARTS
        hearts_remaining = self.session.hearts_remaining

        for heart_index in range(total_hearts): #This loop runs once for each heart slot
            is_full = heart_index < hearts_remaining #This works out if this particular heart slot should be full or empty
            heart_filename = ImagePaths.HEART_FULL if is_full else ImagePaths.HEART_EMPTY
            self.add_image(
                heart_filename, size=IconSize.HEART, parent=self.hearts_row,
                pack_options={"side": "left", "padx": 2},
            )

    def _update_progress_bar(self): #This function fills in the progress bar segments to match the current score, and updates the message underneath it
        #The score is capped at SEGMENT_COUNT here since a score above 8 doesn't need a ninth or tenth segment, the bar's job is just to show "passed" once it's full
        #The message shows "Amazing!" once the score reaches 9, and upgrades to "Perfect Mission" at a full 10, both of these are correct answer milestones beyond what's actually needed to just pass the level
        filled_segment_count = min(self.session.score, ProgressBarConstants.SEGMENT_COUNT)

        for segment_index, segment in enumerate(self.progress_bar_segments): #This loop applies for each segment, along with its position number
            is_filled = segment_index < filled_segment_count #This checks if this segment should be coloured in yet
            segment.config(
                bg=ThemeColors.BAR_SEGMENT_FILLED if is_filled else ThemeColors.BAR_SEGMENT_EMPTY
            )

        if self.session.score >= 10: #This only applies for a perfect score
            self.progress_message_label.config(text="Perfect Mission")
        elif self.session.score == 9: #This only applies for a score of exactly 9
            self.progress_message_label.config(text="Amazing!")
        else: #This only applies for anything under 9
            self.progress_message_label.config(text="")

    def _display_current_question(self): #This function updates every label and button on screen to match whatever the current question actually is
        current_question = self.session.get_current_question()

        self.prompt_label.config(text=current_question.prompt)
        self._update_hearts_display()
        self._update_progress_bar()
        self.score_label.config(text=f"Stars earned: {self.session.score}") #This says "Stars earned" instead of "Score" so it matches the language used everywhere else in the game, like the How to Play screen and the promo script, which both call a correct answer a star
        self.question_counter_label.config(
            text=f"Question {self.session.current_index + 1}/{len(self.session.questions)}"
        )

        for answer_button, answer_option in zip(self.answer_buttons, current_question.answer_options): #This loop pairs up each button with one of the four answer options
            answer_button.set_text(str(answer_option))
            answer_button.set_command(
                lambda option=answer_option: self._on_answer_selected(option) #This freezes this particular option for this particular button, otherwise every button would end up submitting whatever option happened to be last
            )

    def _on_answer_selected(self, selected_answer): #This function runs when the student clicks one of the answer buttons
        self.session.submit_answer(selected_answer) #This tells the LevelSession the answer that was picked
        self._update_progress_bar()

        if self.session.is_round_over(): #This only applies once every question has been answered or all the hearts are gone
            if self.session.score >= 9: #This only applies for a really good score
                self.after(1200, self._finish_round) #This waits 1200 milliseconds before moving on, so the student actually gets to see the "Amazing!" or "Perfect Mission" message before the screen changes to Results, 1200ms is long enough to read a short phrase but short enough that it doesn't feel like the game has frozen
            else: #This only applies for a normal score
                self._finish_round()
        else: #This only applies if the round isn't over yet
            self._display_current_question()

    def _finish_round(self): #This function wraps up the attempt once the round has actually ended
        passed = self.session.has_passed()
        made_leaderboard = False

        self.controller.mission_statistics.record_attempt( #This gets recorded for every finished attempt, whether it was a pass or fail, so the Statistics screen shows genuine total practice, not just the successful attempts
            level_id=self.level.level_id, score=self.session.score
        )

        if passed: #This only applies if the score was high enough to pass
            self.controller.level_manager.unlock_next_level(self.level.level_id)
            made_leaderboard = self.controller.leaderboard.add_entry(
                name=self.controller.student_profile.student_name,
                score=self.session.score,
                level_name=self.level.display_name,
            )

        self.controller.last_completed_session = self.session #This lets ResultsScreen read this session's info
        self.controller.last_completed_level = self.level #This lets ResultsScreen know which level this was
        self.controller.last_result_made_leaderboard = made_leaderboard #This lets ResultsScreen know whether to show the extra See Leaderboard button
        self.controller.save_progress() #This writes everything to the save file
        self.controller.show_screen("ResultsScreen")


#This class is for the screen shown after a level ends, whether the student passed or ran out of hearts. It reads the finished LevelSession and Level that GameplayScreen stored on the controller and shows a summary of how it went
class ResultsScreen(BaseScreen):

    def build_content(self):
        session = self.controller.last_completed_session
        level = self.controller.last_completed_level

        #last_completed_session is still None the very first time every screen gets built at startup, before any level has actually been played yet, this stops that from crashing the program. In normal play this screen always gets rebuilt with a real session in place right before it's shown
        if session is None: #This only applies if no level has actually been played yet
            self.add_title("No Results Yet", size=22)
            self.add_body_text("Play a level to see your results here.")
            self.add_button("Back to Menu", command=self._go_back)
            return

        if session.has_passed(): #This only applies if the score was high enough to pass the level
            self.add_title("Mission Complete!", size=26)
            self._add_star_row(session.score)
        else: #This only applies if the level was failed
            self.add_title("Mission Needs a Recharge", size=22)

        summary_lines = [
            f"Mission: {level.display_name}",
            f"Stars earned: {session.score}/{len(session.questions)}", #This matches GameplayScreen's wording, changed from "Score" for the same reason
            f"Accuracy: {session.get_accuracy_percent()}%",
            f"Hearts left: {session.hearts_remaining}",
        ]

        if session.has_passed(): #This only applies once the level has actually been passed
            next_level = self.controller.level_manager.get_next_level(level.level_id)
            if next_level is not None: #This only applies if there's actually another level after this one
                summary_lines.append("")
                summary_lines.append(f"You unlocked {next_level.display_name}!") #This directly credits the student for unlocking it themselves, rather than the level unlocking itself passively
            else: #This only applies if this was the last level in the game
                summary_lines.append("All missions complete!")

        made_leaderboard = self.controller.last_result_made_leaderboard
        if made_leaderboard: #This only applies if this attempt actually made it onto the leaderboard
            summary_lines.append("")
            summary_lines.append("Congrats, you're on the leaderboard!")

        self.add_body_text("\n".join(summary_lines), size=15)

        if made_leaderboard: #This only shows the See Leaderboard button if it's actually relevant
            self.add_button("See Leaderboard", command=self._go_to_leaderboard)
        self.add_button("Choose a Mission", command=self._go_to_level_select) #This matches the "Choose Your Mission" title of the screen this leads to, changed from "Level Select" since the rest of the game always says "mission", not "level"
        self.add_button("Back to Menu", command=self._go_back)

    def _add_star_row(self, score): #This function shows a row of stars, one extra star for every correct answer beyond the pass mark, capped at three so the row doesn't just keep growing
        star_count = min(1 + max(0, score - GameplayConstants.PASS_MARK), 3)
        star_row = tk.Frame(self.content_area, bg=ThemeColors.PANEL_BACKGROUND)
        star_row.pack(pady=(0, 12))
        for _ in range(star_count): #This loop runs once for each star that needs to be shown
            self.add_image(
                ImagePaths.STAR, size=IconSize.STAR_LARGE, parent=star_row,
                pack_options={"side": "left", "padx": 4},
            )

    def _go_to_leaderboard(self): #This function moves on to the Leaderboard screen
        self.controller.show_screen("LeaderboardScreen")

    def _go_to_level_select(self): #This function moves back to Level Select
        self.controller.show_screen("LevelSelectScreen")

    def _go_back(self): #This function goes back to the Main Menu
        self.controller.show_screen("MainMenuScreen")


#This class is for showing the top scoring attempts stored on the shared Leaderboard object. It gets rebuilt every time it's shown so it always reflects whatever the most recent scores actually are
class LeaderboardScreen(BaseScreen):

    def build_content(self):
        self.add_title("Hall of Fame", size=24)

        entries = self.controller.leaderboard.get_entries()
        if not entries: #This only applies if nobody has scored high enough to be on the leaderboard yet
            self.add_body_text("No scores yet - be the first on the leaderboard!")
        else: #This only applies if there are actually entries to show
            entry_lines = []
            for rank, entry in enumerate(entries, start=1): #This loop applies for each entry, along with its position on the leaderboard starting at 1
                entry_lines.append(
                    f"{rank}. {entry['name']} - {entry['level_name']} - {entry['score']}/10"
                )
            self.add_body_text("\n".join(entry_lines), size=15)

        self.add_button("Choose a Mission", command=self._go_to_level_select) #This matches the "Choose Your Mission" title of the screen this leads to, changed from "Level Select" since the rest of the game always says "mission", not "level"
        self.add_button("Back to Menu", command=self._go_back)

    def _go_to_level_select(self): #This function moves on to Level Select
        self.controller.show_screen("LevelSelectScreen")

    def _go_back(self): #This function goes back to the Main Menu
        self.controller.show_screen("MainMenuScreen")


#This class shows the result of a Load Mission attempt. The actual file reading and restoring happens in MainMenuScreen's _load_mission button handler, not here, this screen only reads the result of that (self.controller.last_load_succeeded) and shows the right message
#Keeping this screen free of side effects means it's safe for it to be built automatically at startup like every other screen, without accidentally loading a file nobody asked for yet
class LoadMissionScreen(BaseScreen):

    def build_content(self):
        if self.controller.last_load_succeeded: #This only applies if a save file was actually found and loaded
            student_name = self.controller.student_profile.student_name
            self.add_title("Welcome Back!", size=24)
            self.add_body_text(f"The saved progress for {student_name} has been loaded.")
            self.add_button("Choose a Mission", command=self._go_to_level_select) #This matches the "Choose Your Mission" title of the screen this leads to, changed from "Level Select" since the rest of the game always says "mission", not "level"
            self.add_button("Back to Menu", command=self._go_back)
        else: #This only applies if there was no save file to load
            self.add_title("Load Mission", size=22)
            self.add_body_text(
                "No saved mission found yet.\nPlay a level from the menu to create one!"
            )
            self.add_button("Choose a Mission", command=self._go_to_level_select)
            self.add_button("Back to Menu", command=self._go_back)

    def _go_to_level_select(self): #This function moves on to Level Select
        self.controller.show_screen("LevelSelectScreen")

    def _go_back(self): #This function goes back to the Main Menu
        self.controller.show_screen("MainMenuScreen")


#This class lets the student pick which rocket represents them. This is entirely cosmetic, the choice gets stored on StudentProfile and saved to file, but it never changes how hard the questions are, the scoring, or the hearts
#This gets rebuilt every time it's shown so the currently selected rocket is always highlighted properly, even after loading a saved game that had a different rocket already picked
class ChooseRocketScreen(BaseScreen):

    def build_content(self):
        self.add_title("Choose My Rocket", size=22)
        self.add_body_text("Pick your favourite rocket (don't worry, you can change it later)!")

        rocket_row = tk.Frame(self.content_area, bg=ThemeColors.PANEL_BACKGROUND)
        rocket_row.pack(pady=10)

        current_choice_id = self.controller.student_profile.rocket_choice_id

        for rocket_option in ROCKET_OPTIONS: #This loop applies for each rocket that can be picked
            self._add_rocket_button(rocket_row, rocket_option, current_choice_id)

        self.add_button("Continue", command=self._continue)

    def _add_rocket_button(self, parent, rocket_option, current_choice_id): #This function builds one rocket's button, shown with a gold background if it's the one currently picked, so it's always obvious which rocket is selected
        rocket_image = self.controller.asset_manager.load_image(
            rocket_option.filename, size=IconSize.ROCKET_CHOICE
        )
        is_selected = rocket_option.rocket_id == current_choice_id

        rocket_button = ThemedButton(
            parent,
            image=rocket_image,
            text=rocket_option.display_name,
            compound="top",
            font=("Arial", 15),
            command=lambda rocket_option=rocket_option: self._choose_rocket(rocket_option), #This freezes this particular rocket for this particular button, the same trick used in LevelSelectScreen, without it every button would end up picking whichever rocket happened to be last in ROCKET_OPTIONS
            background_color=ThemeColors.ACCENT_GOLD if is_selected else ThemeColors.BUTTON_BACKGROUND,
            text_color="#1a1a1a" if is_selected else ThemeColors.BUTTON_TEXT,
            hover_background_color=ThemeColors.ACCENT_GOLD,
            hover_text_color="#1a1a1a",
            fixed_width=110,
        )
        rocket_button.pack(side="left", padx=8)

    def _choose_rocket(self, rocket_option): #This function runs when the student clicks a rocket to pick it
        self.controller.student_profile.set_rocket_choice(rocket_option.rocket_id)
        #This used to call self.controller.save_progress() right here, but that caused a real bug: picking a rocket is a mandatory step every single time a name is freshly typed in, including when a returning player is about to click Load Mission next. Since NameEntryScreen resets mission_statistics/unlocked_level_ids/rocket_choice back to fresh defaults the moment a name is typed, saving immediately after picking a rocket was writing those freshly-reset zeros straight to the save file, permanently overwriting the real saved progress before Load Mission ever got the chance to restore it. The rocket choice still gets saved correctly the next time a round actually finishes, since _finish_round already calls save_progress() itself
        self.controller.show_screen("ChooseRocketScreen") #This rebuilds the screen straight away so the gold highlight moves onto the new choice, without needing to leave and come back into the screen

    def _continue(self): #This function goes to the Main Menu
        self.controller.show_screen("MainMenuScreen")


#This class shows the student's performance history, total stars earned across every level ever played, and a breakdown per level of attempts and best score
#Everything shown here comes from the shared MissionStatistics object on the controller, this screen never works anything out or stores anything itself, it only displays what's already there
class StatisticsScreen(BaseScreen):

    def build_content(self):
        self.add_title("Mission Stats", size=24)

        statistics = self.controller.mission_statistics
        total_stars_row = tk.Frame(self.content_area, bg=ThemeColors.PANEL_BACKGROUND)
        total_stars_row.pack(pady=(0, 12))
        self.add_image(
            ImagePaths.STAR, size=IconSize.STAR_MEDIUM, parent=total_stars_row,
            pack_options={"side": "left", "padx": 4},
        )
        total_stars_label = tk.Label(
            total_stars_row,
            text=f"Total stars earned: {statistics.get_total_stars()}",
            font=("Arial", 15, "bold"),
            bg=ThemeColors.PANEL_BACKGROUND,
            fg=ThemeColors.ACCENT_GOLD,
        )
        total_stars_label.pack(side="left", padx=4)

        for level in self.controller.level_manager.levels: #This loop applies for each level in the game
            self._add_level_summary_row(level, statistics.get_stats_for_level(level.level_id))

        self.add_button("Back to Menu", command=self._go_back)

    def _add_level_summary_row(self, level, level_statistics): #This function adds one row summarising a single level's attempt history
        row = tk.Frame(self.content_area, bg=ThemeColors.PANEL_BACKGROUND)
        row.pack(pady=6, fill="x")

        level_icon = self.controller.asset_manager.load_image(level.icon_filename, size=(40, 40))
        icon_label = tk.Label(row, image=level_icon, bg=ThemeColors.PANEL_BACKGROUND)
        icon_label.image = level_icon #This keeps a reference to the image so Tkinter doesn't delete it
        icon_label.pack(side="left", padx=(0, 10))

        if level_statistics.attempts == 0: #This only applies if the level has never actually been played
            summary_text = f"{level.display_name}: not attempted yet"
        else: #This only applies if the level has been played at least once
            summary_text = (
                f"{level.display_name}: {level_statistics.attempts} attempt(s), "
                f"best score {level_statistics.best_score}/{GameplayConstants.QUESTIONS_PER_LEVEL}"
            )

        summary_label = tk.Label(
            row,
            text=summary_text,
            font=("Arial", 15),
            bg=ThemeColors.PANEL_BACKGROUND,
            fg=ThemeColors.PANEL_TEXT,
            anchor="w",
        )
        summary_label.pack(side="left")

    def _go_back(self): #This function goes back to the Main Menu
        self.controller.show_screen("MainMenuScreen")
