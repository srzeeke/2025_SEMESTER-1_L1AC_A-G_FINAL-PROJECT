import random
import os
import sys

class Words:
    # Dictionary mapping word length to the corresponding file path
    FILE_MAP = {
        3: 'word_files/three_letters.txt',
        4: 'word_files/four_letters.txt',
        5: 'word_files/five_letters.txt',
        6: 'word_files/six_letters.txt',
    }
    
    def __init__(self, size):
        # The size the current game instance is set to (e.g., 5)
        self.size = size  
        # Store ALL word lists as a dictionary: {length: {word1, word2, ...}}
        self.words_data = self.load_all_words() 
        # Use a set for used words for faster checks across games/resets
        self.used_words = set() 
        self.word = "" 

        # Ensure the selected word size is supported
        if self.size not in self.words_data or not self.words_data[self.size]:
            print(f"FATAL ERROR: No words available for size {self.size}. Exiting.")
            sys.exit(1)
            
        self.select_word()

    def load_all_words(self):
        """Loads all word lists into a dictionary of sets for efficient lookup."""
        words_data = {}
        
        for length, file_path in self.FILE_MAP.items():
            try:
                with open(file_path, 'r') as file:
                    # Strip newlines, convert to UPPERCASE, and store as a set
                    # Only include non-empty lines
                    words = {word.strip().upper() for word in file.readlines() if word.strip()}
                    words_data[length] = words
            except FileNotFoundError:
                print(f"Warning: Word file not found at {file_path}")
                words_data[length] = set() # Initialize as an empty set on error
                
        return words_data
    
    # NEW FEATURE: Append Word
    def append_word(self, new_word):
        # Appends a new, valid word to the game's word list for its length and writes it back to the corresponding file for persistence.
        new_word = new_word.strip().upper()
        word_length = len(new_word)
        file_path = self.FILE_MAP.get(word_length)
        
        # 1. Basic Validation
        if file_path is None or not os.path.exists(file_path):
            return False # Word length not supported or file is missing

        # 2. Check in-memory list
        word_set = self.words_data.get(word_length, set())
        if new_word in word_set:
            return False # Already exists

        # 3. Add the word to the in-memory set
        word_set.add(new_word)
        self.words_data[word_length] = word_set
        
        # 4. Persist the change
        try:
            # Use 'a' for append mode. Add a newline character before the word 
            # to ensure it starts on a new line.
            with open(file_path, 'a') as f:
                f.write(f'\n{new_word}')
            return True
        except IOError:
            # If persistence fails, remove the word from memory to keep state consistent
            self.words_data.get(word_length, set()).discard(new_word) 
            return False
            
    def is_valid_word(self, guess):
        """Checks if the submitted guess is present in the dictionary for the current size."""
        current_dictionary = self.words_data.get(self.size, set())
        return guess.upper() in current_dictionary

    def is_valid_guess(self, guess):
        """Checks if the guess is the target word."""
        return guess.upper() == self.word

    def select_word(self):
        """Selects a new target word randomly from the list for the current self.size."""
        current_list = list(self.words_data.get(self.size, set()))
        
        if not current_list:
            self.word = ""
            return

        # Filter out words that have already been used in this session
        available_words = [w for w in current_list if w not in self.used_words]
        
        if not available_words:
            # If all words have been used, reset the used list
            self.used_words.clear()
            available_words = current_list
            
        self.word = random.choice(available_words)
        self.used_words.add(self.word)
        
        return self.word

    def is_at_right_position(self, i, char):
        """Checks if the character at index i matches the target word's character."""
        return self.word[i] == char.upper()

    def is_in_word(self, char):
        """Checks if a character is present anywhere in the target word."""
        return char.upper() in self.word

    def display_right_word(self):
        """Utility function for debugging."""
        print("Right word was : ", self.word)