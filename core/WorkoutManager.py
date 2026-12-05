from enum import Enum
from datetime import datetime
from .Error import ErrorInputString

# WorkoutManager.py
# This module defines classes and logic for workout tracking in the fitness system.

class ExerciseType(Enum):
    """Enumeration for different types of exercises."""
    RUNNING = 1
    CYCLING = 2
    SWIMMING = 3
    WEIGHTLIFTING = 4
    YOGA = 5
    OTHER = 6

    @property
    def units(self):
        """Return the units associated with each exercise type."""
        return {
            ExerciseType.RUNNING: "km",
            ExerciseType.CYCLING: "km",
            ExerciseType.SWIMMING: "meters",
            ExerciseType.WEIGHTLIFTING: "kg",
            ExerciseType.YOGA: "minutes",
            ExerciseType.OTHER: "minutes"
        }[self]

class WorkoutLog:
    """Represents a single workout entry with type, duration, calories, date, notes, goal, and value."""
    def __init__(self, workout_id, exercise_type, duration, calories_burned, date_time=None, notes="", goal=None, value=None):
        self.id = workout_id
        self.exercise_type = exercise_type
        self.duration = duration  # in minutes
        self.calories_burned = calories_burned
        self.date_time = date_time or datetime.now()
        self.notes = notes
        self.goal = goal
        self.value = value  # e.g. distance, weight, etc.

    def as_dict(self):
        """Return a dictionary representation of the workout log."""
        return {
            "id": self.id,
            "exercise_type": self.exercise_type,
            "exercise_type_name": self.exercise_type.name,
            "units": self.exercise_type.units,
            "duration": self.duration,
            "calories_burned": self.calories_burned,
            "date_time": self.date_time,
            "notes": self.notes,
            "goal": self.goal,
            "value": self.value
        }

class WorkoutManager:
    """Manages all workout logs and provides methods for logging, editing, deleting, and summarizing workouts."""
    def __init__(self):
        self.workouts = []
        self._id_counter = 1  # Instance variable, resets for each user

    def log_workout(self, exercise_type, duration, calories_burned, date_time=None, notes="", goal=None, value=None):
        """Log a new workout and return its dictionary representation."""
        workout = WorkoutLog(self._id_counter, exercise_type, duration, calories_burned, date_time, notes, goal, value)
        self.workouts.append(workout)
        self._id_counter += 1
        return workout.as_dict()

    def get_workouts(self, date=None, exercise_type=None, goal=None):
        """Return a list of workout logs filtered by date, exercise type, and/or goal."""
        filtered = self.workouts
        if date:
            filtered = [w for w in filtered if w.date_time.date() == date]
        if exercise_type:
            filtered = [w for w in filtered if w.exercise_type == exercise_type]
        if goal:
            filtered = [w for w in filtered if w.goal == goal]
        return [w.as_dict() for w in filtered]

    def edit_workout(self, workout_id, **kwargs):
        """Edit an existing workout by ID. Returns True if successful."""
        for workout in self.workouts:
            if workout.id == workout_id:
                for key, value in kwargs.items():
                    if hasattr(workout, key):
                        setattr(workout, key, value)
                return True
        return False

    def delete_workout(self, workout_id):
        """Delete a workout by ID and reissue IDs to maintain sequential order."""
        for i, workout in enumerate(self.workouts):
            if workout.id == workout_id:
                del self.workouts[i]
                self._reissue_ids()
                return True
        return False

    def _reissue_ids(self):
        """Reissues IDs to maintain sequential order after deletion."""
        for i, workout in enumerate(self.workouts, start=1):
            workout.id = i
        self._id_counter = len(self.workouts) + 1

    def check_positive_type(x, type_t, err_msg):
        """Validate that x is of type type_t and positive."""
        if x and type(x) == type_t and x > 0:
            return x
        else:
            raise ErrorInputString(err_msg)

    @staticmethod
    def get_input_steps():
        """Returns the input steps for logging a workout."""
        return [
            {
                "label": "Exercise Type",
                "key": "exercise_type",
                "type": "enum",
                "container": {
                    "class": ExerciseType,
                    "atleast": 1,
                    "atmost": 1
                }
            },
            {
                "label": "Duration (minutes)",
                "key": "duration",
                "type": "int",
                "validate": lambda x: WorkoutManager.check_positive_type(x, int, "Duration must be positive")
            },
            {
                "label": "Calories Burned",
                "key": "calories_burned",
                "type": "int",
                "validate": lambda x: WorkoutManager.check_positive_type(x, int, "Calories must be positive")
            },
            {
                "label": "Notes",
                "key": "notes",
                "type": "str",
                "validate": lambda x: x
            },
            {
                "label": "Value (distance/weight/etc)",
                "key": "value",
                "type": "float",
                "validate": lambda x: WorkoutManager.check_positive_type(x, float, "Value must be positive")
            }
        ]

    @staticmethod
    def get_output_steps(workouts):
        """Returns the output steps for displaying workout history."""
        return [
            {
                "label": "Workout History",
                "type": "list",
                "container": {
                    "items": workouts,
                    "show": lambda x: (
                        f"ID: {x['id']}\n"
                        f"Exercise: {x['exercise_type_name']} ({x['units']})\n"
                        f"Duration: {x['duration']} minutes\n"
                        f"Calories Burned: {x['calories_burned']}\n"
                        f"Date: {x['date_time']}\n"
                        f"Goal: {x['goal']}\n"
                        f"Value: {x['value']}\n"
                        f"Notes: {x['notes']}"
                    ),
                    "optional": {
                        "filter": {
                            1: ("date_time", lambda x, y: (x.date() if hasattr(x, 'date') else x) == y),
                            2: ("exercise_type_name", lambda x, y: x == y),
                        }
                    }
                },
            }
        ]

# Example of how a GUI might use this:
def main():
    wm = WorkoutManager()
    wm.log_workout(ExerciseType.RUNNING, 30, 300, notes="Morning run", value=5.0)
    wm.log_workout(ExerciseType.WEIGHTLIFTING, 45, 400, notes="Upper body", goal="Strength", value=80)
    wm.log_workout(ExerciseType.YOGA, 60, 200, notes="Relaxing session")

    # Get all workouts for display
    all_workouts = wm.get_workouts()
    print("All workouts:")
    for w in all_workouts:
        print(w)

    # Filter by exercise type
    filtered = wm.get_workouts(exercise_type=ExerciseType.WEIGHTLIFTING)
    print("\nFiltered (WEIGHTLIFTING):")
    for w in filtered:
        print(w)

    # Edit a workout
    edit_success = wm.edit_workout(2, duration=50, notes="Extended session", value=85)
    print("\nEdit success:", edit_success)

    # Delete a workout
    delete_success = wm.delete_workout(1)
    print("Delete success:", delete_success)

    # Get all workouts after deletion
    print("\nAll workouts after deletion:")
    for w in wm.get_workouts():
        print(w)

if __name__ == "__main__":
    main()
