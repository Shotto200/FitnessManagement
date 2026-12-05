from enum import Enum
from datetime import datetime
from collections import defaultdict
from .Error import ErrorInputString


# NutritionManager.py
# This module defines classes and logic for meal/nutrition tracking in the fitness system.

class MealType(Enum):
    """Enumeration for different types of meals."""
    BREAKFAST = 1
    LUNCH = 2
    DINNER = 3
    SNACK = 4


class MacronutrientType(Enum):
    """Enumeration for macronutrient categories."""
    PROTEIN = 1
    CARBS = 2
    FATS = 3


class MealLog:
    """Represents a single meal entry with type, time, calories, macros, and description."""
    def __init__(self, meal_type, time_eaten, calories, macronutrients, description=""):
        self.meal_type = meal_type
        # Convert time_eaten to datetime object if it's a string
        if isinstance(time_eaten, str):
            # If time is in HH:MM format, combine with today's date
            if len(time_eaten) == 5:  # HH:MM format
                today = datetime.now().date()
                self.time_eaten = datetime.combine(today, datetime.strptime(time_eaten, "%H:%M").time())
            else:
                self.time_eaten = datetime.strptime(time_eaten, "%Y-%m-%d %H:%M")
        else:
            self.time_eaten = time_eaten
        self.calories = calories
        self.macronutrients = macronutrients  # dict of MacronutrientType to float
        self.description = description

    def as_dict(self):
        """Return a dictionary representation of the meal log."""
        return {
            "meal_type": self.meal_type,
            "meal_type_name": self.meal_type.name,
            "time_eaten": self.time_eaten,
            "calories": self.calories,
            "macronutrients": {
                macro.name: amount for macro, amount in self.macronutrients.items()
            },
            "description": self.description,
        }


class NutritionManager:
    """Manages all meal logs and provides methods for logging, filtering, and summarizing meals."""
    def __init__(self):
        self.meal_logs = []

    def log_meal(self, meal_type, time_eaten, calories, macronutrients, description=""):
        """Log a new meal and return its dictionary representation."""
        meal = MealLog(meal_type, time_eaten, calories, macronutrients, description)
        self.meal_logs.append(meal)
        return meal.as_dict()

    def get_meal_history(self, date=None, meal_type=None):
        """Return a list of meal logs filtered by date and/or meal type."""
        filtered = self.meal_logs
        if date:
            filtered = [m for m in filtered if m.time_eaten.date() == date]
        if meal_type:
            filtered = [m for m in filtered if m.meal_type == meal_type]
        return [m.as_dict() for m in filtered]

    def get_totals_for_day(self, date):
        """Return total calories and macronutrients for a given day."""
        total_calories = 0
        macro_totals = defaultdict(float)
        for meal in self.meal_logs:
            if meal.time_eaten.date() == date:
                total_calories += meal.calories
                for macro, amount in meal.macronutrients.items():
                    macro_totals[macro] += amount
        
        # Ensure all macronutrients are present with default value of 0
        return {
            "date": date,
            "total_calories": total_calories,
            "macronutrients": {
                macro.name: macro_totals.get(macro, 0.0) for macro in MacronutrientType
            },
        }

    def get_totals_for_week(self, year, week_number):
        """Return total calories and macronutrients for a given week."""
        total_calories = 0
        macro_totals = defaultdict(float)
        for meal in self.meal_logs:
            meal_year, meal_week, _ = meal.time_eaten.isocalendar()
            if meal_year == year and meal_week == week_number:
                total_calories += meal.calories
                for macro, amount in meal.macronutrients.items():
                    macro_totals[macro] += amount
        return {
            "year": year,
            "week": week_number,
            "total_calories": total_calories,
            "macronutrients": {
                macro.name: amount for macro, amount in macro_totals.items()
            },
        }

    def get_totals_for_month(self, year, month):
        """Return total calories and macronutrients for a given month."""
        total_calories = 0
        macro_totals = defaultdict(float)
        for meal in self.meal_logs:
            if meal.time_eaten.year == year and meal.time_eaten.month == month:
                total_calories += meal.calories
                for macro, amount in meal.macronutrients.items():
                    macro_totals[macro] += amount
        return {
            "year": year,
            "month": month,
            "total_calories": total_calories,
            "macronutrients": {
                macro.name: amount for macro, amount in macro_totals.items()
            },
        }

    def get_nutrition_advice(self):
        """Return nutrition advice based on logged meals."""
        if not self.meal_logs:
            return {"advice": ["No meals logged yet. Please log meals to get advice."]}

        total_calories = sum(meal.calories for meal in self.meal_logs)
        macro_totals = defaultdict(float)
        for meal in self.meal_logs:
            for macro, amount in meal.macronutrients.items():
                macro_totals[macro] += amount

        advice = []
        # Provide advice based on calorie and macronutrient totals
        if total_calories > 2500:
            advice.append("Consider reducing your calorie intake.")
        elif total_calories < 1500:
            advice.append("You may need to eat more to meet your energy needs.")

        if macro_totals[MacronutrientType.PROTEIN] < 50:
            advice.append("Increase your protein intake for muscle maintenance.")
        if macro_totals[MacronutrientType.CARBS] > 300:
            advice.append(
                "Consider lowering your carbohydrate intake if your goal is weight loss."
            )
        if macro_totals[MacronutrientType.FATS] > 70:
            advice.append("Limit your fat intake for better heart health.")

        if not advice:
            advice.append("Your nutrition looks balanced. Keep it up!")

        return {
            "total_calories": total_calories,
            "macronutrients": {
                macro.name: amount for macro, amount in macro_totals.items()
            },
            "advice": advice,
        }
    
    def check_goal_val(x, type_t, err_msg):
        """Validate that x is of type type_t and non-negative."""
        if x and type(x) == type_t and x >= 0:
            return x
        else:
            raise ErrorInputString(err_msg)
        
    def check_time_eaten(x):
        time = None
        try:
            time = datetime.strptime(x, "%H:%M")
        except ValueError:
            raise ErrorInputString("Time must be in HH:MM format")

        if time:
            # take the current date and combine with the time
            return datetime.combine(datetime.now().date(), time.time())

    @staticmethod
    def get_input_steps():
        """Returns the input steps for logging a meal."""
        return [
            {
                "label": "Meal Type",
                "key": "meal_type",
                "type": "enum",
                "container": {"class": MealType, "atleast": 1, "atmost": 1},
            },
            {"label": "Time Eaten", "key": "time_eaten", "type": "time", "validate": NutritionManager.check_time_eaten},
            {
                "label": "Calories",
                "key": "calories",
                "type": "int",
                "validate": lambda x: NutritionManager.check_goal_val(x, int, "Calories must be positive"),
            },
            {
                "label": "Protein (g)",
                "key": "protein",
                "type": "float",
                "validate": lambda x: NutritionManager.check_goal_val(x, float, "Protein must be non-negative"),
            },
            {
                "label": "Carbs (g)",
                "key": "carbs",
                "type": "float",
                "validate": lambda x: NutritionManager.check_goal_val(x, float, "Carbs must be non-negative"),
            },
            {
                "label": "Fats (g)",
                "key": "fats",
                "type": "float",
                "validate": lambda x: NutritionManager.check_goal_val(x, float, "Fats must be non-negative"),
            },
            {"label": "Description", "key": "description", "type": "str"},
        ]

    @staticmethod
    def get_output_steps(meals):
        """Returns the output steps for displaying meal history."""
        return [
            {
                "label": "Meal History",
                "type": "list",
                "container": {
                    "items": meals,
                    "show": lambda x: f"{x['meal_type_name']} - {x['calories']} cal, {x['macronutrients']['PROTEIN']}g protein, {x['macronutrients']['CARBS']}g carbs, {x['macronutrients']['FATS']}g fats, Description: {x['description']}, Time: {x['time_eaten']}",
                    "optional": {
                        "filter": {
                            1: ("time_eaten", lambda x, y: x.date() == y),
                            2: ("meal_type_name", lambda x, y: x == y),
                        }
                    }
                },
            }
        ]


# Example of how a GUI might use this:
def main():
    nm = NutritionManager()
    nm.log_meal(
        meal_type=MealType.BREAKFAST,
        time_eaten=datetime(2025, 5, 17, 8, 0),
        calories=400,
        macronutrients={
            MacronutrientType.PROTEIN: 20,
            MacronutrientType.CARBS: 50,
            MacronutrientType.FATS: 10,
        },
        description="Oatmeal with milk and banana",
    )
    nm.log_meal(
        meal_type=MealType.LUNCH,
        time_eaten=datetime(2025, 5, 17, 13, 0),
        calories=600,
        macronutrients={
            MacronutrientType.PROTEIN: 30,
            MacronutrientType.CARBS: 70,
            MacronutrientType.FATS: 20,
        },
        description="Chicken rice bowl",
    )

    # Get meal history for display
    history = nm.get_meal_history()
    print("Meal history:")
    for meal in history:
        print(meal)

    # Get today's totals
    today_totals = nm.get_totals_for_day(datetime(2025, 5, 17).date())
    print("Today's totals:", today_totals)

    # Get nutrition advice for display
    advice = nm.get_nutrition_advice()
    print("Advice:", advice)


if __name__ == "__main__":
    main()
