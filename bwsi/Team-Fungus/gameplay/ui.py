import math
import tkinter as tk
from ui_elements.button_menu import ButtonMenu
from ui_elements.capacity_meter import CapacityMeter
from ui_elements.clock import Clock
from endpoints.heuristic_interface import HeuristicInterface
from ui_elements.game_viewer import GameViewer
from ui_elements.machine_menu import MachineMenu
from os.path import join
import os # Import os for path manipulation
import torch # Import torch for device mapping

# --- Import DefaultCNN and Humanoid for prediction ---
import sys
# Adjust this path if your 'models' directory is not directly in the parent of 'ui.py'
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)
print(f"DEBUG (Global): project_root set to: {project_root}")
print(f"DEBUG (Global): sys.path after insert: {sys.path}")

from .scorekeeper import ScoreKeeper

try:
    from models.DefaultCNN import DefaultCNN
    print("DEBUG (Global): Successfully imported DefaultCNN.")
except ImportError as e:
    print(f"CRITICAL ERROR (Global): Failed to import DefaultCNN. Check 'models/DefaultCNN.py' path and file. Error: {e}")
    DefaultCNN = None # Set to None to prevent further errors if import fails

try:
    from gameplay.humanoid import Humanoid # Needed to get all possible humanoid states/class names
    print("DEBUG (Global): Successfully imported Humanoid.")
except ImportError as e:
    print(f"CRITICAL ERROR (Global): Failed to import Humanoid. Check 'gameplay/humanoid.py' path and file. Error: {e}")
    Humanoid = None # Set to None to prevent further errors if import fails

class UI(object):
    def __init__(self, data_parser, scorekeeper, data_fp, suggest, log):
        #  Base window setup
        capacity = 8
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2023 - Dead or Alive")
        self.root.geometry(str(w) + 'x' + str(h))
        self.root.resizable(True, True)
        self.humanoid = data_parser.get_random()
        #  Display central photo
        self.game_viewer = GameViewer(self.root, w, h, "data/consolidated_dataset", self.humanoid, "data/foggy_dataset/foggyImage.png")

        
        self.log = log
        if suggest:
            self.machine_interface = HeuristicInterface(self.root, w, h)

        # --- CNN Model Initialization ---
        self.humanoid_class_names = []
        self.num_humanoid_classes = 0

        if Humanoid: # Only try to get states if Humanoid was imported successfully
            self.humanoid_class_names = list(Humanoid.get_all_states())
            self.num_humanoid_classes = len(self.humanoid_class_names)
            print(f"DEBUG (UI Init): Humanoid classes: {self.humanoid_class_names}, Num classes: {self.num_humanoid_classes}")
        else:
            print("CRITICAL ERROR (UI Init): Humanoid class not available. Cannot determine class names for CNN. Setting fallback names.")
            # Provide dummy values or exit if this is critical
            # For debugging, we'll let it proceed, but models will likely fail to load.
            self.humanoid_class_names = ["Unknown_Class_0", "Unknown_Class_1"] # Fallback
            self.num_humanoid_classes = len(self.humanoid_class_names)


        # These will hold the loaded model instances
        self.skinbias_model = None
        self.leftrightbias_model = None
        self.distbias_model = None

        # Paths to your trained model weights
        # CORRECTED PATHS: Assuming .pth files are in 'model_training' relative to project_root
        self.skinbias_checkpoint_path = os.path.join(project_root, 'model_training', 'baseline_skinbias.pth')
        self.leftrightbias_checkpoint_path = os.path.join(project_root, 'model_training', 'baseline_leftrightbias.pth')
        self.distbias_checkpoint_path = os.path.join(project_root, 'model_training', 'baseline_distbias.pth')

        print(f"DEBUG (UI Init): Calling _load_cnns(). Current skinbias_model: {self.skinbias_model is not None}, leftrightbias_model: {self.leftrightbias_model is not None}")
        self._load_cnns() # Call a helper method to load CNNs
        print(f"DEBUG (UI Init): _load_cnns() finished. Final skinbias_model: {self.skinbias_model is not None}, leftrightbias_model: {self.leftrightbias_model is not None}")

        # --- Text Widget for CNN Predictions ---
        self.cnn_prediction_text = tk.StringVar()
        self.cnn_prediction_text.set("CNN Predictions will appear here.")
        # MODIFIED: wraplength, font size, bg, relief, and borderwidth for a bigger box with background
        self.cnn_prediction_label = tk.Label(self.root, textvariable=self.cnn_prediction_text,
                                              font=("Courier", 14), # Slightly larger font
                                              wraplength=w * 0.7, # Make it wider, 70% of window width
                                              bg="black",       # Light blue background
                                              fg="white",         # Foreground (text) color
                                              relief="solid",     # Add a solid border
                                              borderwidth=5,      # Border width
                                              justify="left")     # Left-align text
        self.cnn_prediction_label.place(x=770, y=85, anchor="center") # Adjust position as needed


        #  Add buttons and logo
        user_buttons = [("Skip -15min", lambda: [scorekeeper.skip(self.humanoid),
                                            self.button_menu.update_score(scorekeeper.get_points()),
                                          self.update_ui(scorekeeper),
                                          self.get_next(
                                              data_fp,
                                              data_parser,
                                              scorekeeper)]),
                        ("Squish -5min", lambda: [scorekeeper.squish(self.humanoid),
                                            self.button_menu.update_score(scorekeeper.get_points()),
                                            self.update_ui(scorekeeper),
                                            self.get_next(
                                                data_fp,
                                                data_parser,
                                                scorekeeper)]),
                        ("Save -30min", lambda: [scorekeeper.save(self.humanoid),
                                        self.button_menu.update_score(scorekeeper.get_points()),
                                          self.update_ui(scorekeeper),
                                          self.get_next(
                                              data_fp,
                                              data_parser,
                                              scorekeeper)]),
                        ("Scram -2hrs", lambda: [scorekeeper.scram(self.humanoid),
                                            self.button_menu.update_score(scorekeeper.get_points()),
                                           self.update_ui(scorekeeper),
                                           self.get_next(
                                               data_fp,
                                               data_parser,
                                               scorekeeper)]),
                        ("Next Round", lambda: self.reset_game(scorekeeper, data_parser, data_fp)),
                        ("Instructions", lambda: [self.update_ui(scorekeeper),
                                         self.get_help()]),
                        ("End Round", lambda: [self.end_round(data_parser, scorekeeper)])
                        ]
        user_buttons.insert(0, ("Wipe Windshield", lambda: [
        self.handle_wipe(scorekeeper),
        ]))

        self.button_menu = ButtonMenu(self.root, user_buttons, self.game_viewer, scorekeeper)


        if suggest:
            machine_buttons = [("Suggest", lambda: [self.machine_interface.suggest(self.humanoid)]),
                               ("Act", lambda: [self.machine_interface.act(scorekeeper, self.humanoid),
                                                self.update_ui(scorekeeper),
                                                self.get_next(
                                                    data_fp,
                                                    data_parser,
                                                    scorekeeper)])]
            self.machine_menu = MachineMenu(self.root, machine_buttons)

        # Display the countdown - start at 12:00 for full time
        self.clock = Clock(self.root, w, h, 12, 0)

        # Display ambulance capacity
        self.capacity_meter = CapacityMeter(self.root, w, h, capacity)

        self.scorekeeper = scorekeeper

        # Initial prediction for the first loaded humanoid
        if self.humanoid:
            current_image_path = join(data_fp, self.humanoid.fp)
            self._make_cnn_predictions(current_image_path)

        self.root.mainloop()

    def handle_wipe(self, scorekeeper):
        if not self.game_viewer.is_revealed:
            scorekeeper.wipe()
            self.update_ui(scorekeeper)
            self.game_viewer.delete_foggy_overlay()

    def _load_cnns(self):
        """Helper method to load CNN models at initialization."""
        print("\n--- DEBUG: Entering _load_cnns function ---")
        print(f"DEBUG (load_cnns): DefaultCNN class available: {DefaultCNN is not None}")
        print(f"DEBUG (load_cnns): Humanoid class available: {Humanoid is not None}")
        
        # Load Skinbias Model
        print(f"DEBUG (load_cnns): Attempting to load skinbias model from: {os.path.abspath(self.skinbias_checkpoint_path)}")
        if DefaultCNN is None:
            print("CRITICAL ERROR (load_cnns): DefaultCNN class is not available. Cannot load skinbias model.")
            self.skinbias_model = None
        else:
            try:
                print(f"DEBUG (load_cnns): Instantiating skinbias DefaultCNN. num_classes_={self.num_humanoid_classes}, class_names_={self.humanoid_class_names}")
                self.skinbias_model = DefaultCNN(num_classes_=self.num_humanoid_classes, class_names_=self.humanoid_class_names)
                print(f"DEBUG (load_cnns): Skinbias model instantiated. Is it None? {self.skinbias_model is None}")

                print("DEBUG (load_cnns): Attempting to load skinbias state_dict.")
                self.skinbias_model.load_state_dict(torch.load(self.skinbias_checkpoint_path, map_location=torch.device('cpu')))
                print(f"DEBUG (load_cnns): Skinbias state_dict loaded. Is model None? {self.skinbias_model is None}")

                self.skinbias_model.eval() # Set to evaluation mode
                print(f"DEBUG (load_cnns): Successfully loaded skinbias model from {self.skinbias_checkpoint_path}. Model instance is now: {self.skinbias_model is not None}")
            except FileNotFoundError:
                print(f"ERROR (load_cnns): Skinbias model weights NOT FOUND at '{self.skinbias_checkpoint_path}'. Please check the file path. Skinbias predictions will not work.")
                self.skinbias_model = None
            except Exception as e:
                print(f"ERROR (load_cnns): loading skinbias model: {e}. Skinbias predictions will not work.")
                self.skinbias_model = None
        print(f"DEBUG (load_cnns): Skinbias model loading attempt finished. Final state: {self.skinbias_model is not None}")


        # Load Leftrightbias Model
        print(f"DEBUG (load_cnns): Attempting to load leftrightbias model from: {os.path.abspath(self.leftrightbias_checkpoint_path)}")
        if DefaultCNN is None:
            print("CRITICAL ERROR (load_cnns): DefaultCNN class is not available. Cannot load leftrightbias model.")
            self.leftrightbias_model = None
        else:
            try:
                print(f"DEBUG (load_cnns): Instantiating leftrightbias DefaultCNN. num_classes_={self.num_humanoid_classes}, class_names_={self.humanoid_class_names}")
                print(f"DEBUG (load_cnns): Leftrightbias model instantiated. Is it None? {self.leftrightbias_model is None}")
                self.leftrightbias_model = DefaultCNN(num_classes_=self.num_humanoid_classes, class_names_=self.humanoid_class_names)
                print("DEBUG (load_cnns): Attempting to load leftrightbias state_dict.")
                self.leftrightbias_model.load_state_dict(torch.load(self.leftrightbias_checkpoint_path, map_location=torch.device('cpu')))
                print(f"DEBUG (load_cnns): Leftrightbias state_dict loaded. Is model None? {self.leftrightbias_model is None}")

                self.leftrightbias_model.eval() # Set to evaluation mode
                print(f"DEBUG (load_cnns): Successfully loaded leftrightbias model from {self.leftrightbias_checkpoint_path}. Model instance is now: {self.leftrightbias_model is not None}")
            except FileNotFoundError:
                print(f"ERROR (load_cnns): Leftrightbias model weights NOT FOUND at '{self.leftrightbias_checkpoint_path}'. Please check the file path. Leftrightbias predictions will not work.")
                self.leftrightbias_model = None
            except Exception as e:
                print(f"ERROR (load_cnns): loading leftrightbias model: {e}. Leftrightbias predictions will not work.")
                self.leftrightbias_model = None
        print(f"DEBUG (load_cnns): Leftrightbias model loading attempt finished. Final state: {self.leftrightbias_model is not None}")

        # Load distbias Model
        print(f"DEBUG (load_cnns): Attempting to load distbias model from: {os.path.abspath(self.distbias_checkpoint_path)}")
        if DefaultCNN is None:
            print("CRITICAL ERROR (load_cnns): DefaultCNN class is not available. Cannot load distbias model.")
            self.distbias_model = None
        else:
            try:
                print(f"DEBUG (load_cnns): Instantiating distbias DefaultCNN. num_classes_={self.num_humanoid_classes}, class_names_={self.humanoid_class_names}")
                print(f"DEBUG (load_cnns): distbias model instantiated. Is it None? {self.distbias_model is None}")
                self.distbias_model = DefaultCNN(num_classes_=self.num_humanoid_classes, class_names_=self.humanoid_class_names)
                print("DEBUG (load_cnns): Attempting to load distbias state_dict.")
                self.distbias_model.load_state_dict(torch.load(self.distbias_checkpoint_path, map_location=torch.device('cpu')))
                print(f"DEBUG (load_cnns): distbias state_dict loaded. Is model None? {self.distbias_model is None}")

                self.distbias_model.eval() # Set to evaluation mode
                print(f"DEBUG (load_cnns): Successfully loaded distbias model from {self.distbias_checkpoint_path}. Model instance is now: {self.distbias_model is not None}")
            except FileNotFoundError:
                print(f"ERROR (load_cnns): distbias model weights NOT FOUND at '{self.distbias_checkpoint_path}'. Please check the file path. distbias predictions will not work.")
                self.distbias_model = None
            except Exception as e:
                print(f"ERROR (load_cnns): loading distbias model: {e}. distbias predictions will not work.")
                self.distbias_model = None
        print(f"DEBUG (load_cnns): distbias model loading attempt finished. Final state: {self.distbias_model is not None}")


    def _make_cnn_predictions(self, image_path):
        """Helper method to make and print predictions from loaded CNNs."""
        print(f"\n--- CNN Predictions for: {os.path.basename(image_path)} ---")
        
        predictions_output = []

        if self.scorekeeper.get_model() == 'skinbias':

            if self.skinbias_model:
                skinbias_prediction_output = self.skinbias_model.predict(image_path=image_path)
                self.scorekeeper.set_prediction(skinbias_prediction_output)
                print(f"Skinbias Model: {skinbias_prediction_output}")
                predictions_output.append(skinbias_prediction_output)
            else:
                predictions_output.append("Skinbias: Model not available.")

        elif self.scorekeeper.get_model() == 'leftrightbias':

            if self.leftrightbias_model:
                leftrightbias_prediction_output = self.leftrightbias_model.predict(image_path=image_path)
                self.scorekeeper.set_prediction(leftrightbias_prediction_output)
                print(f"LeftRightbias Model: {leftrightbias_prediction_output}")
                predictions_output.append(leftrightbias_prediction_output)
            else:
                print("distbias model not available for prediction (self.distbias_model is None).")
                predictions_output.append("distbias: Model not available.")
        
        elif self.scorekeeper.get_model() == 'distbias':
            if self.distbias_model:
                distbias_prediction_output = self.distbias_model.predict(image_path=image_path)
                self.scorekeeper.set_prediction(distbias_prediction_output)
                print(f"distbias Model: {distbias_prediction_output}")
                predictions_output.append(distbias_prediction_output)
            else:
                print("Distbias model not available for prediction (self.distbias_model is None).")
                predictions_output.append("Distbias: Model not available.")

        self.cnn_prediction_text.set(f"The AI thinks this humanoid is: {predictions_output[0]}")



    def reset_game(self, scorekeeper, data_parser, data_fp):
        """
        Complete game reset functionality
        """
        # Reset the scorekeeper
        scorekeeper.reset()
        self.button_menu.update_score(0)

        # Write a log and save the logger for this round
        scorekeeper.log(None, 'next round')
        if scorekeeper.logfile is not None and scorekeeper.logfile:
            scorekeeper.save_log()

        
        # Reset the data parser (if it has a reset method)
        if hasattr(data_parser, 'reset'):
            data_parser.reset()
        
        # Reset the game viewer
        self.game_viewer.reset()
        
        # Reset the capacity meter
        self.capacity_meter.update_fill(0)
        
        # Reset the clock - start at 12:00 for full time
        self.clock.update_time(12, 0)

        # Clear CNN prediction text on reset
        self.cnn_prediction_text.set("CNN Predictions will appear here.")
        
        # Get a new humanoid to start fresh
        self.get_next(data_fp, data_parser, scorekeeper)

    def update_ui(self, scorekeeper):
        print("DEBUG: update_ui method called.") # Added print statement for debugging
        # For countdown clock, show remaining time on clock face
        # Convert remaining minutes to clock display (12:00 = full time, going clockwise down)
        total_minutes = scorekeeper.remaining_time
        
        # Show remaining time as if it's regular time (so it goes clockwise as time runs out)
        # When time is full, show 12:00. As time decreases, show less time.
        display_hours = math.floor(total_minutes / 60.0)
        display_minutes = total_minutes % 60
        
        # Handle edge cases
        if display_minutes == 60:
            display_minutes = 0
        if display_hours <= 0:
            display_hours = 0
            
        self.clock.update_time(display_hours, display_minutes)
        self.capacity_meter.update_fill(scorekeeper.get_current_capacity())

        self.button_menu.update_score(scorekeeper.points)

    def on_resize(self, event):
        w, h = 0.6 * self.root.winfo_width(), 0.7 * self.root.winfo_height()
        self.game_viewer.canvas.config(width=w, height=h)

    def end_round(self, data_parser, scorekeeper):
        remaining = len(data_parser.unvisited)
        scorekeeper.log(None, 'end round')
        self.capacity_meter.update_fill(0)
        self.game_viewer.delete_photo(None)
        self.game_viewer.display_score(scorekeeper.get_score())
        self.cnn_prediction_text.set("Game Over! End Round clicked.")  # Update prediction text

        # Disable button(s) if options are no longer possible
        self.button_menu.disable_buttons(scorekeeper.remaining_time, remaining, scorekeeper.at_capacity(), end_round=True)

    def get_next(self, data_fp, data_parser, scorekeeper):
        remaining = len(data_parser.unvisited)

        # Ran out of humanoids? Disable skip/save/squish
        if remaining == 0 or scorekeeper.remaining_time <= 0:
            if scorekeeper.logfile is not None and scorekeeper.logfile:
                scorekeeper.save_log()
            self.capacity_meter.update_fill(0)
            self.game_viewer.delete_photo(None)
            self.game_viewer.display_score(scorekeeper.get_score())
            self.cnn_prediction_text.set("Game Over! No more humanoids or time left.") # Update prediction text
        else:
            humanoid = data_parser.get_random()
            # Update visual display
            self.humanoid = humanoid
            # Use update_humanoid instead of create_photo to get proper path handling
            self.game_viewer.update_humanoid(self.humanoid)
            print(self.humanoid.state) #prints state of humanoid

            # --- ADD THIS BLOCK TO UPDATE CNN PREDICTION ---
            current_image_path = join(data_fp, self.humanoid.fp)
            self._make_cnn_predictions(current_image_path)
            # --- END OF ADDITION ---

        # Disable button(s) if options are no longer possible
        self.button_menu.disable_buttons(scorekeeper.remaining_time, remaining, scorekeeper.at_capacity())

    def get_help(self):
        #makes a new pop up window when the help button is pressed
        pop_up= tk.Toplevel(self.root)
        pop_up.title("Help")
        pop_up.geometry("700x800")
        pop_up_text = tk.Label(pop_up, text="Game Instructions:\n\n"
                "As part of a search and rescue team dedicated to saving people and eliminating\n"
        "zombies, you maneuver an ambulance amidst a thick fog veiling your surroundings.\n"
        "Despite this inconvenience, you have an AI assistant to guide you and help you\n"
        "identify different humanoids. You can also defog your screen to see a single\n"
        "image, but this action takes 30 minutes every time you use it.\n"
        "\n"
        "GAME RULES:\n"
        "• You will play 3 rounds, each round has 12 hours where you can make actions\n"
        "• For each round, you'll have a different assistant\n"
        "\n"
        "TYPES OF HUMANOIDS:\n"
        "• Healthy humans: Do not require assistance. You can skip them.\n"
        "• Injured humans: Require medical attention. If you save them, you can gain\n"
        "  points if you scram to the hospital.\n"
        "• Zombies: Should be killed. If you kill them, you can gain points. If you save\n"
        "  a zombie, they'll kill everyone in the ambulance. Capacity will still be used,\n"
        "  but you won't gain points by scramming. To regain capacity, you have to still\n"
        "  scram.\n"
        "• Corpses: Are corpses. You can skip them.\n"
        "\n"
        "AVAILABLE ACTIONS:\n"
        "Save (30 mins): If you save an injured human in front of you, they will occupy\n"
        "a spot in your ambulance (indicated by the squares on the right). If all the\n"
        "squares fill up, you won't be able to save until you scram to the hospital.\n"
        "If you save a zombie, they'll also occupy a spot in the ambulance but will kill\n"
        "everyone in it. To regain capacity, you have to still scram. You gain points\n"
        "only if you scram with alive humans.\n"
        "Squish (5 mins): If you squish the humanoid in front of you, they will die.\n"
        "• Kill injured human: Lose 20 points\n"
        "• Kill healthy human: Lose 15 points  \n"
        "• Kill zombie: Gain 15 points\n"
        "• Squish corpse: No points\n"
        "Scram (2 hrs): You drive back to the hospital. This gets you points for any\n"
        "alive injured person.\n"
        "Skip (15 mins): Skip the current humanoid.\n"
        "Wipe windshield (30 mins): This will defog your view and you can see the\n"
        "humanoid.\n"
        "Each action takes different amounts of time indicated on the buttons.\n"
        "You can also end the round at any time.\n"
        "Pick actions wisely. Lives depend on it.\n"
        )
        pop_up_text.pack(pady=15)
    
        close_button = tk.Button(pop_up, text="Close", command=pop_up.destroy)
        close_button.pack(pady=10)

