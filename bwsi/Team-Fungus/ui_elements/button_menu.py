import tkinter as tk
import os
from PIL import ImageTk, Image
from gameplay.enums import ActionCost
from ui_elements.game_viewer import GameViewer

def skip(): print("Skip")
def squish(): print("Squish")
def save(): print("Save")
def scram(): print("Scram")
def help_fn(): print("Help")
def reset(): print("Reset")

class ButtonMenu(object):
    def __init__(self, root, items, viewer, scorekeeper):
        self.scorekeeper = scorekeeper
        # Logo
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'graphics', 'logo.png')
        logo_img = ImageTk.PhotoImage(Image.open(path).resize((240, 40), Image.LANCZOS))
        self.logo_label = tk.Label(root, image=logo_img, bg="white", width=260, height=60, bd=0)
        self.logo_label.image = logo_img
        self.logo_label.place(x=70, y=70)
        
        # Create buttons
        self.buttons = create_buttons(root, items)
        create_menu(root, self.buttons)

        self.score_label = tk.Label(root, text="Points: 0", font=("Courier", 20), bg="lightblue", fg="darkblue", width=10, height=1)
        self.score_label.place(x=805, y=115)


    def disable_buttons(self, remaining_time, remaining_humanoids, at_capacity, end_round = False):
        for button in self.buttons:
            button.config(state="normal")
        self.buttons[-3].config(state="disabled")
        if remaining_humanoids == 0 or remaining_time <= 0:
            for btn in self.buttons:
                btn.config(state="disabled")
            self.buttons[-3].config(state="normal")
            self.buttons[-2].config(state="normal")
            self.buttons[-1].config(state="disabled")

        if (remaining_time - ActionCost.SKIP.value) < 0:
            self.buttons[1].config(state="disabled")
        if (remaining_time - ActionCost.SQUISH.value) < 0:
            self.buttons[2].config(state="disabled")
        if (remaining_time - ActionCost.SAVE.value) < 0:
            self.buttons[3].config(state="disabled")
        if (remaining_time - ActionCost.SCRAM.value) < 0:
            self.buttons[4].config(state="disabled")
        if (remaining_time - ActionCost.WIPE.value) < 0:
            self.buttons[0].config(state="disabled")
        if at_capacity:
            self.buttons[3].config(state="disabled")
        if end_round:
            self.buttons[0].config(state="disabled")
            self.buttons[1].config(state="disabled")
            self.buttons[2].config(state="disabled")
            self.buttons[3].config(state="disabled")
            self.buttons[4].config(state="disabled")
            self.buttons[-1].config(state="disabled")
            self.buttons[-3].config(state="normal")

    def update_score(self, score):
        self.score_label.config(text=f"Points: {score}")


from tkinter import ttk

def create_buttons(canvas, items):
    buttons = []
    for text, action in items:
        width = 13
        font = ("Courier", 13, "")  # You can adjust size/style here

        if text == "Wipe Windshield":
            width = 16
        elif text in ["Instructions", "Next Round"]:
            width = 9
        elif text in ["Skip -15min", "Squish -5min", "Save -30min", "Scram -2hrs"]:
            width = 9

        bg = "SystemButtonFace"
        fg = "black"

        if text == "Wipe Windshield":
            bg = "light blue"
        elif text in ["Instructions", "Next Round"]:
            bg = "light blue"
        elif text in ["Skip -15min", "Squish -5min", "Save -30min", "Scram -2hrs", "End Round"]:
            bg = "light goldenrod"

        btn = tk.Button(canvas,
                        text=text,
                        width=width,
                        height=3,
                        command=action,
                        bg=bg,
                        fg=fg,
                        font=font,
                        highlightbackground=bg)
        if text == "Next Round":
            btn.config(state="disabled")

        buttons.append(btn)
    return buttons



def create_menu(root, buttons):
    root.update()

    # Define button groups
    left = [buttons[0]]
    center = buttons[1:5]
    right = buttons[5:]

    spacing = 10
    group_gap = 80  # extra space between groups

    total_width = (
        sum(btn.winfo_reqwidth() for btn in left + center + right)
        + spacing * (len(buttons) - 1)
        + group_gap * 2  # one gap between left-center and center-right
    )

    window_width = root.winfo_width()
    x = 50
    y = root.winfo_height() - 120  # 100 px from bottom

    # Place left group
    for btn in left:
        btn.place(x=x, y=y)
        x += btn.winfo_reqwidth() + spacing

    x += group_gap + 70  # space before center group

    # Place center group
    for btn in center:
        btn.place(x=x-20, y=y)
        x += btn.winfo_reqwidth() + spacing

    x += group_gap - 70 # space before right group

    # Place right group
    for btn in right:
        btn.place(x=x, y=y)
        x += btn.winfo_reqwidth() + spacing

