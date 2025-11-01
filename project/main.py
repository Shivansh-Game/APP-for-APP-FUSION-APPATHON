import kivy
from kivy.app import App
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivy.uix.widget import Widget
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from wrappedelements import WrappedButton, WrappedLabel
from kivy.metrics import dp
from functools import partial # used to pass arguments to button callbacks
import math
import datetime

kivy.require('2.3.1')
# "#43A78E" button color 
# --- Global theme ---
#Window.clearcolor = get_color_from_hex("#000000")
#PRIMARY_COLOR = get_color_from_hex("#6C63FF")
#SECONDARY_COLOR = get_color_from_hex("#FFD166")
#TEXT_COLOR = get_color_from_hex("#2E2E2E")

class GameScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'game'

        self.scroll = ScrollView(size_hint=(1, 1))
        self.labels_container = BoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None)
        self.labels_container.bind(minimum_height=self.labels_container.setter('height'))

        self.scroll.add_widget(self.labels_container)

        self.layout = BoxLayout(orientation='vertical', padding=dp(30), spacing=dp(20))
        self.level_label = WrappedLabel(text='No Level Loaded', font_size='30sp', halign='center')
        self.layout.add_widget(self.level_label)

        back_btn = WrappedButton(text='Back to Level Select', size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_to_menu)
        
        self.layout.add_widget(self.scroll)
        self.layout.add_widget(back_btn)
        self.add_widget(self.layout)

    def load_level(self, level_data, *args):
        print(f"Loading level: {level_data['name']}")

        # title update
        self.level_label.text = (
            f"Playing Level: {level_data['name']}\n"
            f"(Difficulty: {level_data['difficulty']})"
        )

        # clear prev labels
        self.labels_container.clear_widgets()

        
        for data in level_data['label_list']:
            texts = data['text']
            fonts = data['font']
            aligns = data['halign']

        
        count = min(len(texts), len(fonts), len(aligns))

        for i in range(count):
            label = WrappedLabel(
                text=texts[i],
                font_size=fonts[i],
                halign=aligns[i]
            )
            self.labels_container.add_widget(label)


        
    def go_to_menu(self, *args):
        self.manager.current = 'menu'
        self.manager.transition.direction = 'right'


# lil wavy level select screen

class LevelSelectScreen(Screen):
    def __init__(self, levels_data, **kwargs):
        super().__init__(**kwargs)
        self.name = 'menu' # ID for screenmanager
        
        # box layout that has the title + scrollview in it 
        root_layout = BoxLayout(orientation='vertical')
        
        title_label = WrappedLabel(
            text='Select a Level',
            font_size='30sp',
            halign = "center", # set title to be in the center
            size_hint_y=0.1 # gives 10% of the vertical space on screen to title
        )
        root_layout.add_widget(title_label)
        
        daily_btn = WrappedButton(
            text='Daily Challenge',
            size_hint=(0.9, None),
            height=dp(100),
            pos_hint={'center_x': 0.5}  # center horizontally
        )
        
        daily_btn.bind(on_press=self.open_daily)
        root_layout.add_widget(Widget(size_hint_y=None, height=dp(10)))  # top padding
        root_layout.add_widget(daily_btn)
        root_layout.add_widget(Widget(size_hint_y=None, height=dp(10)))  # bottom padding

        # scrollable areaaaaa
        scrollview = ScrollView(
            size_hint_y=0.9 # scrollview takes the other 90%
        )
        
        # holds the buttons and scrolls
        button_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(10),
            padding=dp(10),
            size_hint_y=None # tells the dumb lil thing to be as big as it needs to and not try
        )                    # cramming itself into it's parental ideals, y'all could learn a thing or 2 from this

        # makes the layout's height grow as it gets more stuff inside it
        button_layout.bind(minimum_height=button_layout.setter('height'))

        # make the buttons in the lil wavy button pattern woooooooo
        
        button_width_hint = 0.7 # button width = 70% of available space
        # the remaining 30% is the space they can move in
        movement_range = 1.0 - button_width_hint 
        
        for i, level_data in enumerate(levels_data):
            
            # using sin functions to get the x coord, the angle is in radiants btw
            sin_val = math.sin(i * 0.5) # adjust 0.5 to increase/decrease speed of waveee
            
            # normalize the value from [-1, 1] to [0, 1]
            normalized_pos = (sin_val + 1) / 2  
            
            # apply to our movement range to get the x-position
            x_pos = normalized_pos * movement_range


            btn_text = f"{level_data['name']} (Difficulty: {level_data['difficulty']})"
            btn = WrappedButton(
                text=btn_text,
                size_hint_y=None,
                height=dp(60),
                size_hint_x=button_width_hint, # button width
                pos_hint={'x': x_pos}          # horizontal position
            )
            
            # on button press start game with level data
            btn.bind(on_press=partial(self.start_game, level_data))
            
            button_layout.add_widget(btn)
            

        # add widgetsss

        scrollview.add_widget(button_layout)
        root_layout.add_widget(scrollview)
        self.add_widget(root_layout)

    def start_game(self, level_data_to_load, button_instance):
        """Called when a level button is pressed."""
        # get the screen from the manager
        game_screen = self.manager.get_screen('game')
        
        # loads the level
        game_screen.load_level(level_data_to_load)
        
        # switch to the game screen
        self.manager.current = 'game'
        # self.manager.transition = FadeTransition(duration=0.2) # (an optional fade transition, I ended up not liking how it looks)
        self.manager.transition.direction = 'left'
        
    def open_daily(self, *args):
        daily_screen = self.manager.get_screen('daily')
        daily_screen.load_challenge(get_daily_challenge())
        self.manager.current = 'daily'
        self.manager.transition.direction = 'left'


class DailyChallengeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'daily'

        layout = BoxLayout(orientation='vertical', padding=dp(30), spacing=dp(20))

        self.title = WrappedLabel(text='Daily Challenge', font_size='30sp', halign='center')
        layout.add_widget(self.title)

        self.challenge_label = WrappedLabel(text='', font_size='20sp', halign='left')
        layout.add_widget(self.challenge_label)

        self.tell_research = WrappedLabel(text='(Look things up if you need to!)', font_size='18sp', halign='center')
        layout.add_widget(self.tell_research)

        back_btn = WrappedButton(text='Back to Menu', size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def go_back(self, *args):
        self.manager.current = 'menu'

    def load_challenge(self, challenge):
        """Load the challenge data."""
        self.challenge_label.text = challenge["text"]
        
def get_daily_challenge():
    challenges = [
        {"text": "Write a function that reverses a string without using slicing."},
        {"text": "Create a list of squares from 1 to 10 using list comprehension."},
        {"text": "Explain the difference between a list and a tuple."},
        {"text": "Write a function that removes repeated ending characters (e.g., 'helloooo' → 'hello', 'noooo!!!' → 'no!') using regex."},
        {"text": "Create a function count_occurrences(lst) that counts how many times each element appears in a list without using collections.Counter."},
        {"text": "Make a script that reads all .py files in the current folder and prints their total line count, skipping blank lines and comments."},
        {"text": "Implement a simple Caesar cipher that can both encrypt and decrypt strings. Example: 'attack' → 'dwwdfn' for shift 3."},
        {"text": "Sort a list of words by their length, but words of equal length should stay in alphabetical order."},
        {"text": "Write a console stopwatch: press Enter to start, press Enter again to stop, and print elapsed seconds."},
        {"text": "Create a recursive function that prints a pyramid pattern of '*' characters for any given height."},
        {"text": "Given a nested dictionary, write a function find_key(d, target) that finds and returns all values matching the target key, no matter how deep."},
        {"text": "Build a script that stores your daily logs in a journal.json file — append today's date and user input note each time it runs."},
        {"text": "Generate a strong random password with letters, numbers, and symbols. Let the user choose the length."},
        {"text": "Write a function that counts vowels in a word."},
        {"text": "How do you handle exceptions using try-except in Python?"},
        {"text": "Write a Python class for a simple Bank Account."},
        {"text": "Use a dictionary to count how many times each letter appears in a string."}
    ]
    
    today = datetime.date.today().timetuple().tm_yday  # day number (1–365)
    index = today % len(challenges)
    return challenges[index]


def make_level(level_id, name, difficulty, labels):
    """Creates a level dictionary with multiple label groups."""
    return {
    'id': level_id,
    'name': name,
    'difficulty': difficulty,
    'label_list': [
        {
            'text': [lbl['text'] for lbl in labels],
            'font': [lbl['font'] for lbl in labels],
            'halign': [lbl['halign'] for lbl in labels]
        }
    ]
    }


# the app class itself 
class MyApp(App):
    
    def load_all_levels(self):
        """
        I would load from a JSON/DB.
        but I gotta actually get stuff done quickly today
        """
        # --- Data for each level --- #
        
    
        levels = [
            make_level(1, "Level 1: What is Python?", "Easy", [
                {"text": "Python is a beginner-friendly, interpreted language.", "font": "22sp", "halign": "center"},
                {"text": "It reads code line by line — no need to compile.", "font": "20sp", "halign": "center"},
                {"text": "Let's write our first Python program:", "font": "20sp", "halign": "center"},
                {"text": "print('Hello, World!')", "font": "20sp", "halign": "left"},
                {"text": "Notice how simple it is — no main() or braces.", "font": "20sp", "halign": "center"},
                {"text": "Every print statement displays text or data.", "font": "20sp", "halign": "center"},
                {"text": "Python files end with .py — run them in a terminal.", "font": "20sp", "halign": "center"},
                {"text": "python3 hello.py", "font": "20sp", "halign": "left"},
                {"text": "Output appears instantly — that's interpreted power.", "font": "20sp", "halign": "center"},
                {"text": "Quick feedback helps you learn faster.", "font": "20sp", "halign": "center"},
                {"text": "Let's learn how to store data next!", "font": "20sp", "halign": "center"}
            ]),

            make_level(2, "Level 2: Variables & Data", "Easy", [
                {"text": "Variables store information you can reuse.", "font": "22sp", "halign": "center"},
                {"text": "You create them by simply assigning values.", "font": "20sp", "halign": "center"},
                {"text": "Example:", "font": "20sp", "halign": "center"},
                {"text": "name = 'Alice'\nage = 17\nis_student = True", "font": "20sp", "halign": "left"},
                {"text": "No type declarations needed — Python decides!", "font": "20sp", "halign": "center"},
                {"text": "You can print multiple variables:", "font": "20sp", "halign": "center"},
                {"text": "print(name, 'is', age, 'years old')", "font": "20sp", "halign": "left"},
                {"text": "Variables can be reassigned anytime.", "font": "20sp", "halign": "center"},
                {"text": "age = age + 1  # now Alice is 18", "font": "20sp", "halign": "left"},
                {"text": "Each name in Python points to a value in memory.", "font": "20sp", "halign": "center"},
                {"text": "Next — what kinds of values can we store?", "font": "20sp", "halign": "center"}
            ]),

            make_level(3, "Level 3: Numbers & Strings", "Easy", [
                {"text": "Python supports many data types.", "font": "22sp", "halign": "center"},
                {"text": "Common ones include:", "font": "20sp", "halign": "center"},
                {"text": "int → whole numbers\nfloat → decimals\nstr → text", "font": "20sp", "halign": "left"},
                {"text": "You can perform math easily:", "font": "20sp", "halign": "center"},
                {"text": "x = 5\ny = 2.5\nprint(x + y)", "font": "20sp", "halign": "left"},
                {"text": "Strings can be combined and multiplied:", "font": "20sp", "halign": "center"},
                {"text": "greet = 'Hi ' + 'there!'\necho = 'ha' * 3", "font": "20sp", "halign": "left"},
                {"text": "Python automatically converts data types when possible.", "font": "20sp", "halign": "center"},
                {"text": "But mixing numbers and text directly causes errors.", "font": "20sp", "halign": "center"},
                {"text": "Use str() to convert numbers into text.", "font": "20sp", "halign": "center"},
                {"text": "Let's move on to working with groups of data.", "font": "20sp", "halign": "center"}
            ]),

            make_level(4, "Level 4: Lists & Tuples", "Easy", [
                {"text": "Lists store ordered groups of items.", "font": "22sp", "halign": "center"},
                {"text": "They can hold numbers, strings, or even other lists.", "font": "20sp", "halign": "center"},
                {"text": "Example:", "font": "20sp", "halign": "center"},
                {"text": "fruits = ['apple', 'banana', 'cherry']", "font": "20sp", "halign": "left"},
                {"text": "Access them using indexes:", "font": "20sp", "halign": "center"},
                {"text": "print(fruits[0])  # apple", "font": "20sp", "halign": "left"},
                {"text": "Lists can be modified — they're mutable.", "font": "20sp", "halign": "center"},
                {"text": "fruits.append('date')", "font": "20sp", "halign": "left"},
                {"text": "Tuples are like lists, but immutable:", "font": "20sp", "halign": "center"},
                {"text": "colors = ('red', 'green', 'blue')", "font": "20sp", "halign": "left"},
                {"text": "Lists and tuples are core Python building blocks.", "font": "20sp", "halign": "center"}
            ]),

            make_level(5, "Level 5: Dictionaries", "Medium", [
                {"text": "Dictionaries store data in key-value pairs.", "font": "22sp", "halign": "center"},
                {"text": "They're like labeled boxes — easy to look things up.", "font": "20sp", "halign": "center"},
                {"text": "Example:", "font": "20sp", "halign": "center"},
                {"text": "user = {\n    'name': 'Alex',\n    'age': 21,\n    'active': True\n}", "font": "20sp", "halign": "left"},
                {"text": "Access data by its key:", "font": "20sp", "halign": "center"},
                {"text": "print(user['name'])  # Alex", "font": "20sp", "halign": "left"},
                {"text": "You can add or change keys anytime.", "font": "20sp", "halign": "center"},
                {"text": "user['age'] = 22", "font": "20sp", "halign": "left"},
                {"text": "Keys can be strings, numbers, or tuples.", "font": "20sp", "halign": "center"},
                {"text": "Dictionaries are perfect for structured data.", "font": "20sp", "halign": "center"},
                {"text": "Next up — logic and conditions!", "font": "20sp", "halign": "center"}
            ]),

            make_level(6, "Level 6: If-Else Logic", "Medium", [
                {"text": "Programs often need to make decisions.", "font": "22sp", "halign": "center"},
                {"text": "if statements execute code based on conditions.", "font": "20sp", "halign": "center"},
                {"text": "Example:", "font": "20sp", "halign": "center"},
                {"text": "score = 85\nif score > 90:\n    print('Excellent!')\nelif score > 60:\n    print('Good job!')\nelse:\n    print('Keep trying!')", "font": "20sp", "halign": "left"},
                {"text": "Indentation (4 spaces) defines code blocks.", "font": "20sp", "halign": "center"},
                {"text": "No braces, no end statements — just whitespace.", "font": "20sp", "halign": "center"},
                {"text": "Comparison uses >, <, ==, !=, etc.", "font": "20sp", "halign": "center"},
                {"text": "Logical operators include and, or, not.", "font": "20sp", "halign": "center"},
                {"text": "Conditions make your program smart.", "font": "20sp", "halign": "center"},
                {"text": "Without them, everything runs the same way.", "font": "20sp", "halign": "center"},
                {"text": "Let's make Python repeat things next!", "font": "20sp", "halign": "center"}
            ]),
        
            make_level(7, "Level 7: Loops", "Medium", [
                {"text": "Loops repeat actions to avoid manual repetition.", "font": "25sp", "halign": "left"},
                {"text": "Two common loop types: for and while.", "font": "25sp", "halign": "left"},
                {"text": "FOR loop example:", "font": "25sp", "halign": "left"},
                {"text": "for i in range(3):", "font": "25sp", "halign": "left"},
                {"text": "    print('Hello', i)", "font": "25sp", "halign": "left"},
                {"text": "This runs with i = 0,1,2 (three iterations).", "font": "25sp", "halign": "left"},
                {"text": "WHILE loop example:", "font": "25sp", "halign": "left"},
                {"text": "count = 0\nwhile count < 3:\n    print(count)\n    count += 1", "font": "25sp", "halign": "left"},
                {"text": "Use break to exit early, continue to skip an iteration.", "font": "25sp", "halign": "left"},
                {"text": "Loops + lists = powerful (iterate over items).", "font": "25sp", "halign": "left"},
                {"text": "Practice: write a loop that sums numbers in a list.", "font": "25sp", "halign": "left"}
            ]),
        
            make_level(8, "Level 8: Functions", "Medium", [
                {"text": "Functions are reusable blocks of code.", "font": "25sp", "halign": "left"},
                {"text": "They make your program modular and readable.", "font": "25sp", "halign": "left"},
                {"text": "Defining a function:", "font": "25sp", "halign": "left"},
                {"text": "def greet():", "font": "25sp", "halign": "left"},
                {"text": "    print('Hello!')", "font": "25sp", "halign": "left"},
                {"text": "Calling it → greet()", "font": "25sp", "halign": "left"},
                {"text": "You can pass parameters:", "font": "25sp", "halign": "left"},
                {"text": "def greet(name):", "font": "25sp", "halign": "left"},
                {"text": "    print('Hello', name)", "font": "25sp", "halign": "left"},
                {"text": "greet('Alice') → Hello Alice", "font": "25sp", "halign": "left"},
                {"text": "Functions help avoid repetition and make testing easy.", "font": "25sp", "halign": "left"}
            ]),

            make_level(9, "Level 9: Scope & Arguments", "Medium", [
                {"text": "Scope decides where variables are accessible.", "font": "25sp", "halign": "left"},
                {"text": "Variables inside functions are local by default.", "font": "25sp", "halign": "left"},
                {"text": "Example:", "font": "25sp", "halign": "left"},
                {"text": "x = 10", "font": "25sp", "halign": "left"},
                {"text": "def show():", "font": "25sp", "halign": "left"},
                {"text": "    x = 5", "font": "25sp", "halign": "left"},
                {"text": "    print(x)  # prints 5", "font": "25sp", "halign": "left"},
                {"text": "print(x)  # prints 10", "font": "25sp", "halign": "left"},
                {"text": "Use 'global x' to modify outer variables (rarely).", "font": "25sp", "halign": "left"},
                {"text": "*args lets you pass many values.", "font": "25sp", "halign": "left"},
                {"text": "**kwargs lets you pass named arguments.", "font": "25sp", "halign": "left"}
            ]),

            make_level(10, "Level 10: Error Handling", "Medium", [
                {"text": "Errors stop your code — handle them gracefully!", "font": "25sp", "halign": "left"},
                {"text": "Use try and except:", "font": "25sp", "halign": "left"},
                {"text": "try:", "font": "25sp", "halign": "left"},
                {"text": "    x = int(input('Number: '))", "font": "25sp", "halign": "left"},
                {"text": "except ValueError:", "font": "25sp", "halign": "left"},
                {"text": "    print('That was not a number!')", "font": "25sp", "halign": "left"},
                {"text": "You can catch specific errors or all exceptions.", "font": "25sp", "halign": "left"},
                {"text": "Use finally for cleanup — it always runs.", "font": "25sp", "halign": "left"},
                {"text": "try: f = open('file.txt')", "font": "25sp", "halign": "left"},
                {"text": "finally: f.close()", "font": "25sp", "halign": "left"},
                {"text": "Error handling keeps your code stable.", "font": "25sp", "halign": "left"}
            ]),

            make_level(11, "Level 11: File Handling", "Hard", [
                {"text": "Files let you store and retrieve data permanently.", "font": "25sp", "halign": "left"},
                {"text": "Open files with open():", "font": "25sp", "halign": "left"},
                {"text": "f = open('data.txt', 'r')", "font": "25sp", "halign": "left"},
                {"text": "content = f.read()", "font": "25sp", "halign": "left"},
                {"text": "f.close()", "font": "25sp", "halign": "left"},
                {"text": "Better: use 'with' for auto-close:", "font": "25sp", "halign": "left"},
                {"text": "with open('data.txt') as f:", "font": "25sp", "halign": "left"},
                {"text": "    for line in f:", "font": "25sp", "halign": "left"},
                {"text": "        print(line.strip())", "font": "25sp", "halign": "left"},
                {"text": "'r' = read, 'w' = write, 'a' = append.", "font": "25sp", "halign": "left"},
                {"text": "Files are key for saving progress, logs, etc.", "font": "25sp", "halign": "left"}
            ]),

            make_level(12, "Level 12: Modules & Imports", "Hard", [
                {"text": "Modules organize Python code into reusable files.", "font": "25sp", "halign": "left"},
                {"text": "Example: math, random, os, datetime, etc.", "font": "25sp", "halign": "left"},
                {"text": "To use one, import it:", "font": "25sp", "halign": "left"},
                {"text": "import math", "font": "25sp", "halign": "left"},
                {"text": "print(math.sqrt(16))  # 4.0", "font": "25sp", "halign": "left"},
                {"text": "You can import specific parts:", "font": "25sp", "halign": "left"},
                {"text": "from math import pi, sin", "font": "25sp", "halign": "left"},
                {"text": "print(pi)", "font": "25sp", "halign": "left"},
                {"text": "Make your own module: save a file 'helpers.py'", "font": "25sp", "halign": "left"},
                {"text": "Then import it: import helpers", "font": "25sp", "halign": "left"},
                {"text": "Modules help keep projects clean and scalable.", "font": "25sp", "halign": "left"}
            ]),

            make_level(13, "Level 13: Classes & Objects", "Hard", [
                {"text": "Classes let you model real-world entities.", "font": "25sp", "halign": "left"},
                {"text": "They combine data and behavior in one place.", "font": "25sp", "halign": "left"},
                {"text": "Example:", "font": "25sp", "halign": "left"},
                {"text": "class Dog:", "font": "25sp", "halign": "left"},
                {"text": "    def __init__(self, name):", "font": "25sp", "halign": "left"},
                {"text": "        self.name = name", "font": "25sp", "halign": "left"},
                {"text": "    def bark(self):", "font": "25sp", "halign": "left"},
                {"text": "        print(self.name, 'says Woof!')", "font": "25sp", "halign": "left"},
                {"text": "dog1 = Dog('Buddy')", "font": "25sp", "halign": "left"},
                {"text": "dog1.bark()  # Buddy says Woof!", "font": "25sp", "halign": "left"},
                {"text": "This is the foundation of OOP (Object-Oriented Programming).", "font": "25sp", "halign": "left"}
            ]),

        
            make_level(14, "Level 14: Classes & Objects (Deep Dive)", "Hard", [
                {"text": "Classes let you bundle data and behavior together.", "font": "25sp", "halign": "left"},
                {"text": "Think: blueprint (class) vs built object (instance).", "font": "25sp", "halign": "left"},
                {"text": "Basic class example:", "font": "25sp", "halign": "left"},
                {"text": "class Dog:", "font": "25sp", "halign": "left"},
                {"text": "    def bark(self):", "font": "25sp", "halign": "left"},
                {"text": "        print('woof')", "font": "25sp", "halign": "left"},
                {"text": "Create and use an object:", "font": "25sp", "halign": "left"},
                {"text": "dog = Dog()\ndog.bark()  # prints 'woof'", "font": "25sp", "halign": "left"},
                {"text": "Classes can hold attributes (data) and methods (functions).", "font": "25sp", "halign": "left"},
                {"text": "Good design: keep responsibilities small and clear.", "font": "25sp", "halign": "left"},
                {"text": "Try: add an attribute and a method that uses it.", "font": "25sp", "halign": "left"}
            ]),

            make_level(15, "Level 15: Constructors, self & Inheritance", "Hard", [
                {"text": "__init__ initializes new instances (a constructor).", "font": "25sp", "halign": "left"},
                {"text": "Example constructor:", "font": "25sp", "halign": "left"},
                {"text": "class Dog:", "font": "25sp", "halign": "left"},
                {"text": "    def __init__(self, name):", "font": "25sp", "halign": "left"},
                {"text": "        self.name = name", "font": "25sp", "halign": "left"},
                {"text": "self refers to the instance's own data and methods.", "font": "25sp", "halign": "left"},
                {"text": "Create: dog = Dog('Rex') → dog.name == 'Rex'", "font": "25sp", "halign": "left"},
                {"text": "Inheritance lets classes reuse and extend behavior:", "font": "25sp", "halign": "left"},
                {"text": "class Puppy(Dog):", "font": "25sp", "halign": "left"},
                {"text": "    def play(self):", "font": "25sp", "halign": "left"},
                {"text": "        print(self.name, 'plays!')", "font": "25sp", "halign": "left"}
            ]),
        ]
        return levels

    def build(self):
        # loads level data (only once)
        level_data = self.load_all_levels()

        # create the screenmanager
        sm = ScreenManager()

        # create and add the screens
        # pass the level data too
        sm.add_widget(LevelSelectScreen(levels_data=level_data))
        sm.add_widget(GameScreen())
        sm.add_widget(DailyChallengeScreen())
        
        sm.current = 'menu'
        return sm

# run the damn thing
if __name__ == '__main__':
    MyApp().run()
