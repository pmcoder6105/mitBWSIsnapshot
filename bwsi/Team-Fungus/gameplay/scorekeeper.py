from gameplay.enums import ActionCost, ActionState
import pandas as pd

MAP_ACTION_STR_TO_INT = {s.value: i for i, s in enumerate(ActionState)}
MAP_ACTION_INT_TO_STR = [s.value for s in ActionState]

class ScoreKeeper(object):
    def __init__(self, shift_len, capacity):
        self.shift_len = int(shift_len)  # minutes
        self.capacity = capacity

        self.actions = 4
        self.logger = []
        self.all_logs = []
        self.round_id = 0
        self.logfile = ''
        self.assigned_model = 'distbias' #change later for randomized
        self.reset()
        self.all_logs.append(self.logger)
        self.logger = []
        self.points = 0
        self.prediction = None

    def reset(self):
        self.ambulance = {
            "zombie": 0,
            "injured": 0,
            "healthy": 0
        }
        self.scorekeeper = {
            "killed": 0,
            "saved": 0,
        }
        self.points = 0
        self.remaining_time = int(self.shift_len)
        self.round_id = self.round_id + 1
        self.set_model()
        self.prediction = None
 #       self.all_logs.append(self.logger)
 #       self.logger = []

    def log(self, humanoid, action):
        self.logger.append({
            "round_id": self.round_id,
            "model": self.get_model(),
            "humanoid_class": humanoid.state if humanoid is not None else None,
            "humanoid_fp": humanoid.fp if humanoid is not None else None,
            "prediction": self.prediction,
            "action": action,
            "remaining_time": self.remaining_time,
            "capacity": self.get_current_capacity(),
        })

    def save_log(self):
        if self.logger not in self.all_logs:
            self.all_logs.append(self.logger)
        logs = []
        for i, log in enumerate(self.all_logs):
            log = pd.DataFrame(log)
#            log['local_run_id'] = self.round_id
            logs.append(log)
        logs = pd.concat(logs, ignore_index=True)
        logs.to_csv(self.logfile)

    def save(self, humanoid):
        self.remaining_time -= ActionCost.SAVE.value
        self.log(humanoid, 'save')
        if humanoid.is_zombie():
            self.ambulance["zombie"] += 1
        elif humanoid.is_injured():
            self.ambulance["injured"] += 1
        else:
            self.ambulance["healthy"] += 1

    def squish(self, humanoid):
    # If the humanoid is a corpse, do nothing
        self.remaining_time -= ActionCost.SQUISH.value
        self.log(humanoid, 'squish')

        if humanoid.is_corpse():
            return

        if humanoid.is_zombie():
            self.points += 15
        elif humanoid.is_injured():
            self.points -= 20
        else:
        # Human
            self.points -= 15


    def skip(self, humanoid):
        if humanoid.is_injured():
            self.points -= 5
            self.scorekeeper["killed"] += 1

        self.remaining_time -= ActionCost.SKIP.value
        self.log(humanoid, 'skip')

    def scram(self, humanoid=None):

        self.remaining_time -= ActionCost.SCRAM.value
        if humanoid:
            self.log(humanoid, 'scram')

        if self.ambulance["zombie"] > 0:
            # Penalty for saving zombies (no points rewarded)
            self.scorekeeper["killed"] += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            self.points += 20 * self.ambulance["injured"]
            self.scorekeeper["saved"] += self.ambulance["injured"] + self.ambulance["healthy"]

        self.ambulance = {
            "zombie": 0,
            "injured": 0,
            "healthy": 0
        }

    def wipe(self):
        self.remaining_time -= ActionCost.WIPE.value
        self.log(None, "wipe")

    def available_action_space(self):
        action_dict = {s.value: True for s in ActionState}
        if self.remaining_time <= 0:
            action_dict['save'] = False
            action_dict['squish'] = False
            action_dict['skip'] = False
        if self.at_capacity():
            action_dict['save'] = False
        return [action_dict[s.value] for s in ActionState]

    def set_prediction(self, prediction):
        self.prediction = prediction

    def set_model(self):
        if(self.round_id%3 == 0):
            self.assigned_model = 'distbias'
        if(self.round_id%3 == 1):
            self.assigned_model = 'skinbias'
        if(self.round_id%3 == 2):
            self.assigned_model = 'leftrightbias'


    def map_do_action(self, idx, humanoid):
        if idx == 0:
            if self.remaining_time <= 0 or self.at_capacity():
                return False
            self.save(humanoid)
        elif idx == 1:
            if self.remaining_time <= 0:
                return False
            self.squish(humanoid)
        elif idx == 2:
            if self.remaining_time <= 0:
                return False
            self.skip(humanoid)
        elif idx == 3:
            self.scram(humanoid)
        else:
            raise ValueError("action index range exceeded")
        return True

    def get_cumulative_reward(self):
        killed = self.scorekeeper["killed"]
        saved = self.scorekeeper["saved"]
        if self.ambulance["zombie"] > 0:
            killed += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            saved += self.ambulance["injured"] + self.ambulance["healthy"]
        return saved - killed

    def get_current_capacity(self):
        return sum(self.ambulance.values())

    def at_capacity(self):
        return self.get_current_capacity() >= self.capacity

    def get_score(self):
        self.scram()
        return self.scorekeeper

    def get_points(self):
        return self.points
    
    def get_model(self):
        return self.assigned_model

    @staticmethod
    def get_action_idx(class_string):
        return MAP_ACTION_STR_TO_INT[class_string]

    @staticmethod
    def get_action_string(class_idx):
        return MAP_ACTION_INT_TO_STR[class_idx]

    @staticmethod
    def get_all_actions():
        return MAP_ACTION_INT_TO_STR
