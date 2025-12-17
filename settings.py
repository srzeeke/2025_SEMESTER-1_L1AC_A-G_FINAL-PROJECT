import tkinter as tk
from PIL import Image, ImageTk 
import sqlite3 
from tkinter import messagebox 


class Settings:
    BG = "#171717" # Background color constant

    def __init__(self, functions):
        self.functions = functions # Store reference to the main Wordle instance
        self.root = functions.root # Store reference to the main Tkinter window

        # Create the settings top-level window
        self.window = tk.Toplevel(self.root)
        self.window.title("Settings")
        self.window.wm_iconbitmap('images/icon.ico')
        self.window.focus_force() # Focus the settings window

        # Bind the close function to the window close protocol (e.g., clicking the 'X')
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        # Disable the main window while settings are open
        self.root.attributes('-disabled', True)

        # Calculate position to center the settings window over the main window
        x_co = int(self.functions.width / 2 - (400 / 2)) + self.functions.x_co
        # Increased Y offset and height (from 200 to 250) to accommodate the new button
        y_co = self.functions.y_co + int(self.functions.height / 2 - (250 / 2)) 

        # Set size and configuration
        self.window.geometry(f"400x250+{x_co}+{y_co}")
        self.window.config(background=self.BG)

        # Load and resize increase/decrease icons
        increase = Image.open("images/increase.png")
        increase = increase.resize((40, 40), Image.Resampling.LANCZOS)
        self.increase_img = ImageTk.PhotoImage(increase)

        decrease = Image.open("images/decrease.png")
        decrease = decrease.resize((40, 40), Image.Resampling.LANCZOS)
        self.decrease_img = ImageTk.PhotoImage(decrease)

        # Variables to hold the current settings values (loaded from DB)
        self.length = self.high_score_value = None

        # --- Word Length Setting UI ---
        length_frame = tk.Frame(self.window, background=self.BG)
        length_frame.pack(pady=10)

        # Label for 'Size'
        tk.Label(length_frame, text="Size", background=self.BG, font="cambria 15 bold", fg="#14f41f").grid(row=0,column=0, padx=12)

        # Decrease Length button
        decrease_len_btn = tk.Button(length_frame, image=self.decrease_img, 
                                        command=lambda: self.change_value(value="length",change="decrease"),
                                        background=self.BG,border=0,cursor="hand2")
        decrease_len_btn.image = self.decrease_img
        decrease_len_btn.grid(row=0, column=1)
        decrease_len_btn.bind("<Enter>", self.on_hover)
        decrease_len_btn.bind("<Leave>", self.off_hover)

        # Label to display current word length
        self.word_length = tk.Label(length_frame, background=self.BG, font="cambria 15 bold", fg="white")
        self.word_length.grid(row=0,column=2,padx=15)

        # Increase Length button
        increase_len_btn = tk.Button(length_frame, image=self.increase_img, 
                                        command=lambda: self.change_value(value="length",change="increase"),
                                        background=self.BG,border=0,cursor="hand2")
        increase_len_btn.image = self.increase_img
        increase_len_btn.grid(row=0, column=3)
        increase_len_btn.bind("<Enter>", self.on_hover)
        increase_len_btn.bind("<Leave>", self.off_hover)

        # --- High Score Setting UI ---
        score_frame = tk.Frame(self.window, background=self.BG)
        score_frame.pack()

        # Label for 'Score'
        tk.Label(score_frame, text="Score", background=self.BG, font="cambria 15 bold", fg="#14f41f").grid(row=0,column=0,padx=10)

        # Decrease Score button
        decrease_score_btn = tk.Button(score_frame, image=self.decrease_img, 
                                        command=lambda: self.change_value(value="score",change="decrease"),
                                        background=self.BG,border=0,cursor="hand2")
        decrease_score_btn.image = self.decrease_img
        decrease_score_btn.grid(row=0, column=1)
        decrease_score_btn.bind("<Enter>", self.on_hover)
        decrease_score_btn.bind("<Leave>", self.off_hover)

        # Label to display current high score
        self.high_score = tk.Label(score_frame, background=self.BG, font="cambria 15 bold", fg="white")
        self.high_score.grid(row=0,column=2,padx=15)

        # Increase Score button
        increase_score_btn = tk.Button(score_frame, image=self.increase_img, 
                                        command=lambda: self.change_value(value="score",change="increase"),
                                        background=self.BG,border=0,cursor="hand2")
        increase_score_btn.image = self.increase_img
        increase_score_btn.grid(row=0, column=3)
        increase_score_btn.bind("<Enter>", self.on_hover)
        increase_score_btn.bind("<Leave>", self.off_hover)

        self.get_current_db() # Load current values from the database and display them

        # --- NEW: Suggest Word Button ---
        suggest_btn = tk.Button(self.window, text="Suggest New Word", 
                                command=self.functions.show_append_word_popup, # Calls the new method in the Wordle class
                                font="lucida 12 bold", bg="black", fg="#ff7700", cursor="hand2")
        suggest_btn.pack(pady=5)
        suggest_btn.bind("<Enter>", self.on_hover)
        suggest_btn.bind("<Leave>", self.off_hover)

        # 'Change' button to save settings
        self.change_word_length = tk.Button(self.window,text="Change",command=self.change_db,
                                            font="lucida 12 bold",bg="black",fg="sky blue",cursor="hand2")
        self.change_word_length.pack(pady=10)
        self.change_word_length.bind("<Enter>", self.on_hover)
        self.change_word_length.bind("<Leave>", self.off_hover)

    # Loads and displays the current word length and high score from the database
    def get_current_db(self):
        connection = sqlite3.connect("settings.db")
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM info")
        data = cursor.fetchall()

        # Set the internal variables and update the labels
        self.word_length["text"] = self.length = data[0][1] # Word Length
        self.high_score["text"] = self.high_score_value = data[0][2] # High Score

        connection.close()

    # Saves the modified settings (word length and high score) back to the database
    def change_db(self):
        connection = sqlite3.connect("settings.db")
        cursor = connection.cursor()

        # Update word length and high score in the database
        cursor.execute(f"UPDATE info SET word_length={self.length} WHERE id=0")
        cursor.execute(f"UPDATE info SET high_score={self.high_score_value} WHERE id=0")

        connection.commit()
        connection.close()

        # Update the main game logic with the new settings
        self.functions.get_from_db() # Re-load settings in main app
        self.functions.show_buttons() # Recreate the word grid buttons for the new length
        self.functions.reset(keypad=True) # Reset the game state (keep current score, but reset keypad colors)

        # Close the settings window and re-enable the main window
        self.root.attributes('-disabled', False)
        self.root.focus_force()
        self.window.destroy()

    # Handles the increase/decrease button clicks for word length and high score
    def change_value(self, value=None, change=None):
        if value == "length":
            if change == "decrease":
                # Decrease length if it's between 4 and 6 (inclusive)
                if 3 < self.length <= 6:
                    self.length -= 1

            elif change == "increase":
                # Increase length if it's between 3 and 5 (inclusive)
                if 3 <= self.length < 6:
                    self.length += 1

            self.word_length["text"] = self.length # Update the label
            
        if value == "score":
            if change == "increase":
                self.high_score_value += 1 # Increase score by 1

            elif change == "decrease":
                if self.high_score_value != 0:
                    self.high_score_value -= 1 # Decrease score by 1 (minimum 0)

            self.high_score["text"] = self.high_score_value # Update the label

    # Handles closing the settings window (e.g., clicking 'X' or protocol close)
    def close(self):
        self.window.destroy()
        self.root.focus_force()
        self.root.attributes('-disabled', False) # Re-enable the main window

    # Hover effect: changes background color to a darker grey
    def on_hover(self, e):
        widget = e.widget
        widget["background"] = "#383838"

    # Hover effect: changes background color back to the default BG
    def off_hover(self, e):
        widget = e.widget
        widget["background"] = self.BG