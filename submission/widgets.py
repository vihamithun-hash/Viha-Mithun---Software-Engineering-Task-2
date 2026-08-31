#This file has the ThemedButton class, a button that is actually built out of a Label instead of Tkinter's own Button class
#This is needed because tk.Button does not reliably show custom background or text colours on macOS, the native "Aqua" theme draws its own button on top of whatever colours are set, which is why every button in this program was showing no visible text at all until it was pressed or disabled. This is a real known limitation of Tk on macOS, not a mistake with the colours
#Labels do not get treated as native controls the same way, so they always show whatever colours they are given, on any operating system. ThemedButton is a Label made to act like a button, it responds to clicks, changes colour on hover, and can look locked, all handled manually in this file instead of relying on Tk's own button look
#Keeping this in one reusable class also means this hover and click logic only had to be written once, instead of being copied into every screen that needs a button

import tkinter as tk #This imports Tkinter

#This class is for a clickable, custom coloured button built out of a Label
class ThemedButton(tk.Frame):

    def __init__( #This function sets up a new ThemedButton with all its colours and behaviour
        self,
        parent,
        text="",
        command=None,
        image=None,
        compound="top",
        font=("Arial", 16),
        background_color="#2b1f4d",
        text_color="#f5f0ff",
        hover_background_color="#ffcf4d",
        hover_text_color="#1a1a1a",
        pressed_background_color="#1a1233",
        disabled_text_color="#8a80a8",
        is_enabled=True,
        anchor="center",
        padx=14,
        pady=8,
        fixed_width=None,
        fixed_height=None,
        cursor="hand2",
    ):
        super().__init__(parent, bg=background_color)

        self.command = command #This identifies which function runs when the button is clicked
        self.is_enabled = is_enabled #This identifies if the button can actually be clicked, or if it is locked
        self._background_color = background_color
        self._text_color = text_color
        self._hover_background_color = hover_background_color
        self._hover_text_color = hover_text_color
        self._pressed_background_color = pressed_background_color
        self._is_pressed = False #This keeps track of whether the mouse is currently held down on the button

        label_text_color = text_color if is_enabled else disabled_text_color #This picks a greyed out colour if the button is locked

        self.label = tk.Label( #This creates the actual Label that acts as the button
            self,
            text=text,
            image=image,
            compound=compound,
            font=font,
            bg=background_color,
            fg=label_text_color,
            anchor=anchor,
            padx=padx,
            pady=pady,
        )
        self.label.image = image #This keeps a reference to the image so Tkinter does not delete it off the screen, same reason as in assets.py
        self.label.pack(fill="both", expand=True)

        #fixed_width and fixed_height let a group of buttons all share the same size instead of each one just sizing itself to fit its own text
        #This used to squash any button that only set fixed_width down to 1 pixel tall, because the other dimension was not given so it defaulted to almost nothing. Fixed this by measuring the label's own natural size first with update_idletasks, then only overriding the dimension that was actually asked for, so the other one keeps its real size
        if fixed_width is not None or fixed_height is not None: #This if statement only runs if a fixed size was actually asked for
            self.update_idletasks()
            natural_width = self.winfo_reqwidth() #This works out how wide the label would naturally be
            natural_height = self.winfo_reqheight() #This works out how tall the label would naturally be
            self.config(
                width=fixed_width if fixed_width is not None else natural_width,
                height=fixed_height if fixed_height is not None else natural_height,
            )
            self.pack_propagate(False)

        if is_enabled: #This if statement only runs if the button is not locked
            for widget in (self, self.label): #This command applies for both the frame and the label inside it
                widget.bind("<Enter>", self._on_hover_enter) #This runs _on_hover_enter when the mouse moves onto the button
                widget.bind("<Leave>", self._on_hover_leave) #This runs _on_hover_leave when the mouse moves off the button
                widget.bind("<ButtonPress-1>", self._on_press) #This runs _on_press when the mouse is pressed down on the button
                widget.bind("<ButtonRelease-1>", self._on_release) #This runs _on_release when the mouse is let go
                widget.config(cursor=cursor)

    def _on_press(self, event): #This function shows the button looking pressed in as soon as the mouse goes down, this is just visual, the actual click only counts once the mouse is released
        self._is_pressed = True
        self.config(bg=self._pressed_background_color)
        self.label.config(bg=self._pressed_background_color)

    def _on_release(self, event): #This function runs when the mouse is released, and actually triggers the command if the click counts
        was_pressed = self._is_pressed
        self._is_pressed = False

        #This checks the mouse is still inside the button when released, not just that it was pressed on it at some point
        pointer_is_still_over_button = (
            0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height()
        )

        if pointer_is_still_over_button: #This if statement only runs if the mouse is still over the button
            self._on_hover_enter(event)
            if was_pressed and self.command is not None: #This if statement only runs the command if it was actually pressed here first, and a command was given
                self.command()
        else: #This runs instead if the mouse was dragged off the button before being released, which cancels the click, same as a normal button
            self._on_hover_leave(event)

    def _on_hover_enter(self, event): #This function changes the button's colour when the mouse moves over it
        if not self._is_pressed:
            self.config(bg=self._hover_background_color)
            self.label.config(bg=self._hover_background_color, fg=self._hover_text_color)

    def _on_hover_leave(self, event): #This function changes the button back to normal when the mouse moves away
        self._is_pressed = False
        self.config(bg=self._background_color)
        self.label.config(bg=self._background_color, fg=self._text_color)

    def set_text(self, new_text): #This function changes the button's text without rebuilding the whole widget
        self.label.config(text=new_text)

    def set_command(self, new_command): #This function changes what runs when the button gets clicked
        self.command = new_command
