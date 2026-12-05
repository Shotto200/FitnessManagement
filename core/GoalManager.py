from enum import Enum
from datetime import datetime, timedelta
from collections import defaultdict
from .Error import ErrorInputString

# GoalManager.py
# This module defines classes and logic for goal tracking in the fitness system.

class GoalType(Enum):
    """Enumeration for different types of fitness goals."""
    CALORIES_BURN = 1
    DISTANCE_RUN = 2
    WEIGHT_LIFT = 3
    STEPS_TAKEN = 4
    ACTIVE_MINUTES = 5
    FLOORS_CLIMBED = 6
    WATER_INTAKE = 7
    SLEEP_HOURS = 8

    @property
    def units(self):
        """Return the units associated with each goal type."""
        return {
            GoalType.CALORIES_BURN: "kcal",
            GoalType.DISTANCE_RUN: "km",
            GoalType.WEIGHT_LIFT: "kg",
            GoalType.STEPS_TAKEN: "steps",
            GoalType.ACTIVE_MINUTES: "minutes",
            GoalType.FLOORS_CLIMBED: "floors",
            GoalType.WATER_INTAKE: "liters",
            GoalType.SLEEP_HOURS: "hours"
        }[self]

class ReportPeriod(Enum):
    """Enumeration for report periods (daily, weekly)."""
    DAILY = 1
    WEEKLY = 2

class Goal:
    """Represents a single fitness goal with progress tracking."""
    def __init__(self, goal_type, target_value, end_date):
        self.goal_type = goal_type
        self.target_value = target_value
        self.start_date = datetime.now().date()
        self.end_date = end_date
        self.progress_log = []  # List of tuples: (datetime, value)

    def log_progress(self, value, date=None):
        """Log progress for this goal."""
        if date is None:
            date = datetime.now()
        self.progress_log.append((date, value))

    def current_progress(self):
        """Sum all progress values within the goal period."""
        total = sum(val for dt, val in self.progress_log
                    if self.start_date <= dt.date() <= self.end_date)
        return total

    def progress_percentage(self):
        """Return the percentage of the goal completed."""
        return min(100, (self.current_progress() / self.target_value) * 100)

    def as_dict(self):
        """Return a dictionary representation of the goal."""
        return {
            "goal_type": self.goal_type,
            "target_value": self.target_value,
            "current_progress": self.current_progress(),
            "units": self.goal_type.units,
            "progress_percentage": self.progress_percentage(),
            "start_date": self.start_date,
            "end_date": self.end_date
        }

class GoalManager:
    """Manages all fitness goals and provides methods for setting, logging, and reporting progress."""
    def __init__(self):
        self.goals = []

    def set_goal(self, goal_type, target_value, end_date):
        """Set a new goal and return its dictionary representation."""
        goal = Goal(goal_type, target_value, end_date)
        self.goals.append(goal)
        return goal.as_dict()

    def log_progress(self, goal_type, value, date=None):
        """Log progress for a specific goal type."""
        for goal in self.goals:
            if goal.goal_type == goal_type and goal.start_date <= (date or datetime.now()).date() <= goal.end_date:
                goal.log_progress(value, date)
                return True
        return False

    def get_progress(self):
        """Return a list of dicts for all goals (for progress display)."""
        return [goal.as_dict() for goal in self.goals]

    def get_report(self, period=ReportPeriod.DAILY):
        """Return a report of progress for all goals over the specified period."""
        now = datetime.now().date()
        report = defaultdict(float)
        for goal in self.goals:
            for dt, val in goal.progress_log:
                if period == ReportPeriod.DAILY and dt.date() == now:
                    report[goal.goal_type] += val
                elif period == ReportPeriod.WEEKLY and (now - dt.date()).days < 7:
                    report[goal.goal_type] += val
        # Return a list of dicts for GUI display
        return [
            {
                "goal_type": goal_type,
                "total": total,
                "units": goal_type.units
            }
            for goal_type, total in report.items()
        ]
    
    def check_positive_float(x):
        """Validate that x is a non-negative float."""
        if x is None:
            raise ErrorInputString("Progress value must be non-negative")
        if type(x) != float:
            raise ErrorInputString("Progress value must be a number")
        if x < 0:
            raise ErrorInputString("Progress value must be non-negative")
        return x
    
    def check_date(x):
        """Validate that x is a string representing a future date."""
        if x is None:
            raise ErrorInputString("Date must be non-negative")
        if type(x) != str:
            raise ErrorInputString("Date must be a string")
        if datetime.strptime(x, "%Y-%m-%d").date() < datetime.now().date():
            raise ErrorInputString("Date must be in the future")
        return datetime.strptime(x, "%Y-%m-%d").date()
    @staticmethod
    def get_input_steps():
        """Returns the input steps for setting a goal."""
        return [
            {
                "label": "Goal Type",
                "key": "goal_type",
                "type": "enum",
                "container": {
                    "class": GoalType,
                    "atleast": 1,
                    "atmost": 1
                }
            },
            {
                "label": "Target Value",
                "key": "target_value",
                "type": "float",
                "validate": GoalManager.check_positive_float
            },
            {
                "label": "End Date (YYYY-MM-DD)",
                "key": "end_date",
                "type": "str",
                "validate": GoalManager.check_date
            }
        ]

    @staticmethod
    def get_output_steps(goals):
        """Returns the output steps for displaying goal progress."""
        return [
            {
                "label": "Goal Progress",
                "type": "list",
                "container": {
                    "items": goals,
                    "show": lambda x: f"{x['goal_type'].name}: {x['current_progress']}/{x['target_value']} {x['units']} ({x['progress_percentage']:.1f}%)",
                    "optional": {
                        "type": "bar",
                        "label": "Progress",
                        "target": lambda x: x['target_value'],
                        "current": lambda x: x['current_progress'],
                        "units": lambda x: x['units']
                    }
                }
            }
        ]

# Example of how a GUI might use this:
def main():
    gm = GoalManager()
    today = datetime.now().date()
    week_later = today + timedelta(days=7)

    # Set goals (GUI would call this when a user sets a goal)
    gm.set_goal(GoalType.CALORIES_BURN, 2000, week_later)
    gm.set_goal(GoalType.DISTANCE_RUN, 10, week_later)

    # Log progress (GUI would call this when a user logs progress)
    gm.log_progress(GoalType.CALORIES_BURN, 300)
    gm.log_progress(GoalType.DISTANCE_RUN, 2)

    # Get progress for display (GUI would call this to update progress bars, etc.)
    progress = gm.get_progress()
    for goal in progress:
        print(goal)  # The GUI would display this data

    # Get reports for display
    daily_report = gm.get_report(ReportPeriod.DAILY)
    weekly_report = gm.get_report(ReportPeriod.WEEKLY)
    print("Daily report:", daily_report)
    print("Weekly report:", weekly_report)

if __name__ == "__main__":
    main()
