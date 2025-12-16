import random


class Words:
    # Initialize with the desired word length (size)
    def __init__(self, size):
        self.size = size
        self.words_list = [] # List of all possible words (the entire dictionary)
        self.used_words = [] # List of words already used in the session
        self.word = "" # The target word for the current game

        self.load_words() # Load words from file
        self.select_word() # Select the first target word

    # Loads the word list from a text file based on the specified word size
    def load_words(self):
        # Determine the correct filename based on self.size
        if self.size == 3:
            file_name = 'three_letters'
        elif self.size == 4:
            file_name = 'four_letters'
        elif self.size == 5:
            file_name = 'five_letters'
        else: # Assumes size is 6
            file_name = 'six_letters'

        # Open and read all lines from the corresponding word file
        # NOTE: Make sure your word_files folder and the correct text file exist!
        try:
            with open(f"word_files/{file_name}.txt", 'r') as file:
                self.words_list = file.readlines()
        except FileNotFoundError:
            print(f"Error: Word file not found at word_files/{file_name}.txt")
            self.words_list = []
            return

        # Clean up the list: remove newline characters (\n) and convert all words to UPPERCASE
        # This ensures consistency with the user input from main.py
        self.words_list = [word.strip('\n').upper() for word in self.words_list]

    # Checks if a character (char) at a specific index (i) matches the target word's character
    def is_at_right_position(self, i, char):
        # Comparison is case-sensitive and relies on the word being uppercase
        if self.word[i] == char:
            return True
        return False

    # Checks if a character (char) is present anywhere in the target word
    def is_in_word(self, char):
        if char in self.word:
            return True
        return False

    # *** NEW: Checks if the guess is a valid word from the dictionary ***
    def is_valid_word(self, guess):
        """Checks if the submitted guess is present in the loaded dictionary."""
        # The guess is already guaranteed to be uppercase from main.py
        return guess in self.words_list

    # Checks if the entire guess string is an exact match for the target word (a win)
    def is_valid_guess(self, guess):
        """Checks if the guess matches the current target word."""
        if guess == self.word:
            return True
        return False

    # Selects a new target word randomly from the list, ensuring it hasn't been used yet
    def select_word(self):
        if not self.words_list:
            print("Cannot select word: Word list is empty.")
            self.word = ""
            return
            
        # Select a random word from the already-uppercased list
        self.word = random.choice(self.words_list)
        
        # Keep picking if the word has already been used
        while self.word in self.used_words:
            # Re-select a random word
            self.word = random.choice(self.words_list)

        self.used_words.append(self.word) # Add the new word to the used list

    # Utility function for debugging (not used in the game logic)
    def display_right_word(self):
        print("Right word was : ", self.word)