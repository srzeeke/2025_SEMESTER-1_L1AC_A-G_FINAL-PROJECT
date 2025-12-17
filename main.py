# Import necessary libraries
import tkinter as tk # Tkinter is the standard Python interface to the Tcl/Tk GUI toolkit
from PIL import Image, ImageTk # Pillow (PIL) is used for image manipulation and handling
import ctypes # Used to call functions from C shared libraries, specifically to handle DPI awareness on Windows
import words_api # Custom module likely containing word logic
import settings as st # Custom module for handling the game settings window
import os # Provides functions for interacting with the operating system
import sqlite3 # Standard Python interface for SQLite database
from tkinter import messagebox # Import messagebox for showing user feedback

# Set process DPI awareness to 1 (System DPI awareness) on Windows.
ctypes.windll.shcore.SetProcessDpiAwareness(1)

class Wordle:
    # Class-level constants
    FIRST_RIGHT = 10
    BG = "#171717"
    MAX_SCORE = 12 # Maximum possible score for a single win (used in score calculation)

    def __init__(self):
        # Initialize the main Tkinter window (root window)
        self.root = tk.Tk()

        # Define window dimensions and calculate its position to center it horizontally, 
        # but fixed vertically (y_co = 50)
        self.width = 600
        self.height = 800
        self.x_co = int(self.root.winfo_screenwidth() / 2) - int(self.width / 2)
        self.y_co = 50

        # Set the window size and position
        self.root.geometry(f"{self.width}x{self.height}+{self.x_co}+{self.y_co}")

        # Configure the window appearance
        self.root.configure(background=self.BG)
        self.root.title("Wordle")
        self.root.wm_iconbitmap('images/icon.ico') # Set the window icon

        # Game state variables initialization
        self.guess = "" # Stores the current guess being typed
        self.won = False # Flag to track if the player has won the current game
        self.guess_count = 0 # Number of guesses made in the current game (0 to 6)
        self.score = 0 # Current session score
        self.word_size = 5 # Length of the word to guess (default)
        self.high_score = 0 # High score loaded from the database
        self.word_api = None # Instance of the Words class for word logic
        self.get_from_db() # Load initial settings (word_size, high_score) from database

        # Load and resize the setting icon image (light and dark versions for hover effect)
        self.setting = Image.open('images/setting.png')
        self.setting = self.setting.resize((40, 40), Image.Resampling.LANCZOS)
        self.setting = ImageTk.PhotoImage(self.setting)

        self.setting_dark = Image.open('images/setting_dark.png')
        self.setting_dark = self.setting_dark.resize((40, 40), Image.Resampling.LANCZOS)
        self.setting_dark = ImageTk.PhotoImage(self.setting_dark)

        # Load the header image
        label = Image.open('images/head.png')
        # label = label.resize((402, 100), Image.Resampling.LANCZOS) # Line commented out
        label = ImageTk.PhotoImage(label)

        # GUI Setup
        # Frame for the setting button (to position it on the right)
        top_frame = tk.Frame(self.root, bg=self.BG)
        top_frame.pack(fill="x")

        # Setting button
        sett = tk.Button(top_frame, image=self.setting, command=self.open_setting, 
                            bd=0, bg=self.BG, cursor="hand2", activebackground=self.BG)
        sett.pack(side="right")
        sett.bind("<Enter>", self.on_hover) # Change image on mouse hover
        sett.bind("<Leave>", self.off_hover) # Change image back on mouse leave

        # Game title/head image
        head = tk.Label(self.root, image=label, bd=0, bg=self.BG)
        head.pack()

        # Frame to hold all the guess word buttons (6 rows) and make it in the central
        main_btn_frame = tk.Frame(self.root, bg=self.BG)
        main_btn_frame.pack(pady=15)

        # Create 6 frames, one for each row of word buttons
        f1 = tk.Frame(main_btn_frame, bg=self.BG)
        f2 = tk.Frame(main_btn_frame, bg=self.BG)
        f3 = tk.Frame(main_btn_frame, bg=self.BG)
        f4 = tk.Frame(main_btn_frame, bg=self.BG)
        f5 = tk.Frame(main_btn_frame, bg=self.BG)
        f6 = tk.Frame(main_btn_frame, bg=self.BG)
        self.button_frames = [f1, f2, f3, f4, f5, f6] # Store row frames

        # Initialize lists to store button references (unused row lists)
        self.b_row1 = self.b_row2 = self.b_row3 = self.b_row4 = self.b_row5 = self.b_row6 = []
        self.buttons = [] # This will be a 2D list: self.buttons[row][col]

        # Tracking variables for the current button being typed into
        self.current_B_row = 0 # Current guess row (0 to 5)
        self.current_b = 0 # Current letter position in the row (0 to word_size-1)

        self.show_buttons() # Create and display the word guess buttons based on self.word_size

        # --- Keypad Setup ---
        keyboard_frame = tk.Frame(self.root, bg=self.BG)
        keyboard_frame.pack(pady=5)

        c = 65 # ASCII for 'A'

        # Create frames for keypad rows
        f1 = tk.Frame(keyboard_frame, bg=self.BG)
        f1.pack(side="top", pady=2)
        f2 = tk.Frame(keyboard_frame, bg=self.BG)
        f2.pack(side="top", pady=2)
        f3 = tk.Frame(keyboard_frame, bg=self.BG)
        f3.pack(side="top", pady=2)

        f = [f1, f2, f3] # List of keypad frames
        step = 6 # Number of letter buttons in the first row (A-F)
        self.keypad_buttons = [[], [], []] # 2D list to store keypad button references

        # Dictionary to conceptually map letter ranges to row/frame (not explicitly used in the loop below)
        self.keypad_btn_pos = {0: [chr(i) for i in range(65, 71)], # A-F
                                    1: [chr(i) for i in range(71, 81)], # G-P
                                    2: [chr(i) for i in range(81, 91)]} # Q-Z

        key_pad_color = "#ff7700" # Orange/amber color for keypad text
        index = 0
        for i in range(3): # Loop through the three keypad rows
            # Create letter buttons
            for _ in range(step):
                b = tk.Button(f[index], text=chr(c), font="cambria 13 bold", bg=self.BG,
                                    fg=key_pad_color, cursor="hand2", padx=3)
                b.pack(side="left", padx=2)
                self.keypad_buttons[i].append(b)
                # Bind mouse click to key_press method, passing event and widget
                b.bind("<Button-1>", lambda e: self.key_press(keyboard=e))
                # Bind hover effects using the external on_hover/off_hover functions
                b.bind("<Enter>", lambda e: on_hover(e, "#575656"))
                b.bind("<Leave>", lambda e: off_hover(e, self.BG))
                c += 1 # Move to the next ASCII character
            
            # Add 'Enter' and '←' (Backspace) buttons to specific rows
            if i == 0:
                # Enter button
                b = tk.Button(f[index], text="Enter", font="cambria 13 bold", bg=self.BG,
                                    fg=key_pad_color, cursor="hand2")
                b.pack(side="left", padx=2)
                b.bind("<Button-1>", lambda e: self.key_press(keyboard=e))
                b.bind("<Enter>", lambda e: on_hover(e, "#575656"))
                b.bind("<Leave>", lambda e: off_hover(e, self.BG))
            if i == 0:
                # Backspace button
                b = tk.Button(f[index], text="←", font="cambria 13 bold", bg=self.BG,
                                    fg=key_pad_color, cursor="hand2")
                b.pack(side="left", padx=2)
                b.bind("<Button-1>", lambda e: self.key_press(keyboard=e))
                b.bind("<Enter>", lambda e: on_hover(e, "#575656"))
                b.bind("<Leave>", lambda e: off_hover(e, self.BG))
            
            index += 1 # Move to the next frame/row
            step = 10 # Change the number of letter buttons for the subsequent rows

        # Status bar at the bottom to display score
        self.status_bar = tk.Label(self.root, text=f"Score : {self.score}",font="cambria 10 bold",
                                        anchor="w",padx=10,background="#242424",fg="white")
        self.status_bar.pack(fill='x', side="bottom")

        # Bind all keyboard key releases to the key_press method for typing/control
        self.root.bind("<KeyRelease>", self.key_press)

        # Start the Tkinter event loop, which keeps the window open and responsive
        self.root.mainloop()

    # Destroys and recreates the word guess buttons to accommodate a new self.word_size
    def show_buttons(self):
        # Destroy existing buttons if they exist
        if self.buttons:
            for b in self.buttons:
                if b:
                    for i in b:
                        i.destroy()
        
        # Reset button lists and current position trackers
        self.b_row1 = self.b_row2 = self.b_row3 = self.b_row4 = self.b_row5 = self.b_row6 = []
        self.buttons = []

        self.current_B_row = 0
        self.current_b = 0

        # Create new buttons based on the current word_size
        for i in range(6): # 6 rows (maximum guesses)
            row_btn = []
            self.button_frames[i].pack(pady=4) # Display the frame for this row
            for j in range(self.word_size): # word_size columns
                # Create a button for a letter in the grid
                b = tk.Button(self.button_frames[i], text="", fg="white", bd=2,
                                    font="lucida 18", bg=self.BG, width=3, height=1)
                b.pack(side="left", padx=2)

                row_btn.append(b)
            self.buttons.append(row_btn) # Add the row of buttons to the main list

    # Handles key presses from both the physical keyboard and the on-screen keypad buttons
    def key_press(self, e=None, keyboard=None):
        # Handle physical keyboard events (e is not None)
        if e:
            if e.keysym == "BackSpace":
                self.erase_character()

            elif e.keysym == "Return": # 'Enter' key
                self.check_for_match()

            # Check for letter keys (A-Z) based on keycode (works on Windows)
            elif 65 <= e.keycode <= 90:
                key = e.char
                
                # Check if the row is already full (word_size characters entered)
                if self.current_b == self.word_size:
                    # If full, allow the last character to be overwritten (not typical Wordle behavior)
                    self.current_b = self.word_size - 1

                    # Remove the last character from the guess string
                    characters = list(self.guess)
                    characters[self.current_b] = ""
                    self.guess = "".join(characters)

                # Update the button's text and background
                self.buttons[self.current_B_row][self.current_b]["text"] = key.upper()
                self.buttons[self.current_B_row][self.current_b]['bg'] = "#3d3d3d" # Change color to indicate active
                self.guess += key.upper() # Append to the guess string
                self.current_b += 1 # Move to the next button position
            else:
                # Print key symbol for unhandled keys
                print(e.keysym)
        
        # Handle on-screen keypad button clicks (keyboard is not None)
        else:
            key_press = keyboard.widget
            if key_press['text'] == 'Enter':
                self.check_for_match()
            elif key_press['text'] == '←':
                self.erase_character()
            else: # Letter button pressed
                # Check if the row is already full
                if self.current_b == self.word_size:
                    self.current_b = self.word_size - 1

                    # Remove the last character from the guess string (overwriting logic)
                    characters = list(self.guess)
                    characters[self.current_b] = ""
                    self.guess = "".join(characters)

                # Update the button's text and the guess string
                self.buttons[self.current_B_row][self.current_b]["text"] = key_press['text']
                self.buttons[self.current_B_row][self.current_b]['bg'] = "#3d3d3d"
                self.guess += key_press['text']
                self.current_b += 1

    # Deletes the last entered character and resets the button's appearance
    def erase_character(self):
        if self.current_b > 0:
            self.current_b -= 1 # Move one position back
            self.guess = self.guess[0: self.current_b] # Truncate the guess string

            # Reset the button's background and text
            self.buttons[self.current_B_row][self.current_b]["bg"] = self.BG
            self.buttons[self.current_B_row][self.current_b]["text"] = ""

    # Checks the current guess against the target word and updates the GUI
    def check_for_match(self):
        print("guess = ", self.guess)
        # Check if the guess is the correct length
        if len(self.guess) == self.word_size:
            
            #  VALIDITY CHECK
            # Check if the word is in the dictionary (using the word_api module)
            if not self.word_api.is_valid_word(self.guess):
                self.show_not_valid_popup(self.guess)
                # Important: return here to stop processing the guess
                return 
            # CONTINUES ONLY IF WORD IS VALID
            self.guess_count += 1

            # Check for a complete win (guess matches the target word)
            if self.word_api.is_valid_guess(self.guess):
                # Highlight all buttons in the current row as green (correct)
                for button in self.buttons[self.current_B_row]:
                    button["bg"] = "green"

                # Change keypad color to green for the correctly guessed word letters
                self.change_keypad_color("#00ff2a", self.guess)

                self.won = True
                # Score calculation: MAX_SCORE minus 2 points for each guess taken after the first
                self.score += self.MAX_SCORE - 2 * (self.guess_count - 1) 

                self.status_bar["text"] = f"Score : {self.score}" # Update status bar

                if self.score > self.high_score:
                    self.update_high_score() # Update high score in DB if current score is higher

                print("You won !!!")
                self.word_api.select_word() # Select a new word for the next game
                self.show_popup() # Display the "You Won" popup
            
            # Not a win, check for correct/present/absent letters
            else:
                if self.guess_count == 6: # If 6 guesses have been made, the player lost
                    print("You Lost !!!")
                    self.show_popup() # Display the "You Lost" popup
                    self.word_api.select_word() # Select a new word for the next game
                    return # Stop processing this guess

                # First pass: Check for letters in the right position (Green)
                for i in range(self.word_size):
                    if self.word_api.is_at_right_position(i, self.guess[i]):
                        self.buttons[self.current_B_row][i]['bg'] = "green"

                        # Update keypad color to green
                        self.change_keypad_color("#0fd630", self.guess[i], "#239436", "#0fd630")

# If a character is present more than once in a word then this code will only change the color of, that comes first,
# replacing the duplicates with '/' so that the duplicates are not highlighted in subsequent yellow/grey checks.
                        characters = list(self.guess)
                        # Mark correctly positioned character in the temporary guess string with '/'
                        for index, char in enumerate(characters):
                            if self.word_api.is_at_right_position(i, char):
                                characters[index] = '/' # Mark as processed (green)

                        self.guess = "".join(characters) # Update the temporary guess string for the next check

                # Second pass: Check for letters that are in the word but wrong position (Yellow)
                # Note: The self.guess string now contains '/' for all characters that were correctly positioned (green)
                for i in range(self.word_size):
                    # Only check the current character if it was NOT already marked as correct (not '/')
                    if self.guess[i] != '/': 
                        if self.word_api.is_in_word(self.guess[i]):
                            self.buttons[self.current_B_row][i]['bg'] = "#d0d925" # Yellow/amber color

                            # Update keypad color to yellow
                            self.change_keypad_color("#d0d925", self.guess[i], "#9ba128", "#d0d925")

                            characters = list(self.guess)
                            print(characters)
                            # Mark this character and all duplicates (if any) in the temporary guess string with '/'
                            for index, char in enumerate(characters):
                                if char == self.guess[i] and index != i:
                                    characters[index] = '/' # Mark as processed (yellow)

                            self.guess = "".join(characters) # Update the temporary guess string for the next check
                        
                        # Third case: Letter is not in the word (Grey)
                        else:
                            # Update keypad color to dark grey/black
                            self.change_keypad_color("#4d4a4a", self.guess[i], "#3d3b3b", "#4d4a4a")

            # Reset state for the next guess
            self.current_b = 0
            self.current_B_row += 1 # Move to the next row
            self.guess = "" # Reset the guess string for the next entry

    # Resets the game state and GUI elements for a new game
    def reset(self, popup=None, keypad=None):
        # If 'keypad' is not True, reset the main word grid buttons
        if not keypad:
            for buttons_list in self.buttons:
                for button in buttons_list:
                    button["text"] = ""
                    button["bg"] = self.BG # Reset to background color

        # Reset the keypad button colors and hover bindings
        for buttons_list in self.keypad_buttons:
            for button in buttons_list:
                button["bg"] = self.BG
                # Re-bind the default hover colors
                button.bind("<Enter>", lambda e: on_hover(e, "#575656"))
                button.bind("<Leave>", lambda e: off_hover(e, self.BG))

        # Reset row/column tracking
        self.current_b = self.current_B_row = 0
        
        # Reset score only if the player lost the previous round
        if not self.won:
            self.score = 0

        self.status_bar["text"] = f"Score : {self.score}" # Update status bar

        self.won = False # Reset win flag
        self.guess_count = 0 # Reset guess counter
        self.guess = "" # Reset current guess string

        # Re-enable the main window and focus it
        self.root.attributes('-disabled', False)
        self.root.focus_get()
        
        # Close the popup window if it exists
        if popup:
            popup.destroy()

    # Displays the "Game Over" or "You Won" popup window
    def show_popup(self):
        popup = tk.Toplevel() # Create a new top-level window
        popup.title("Game Over")

        # Calculate the position to center the popup over the main window
        x_co = int(self.width / 2 - (450 / 2)) + self.x_co
        y_co = self.y_co + int(self.height / 2 - (250 / 2))

        # Set the popup size and position
        popup.geometry(f"450x250+{x_co}+{y_co}")
        popup.configure(background="black")
        popup.wm_iconbitmap('images/icon.ico')
        popup.focus_force() # Bring the popup to the front and focus it

        # Determine the status message
        status = "You Lost :("
        if self.won:
            status = "You Won !!!"

        # Display the status message
        status_label = tk.Label(popup, text=status, font="cambria 20 bold", fg="#14f41f", bg="black")
        status_label.pack(pady=10)

        # If lost, display the correct word
        if not self.won:
            right_word = tk.Label(popup, text=f"The word was {self.word_api.word}", font="cambria 15 bold",
                                        fg="#14f41f", bg="black")
            right_word.pack(pady=3)

        # Display current score and high score
        score_label = tk.Label(popup, text=f"Score : {self.score}", font="lucida 15 bold", fg="white", bg="black")
        score_label.pack(pady=4)

        high_score_label = tk.Label(popup, text=f"High Score : {self.high_score}", font="lucida 15 bold", fg="white", bg="black")
        high_score_label.pack(pady=4)

        # 'Okay' button to start a new game (calls reset)
        button = tk.Button(popup, text="Okay", font="lucida 12 bold", fg="#00d0ff", cursor="hand2",
                                bg="#252525", padx=10, command=lambda: self.reset(popup))
        button.pack(pady=4)

        # Disable the main window while the popup is open
        self.root.attributes('-disabled', True)

        # Function to handle closing the popup window (e.g., clicking the 'X')
        def close():
            self.reset(popup)

        # Bind the close function to the window close protocol
        popup.protocol("WM_DELETE_WINDOW", close)
        
    # --- NEW METHOD ADDED FOR INVALID WORD WARNING ---
    def show_not_valid_popup(self, guess):
        popup = tk.Toplevel()
        popup.title("Invalid Word")

        # Calculate position to center the popup
        x_co = int(self.width / 2 - (450 / 2)) + self.x_co
        y_co = self.y_co + int(self.height / 2 - (150 / 2)) # Adjusted for smaller window
        popup.geometry(f"450x150+{x_co}+{y_co}")
        
        popup.configure(background="black")
        popup.wm_iconbitmap('images/icon.ico')
        popup.focus_force()

        # Disable the main window while the popup is open
        self.root.attributes('-disabled', True)

        # Message Label
        status_label = tk.Label(popup, text=f"'{guess}' is not a valid word.", font="cambria 15 bold", fg="yellow", bg="black")
        status_label.pack(pady=10)

        # 'Okay' button to close the popup and re-enable the main window
        # We use a lambda command to execute both closing the popup and re-enabling the main window
        button = tk.Button(popup, text="Okay", font="lucida 12 bold", fg="#00d0ff", cursor="hand2",
                                bg="#252525", padx=10, command=lambda: [popup.destroy(), self.root.attributes('-disabled', False), self.root.focus_get()])
        button.pack(pady=4)

        # Ensure the main window is re-enabled if the user clicks the 'X' button
        def close():
            self.root.attributes('-disabled', False)
            self.root.focus_get()
            popup.destroy()
        
        popup.protocol("WM_DELETE_WINDOW", close)

    # --- APPEND WORD POPUP METHOD (MODIFIED) ---
    def show_append_word_popup(self):
        """
        Displays a Toplevel window with a text entry box and button 
        to allow the user to suggest and append a new word to the dictionary.
        This version provides instant feedback on success/failure/validation.
        """
        popup = tk.Toplevel(self.root)
        popup.title("Suggest New Word")

        # Calculate position to center the popup
        x_co = int(self.width / 2 - (450 / 2)) + self.x_co
        y_co = self.y_co + int(self.height / 2 - (220 / 2)) 
        popup.geometry(f"450x220+{x_co}+{y_co}") # Increased height slightly
        
        popup.configure(background="black")
        popup.wm_iconbitmap('images/icon.ico')
        popup.focus_force()

        self.root.attributes('-disabled', True) # Disable the main window

        # Title/Instruction Label
        title_label = tk.Label(popup, text="Enter the word (3-6 letters) to suggest:", 
                                font="cambria 15 bold", fg="white", bg="black")
        title_label.pack(pady=10)

        # Text Entry Widget
        word_entry = tk.Entry(popup, font="lucida 15", width=10, bd=2, 
                                bg="#252525", fg="white", insertbackground='white',
                                justify='center')
        word_entry.pack(pady=10)
        
        # Feedback Label (to display success/failure message)
        # This needs to be an instance variable of the popup/local scope if used across button clicks
        feedback_label = tk.Label(popup, text="", font="cambria 12", bg="black")
        feedback_label.pack(pady=5)
        
        # Function to close the popup and re-enable the main window
        def close_popup():
            self.root.attributes('-disabled', False)
            self.root.focus_get()
            popup.destroy()

        # Suggest Button command logic
        def submit_word():
            feedback_label.config(text="") # Clear previous message
            new_word = word_entry.get().strip().upper()
            
            # --- VALIDATION CHECKS ---
            if not new_word.isalpha():
                feedback_label.config(text="Suggestion must only contain letters.", fg="red")
                return

            if len(new_word) < 3 or len(new_word) > 6:
                feedback_label.config(text="Word length must be between 3 and 6 letters.", fg="red")
                return

            # --- CALL THE APPEND WORD FUNCTION ---
            success = self.word_api.append_word(new_word) 
            
            # Display feedback based on success
            if success:
                message = f"SUCCESS! '{new_word}' added to the dictionary."
                color = "#00ff2a" # Green
                # Automatically close on success
                popup.after(1500, close_popup) 
            else:
                # Assuming False return means 'already exists'
                message = f"FAILED: '{new_word}' is already in the dictionary."
                color = "yellow" 

            feedback_label.config(text=message, fg=color)

        suggest_button = tk.Button(popup, text="Suggest", font="lucida 12 bold", 
                                        fg="#00d0ff", cursor="hand2", bg="#252525", padx=10, 
                                        command=submit_word)
        suggest_button.pack(pady=10)

        popup.protocol("WM_DELETE_WINDOW", close_popup)


    # Changes the background color of the corresponding letter button on the keypad
    def change_keypad_color(self, color, guess, on_hover_color=None, off_hover_color=None):
        for char in guess:
            # Determine the button's position in the 2D keypad_buttons list based on its ASCII value
            if 65 <= ord(char) <= 70: # A-F (Frame 0)
                btn_frame_index = 0
                btn_index = ord(char) - 65
            elif 71 <= ord(char) <= 80: # G-P (Frame 1)
                btn_frame_index = 1
                btn_index = ord(char) - 71
            else: # Q-Z (Frame 2)
                btn_frame_index = 2
                btn_index = ord(char) - 81

            # Skip if the character has been marked as processed ('/')
            if char == "/":
                return

            # Set the new background color
            self.keypad_buttons[btn_frame_index][btn_index]['bg'] = color

            # If hover colors are provided, re-bind the enter/leave events to use the new colors
            if on_hover_color:
                self.keypad_buttons[btn_frame_index][btn_index].bind("<Enter>", lambda e: on_hover(e, on_hover_color))
                self.keypad_buttons[btn_frame_index][btn_index].bind("<Leave>", lambda e: off_hover(e, off_hover_color))

    # Loads game settings (word length, high score) from the SQLite database
    def get_from_db(self):
        # Check if the database file exists
        if not os.path.exists("settings.db"):
            # If not, create the database and the 'info' table with default values
            connection = sqlite3.connect("settings.db")
            cursor = connection.cursor()
            cursor.execute("CREATE TABLE info(id integer, word_length integer,high_score integer)")
            cursor.execute('INSERT INTO info VALUES(?,?,?)', (0, 5, 0)) # Default: id=0, word_length=5, high_score=0

            self.word_api = words_api.Words(self.word_size) # Initialize word logic with default size

            connection.commit()
            cursor.execute("SELECT * FROM info")
            connection.close()
        else:
            # If the database exists, connect and load the settings
            connection = sqlite3.connect("settings.db")
            cursor = connection.cursor()

            cursor.execute("SELECT * FROM info")

            data = cursor.fetchall()
            # data[0][1] is word_length, data[0][2] is high_score
            self.word_size = data[0][1] 
            self.high_score = data[0][2]

            self.word_api = words_api.Words(self.word_size) # Initialize word logic with loaded size

            connection.close()

    # Updates the high score in the SQLite database
    def update_high_score(self):
        connection = sqlite3.connect("settings.db")
        cursor = connection.cursor()

        self.high_score = self.score # Update the in-memory high score
        print("update score = ",self.high_score)
        # SQL query to update the high_score field
        cursor.execute(f"UPDATE info SET high_score={self.score} WHERE id=0") 
        connection.commit()

        connection.close()

    # Opens the settings window
    def open_setting(self):
        setting = st.Settings(self) # Create an instance of the Settings class, passing 'self' (the Wordle instance)

    # Hover effect for the setting button (changes image to dark version)
    def on_hover(self, e):
        widget = e.widget
        widget["image"] = self.setting_dark

    # Hover effect for the setting button (changes image back to light version)
    def off_hover(self, e):
        widget = e.widget
        widget["image"] = self.setting


# External functions for button hover effects (used by the keypad)
def on_hover(e, color):
    button = e.widget
    button["bg"] = color


def off_hover(e, color):
    button = e.widget
    button["bg"] = color


# Main execution block
if __name__ == '__main__':
    Wordle() # Create and run the Wordle application