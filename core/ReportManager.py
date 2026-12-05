from datetime import datetime, timedelta
from enum import Enum
from .WorkoutManager import WorkoutManager
from .NutritionManager import NutritionManager
from .GoalManager import GoalManager
from .Error import ErrorInputString

class ReportType(Enum):
    """Enum for different types of reports that can be generated."""
    FITNESS = 1
    NUTRITION = 2
    PERFORMANCE = 3

class ReportManager:
    def __init__(self):
        self.workout_manager = WorkoutManager()
        self.nutrition_manager = NutritionManager()
        self.goal_manager = GoalManager()

    def workout_manager(self):
        return self.workout_manager

    def nutrition_manager(self):
        return self.nutrition_manager

    def goal_manager(self):
        return self.goal_manager

    def generate_fitness_report(self, date=None):
        """
        Returns a summary of the user's fitness activities:
        - Total workouts
        - Total calories burned
        - Workout types breakdown
        - Progress towards fitness goals
        """
        workouts = self.workout_manager.get_workouts(date=date)
        total_workouts = len(workouts)
        total_calories_burned = sum(w['calories_burned'] for w in workouts)
        types = {}
        for w in workouts:
            t = w['exercise_type']
            types[t] = types.get(t, 0) + 1

        goals_progress = self.goal_manager.get_progress()

        # Standardize output format
        return {
            "summary": [
                {"label": "Date", "value": date.strftime("%Y-%m-%d") if date else "All Time"},
                {"label": "Total Workouts", "value": str(total_workouts)},
                {"label": "Total Calories Burned", "value": f"{total_calories_burned} kcal"}
            ],
            "details": [
                {"label": "Workout Types", "value": "\n".join([f"{t.name}: {count}" for t, count in types.items()])},
                {"label": "Goals Progress", "value": "\n".join([
                    f"{g['goal_type'].name}: {g['current_progress']}/{g['target_value']} {g['units']} ({g['progress_percentage']}%)"
                    for g in goals_progress
                ])}
            ],
            "recommendations": [
                "Keep up the good work!" if total_calories_burned > 500 else "Try to increase your activity level.",
                "Consider adding more variety to your workouts." if len(types) < 2 else "Great variety in your workouts!"
            ]
        }

    def generate_nutrition_report(self, date=None):
        """
        Returns a nutrition summary:
        - Total calories and macronutrients for the day
        - Nutrition advice
        """
        if date is None:
            date = datetime.now().date()
        totals = self.nutrition_manager.get_totals_for_day(date)
        advice = self.nutrition_manager.get_nutrition_advice()

        # Standardize output format
        from .NutritionManager import MacronutrientType
        return {
            "summary": [
                {"label": "Date", "value": date.strftime("%Y-%m-%d")},
                {"label": "Total Calories", "value": f"{totals['total_calories']} kcal"},
                {"label": "Total Protein", "value": f"{totals['macronutrients']['PROTEIN']}g"},
                {"label": "Total Carbs", "value": f"{totals['macronutrients']['CARBS']}g"},
                {"label": "Total Fats", "value": f"{totals['macronutrients']['FATS']}g"}
            ],
            "details": [
                {"label": "All Time Totals", "value": "No meals logged yet" if not self.nutrition_manager.meal_logs else "\n".join([
                    f"Total Calories: {sum(m.calories for m in self.nutrition_manager.meal_logs)} kcal",
                    f"Total Protein: {sum(m.macronutrients.get(MacronutrientType.PROTEIN, 0) for m in self.nutrition_manager.meal_logs)}g",
                    f"Total Carbs: {sum(m.macronutrients.get(MacronutrientType.CARBS, 0) for m in self.nutrition_manager.meal_logs)}g",
                    f"Total Fats: {sum(m.macronutrients.get(MacronutrientType.FATS, 0) for m in self.nutrition_manager.meal_logs)}g"
                ])}
            ],
            "recommendations": advice["advice"]
        }

    def fitness_performance_analysis(self, days=7):
        """
        Returns an analysis of fitness performance over the last `days` days:
        - Daily calories burned
        - Average daily calories burned
        """
        today = datetime.now().date()
        last_days = [today - timedelta(days=i) for i in range(days)]
        daily_burn = []
        for day in reversed(last_days):
            workouts = self.workout_manager.get_workouts(date=day)
            cal = sum(w['calories_burned'] for w in workouts)
            daily_burn.append({"date": day, "calories_burned": cal})

        total_burn = sum(day['calories_burned'] for day in daily_burn)
        avg_burn = total_burn / days if days > 0 else 0

        # Basic suggestion
        if avg_burn >= 500:
            suggestion = "Great job! You're maintaining a high activity level."
        elif avg_burn >= 250:
            suggestion = "Good effort! Try to increase your activity for even better results."
        else:
            suggestion = "Consider increasing your workout frequency or intensity."

        # Standardize output format
        return {
            "summary": [
                {"label": "Analysis Period", "value": f"Last {days} days"},
                {"label": "Total Calories Burned", "value": f"{total_burn:.0f} kcal"},
                {"label": "Average Daily Burn", "value": f"{avg_burn:.0f} kcal"}
            ],
            "details": [
                {"label": "Daily Breakdown", "value": "\n".join([
                    f"{day['date'].strftime('%Y-%m-%d')}: {day['calories_burned']} kcal"
                    for day in daily_burn
                ])}
            ],
            "recommendations": [suggestion]
        }
    
    def check_date(x):
        if x is None:
            raise ErrorInputString("Date must be non-negative")
        if type(x) != str:
            raise ErrorInputString("Date must be a string")
        if datetime.strptime(x, "%Y-%m-%d").date() >= datetime.now().date():
            raise ErrorInputString("Date must be in the past")
        return datetime.strptime(x, "%Y-%m-%d").date()

    @staticmethod
    def get_input_steps():
        """Returns the input steps for generating reports."""
        return [
            {
                "label": "Report Type",
                "key": "report_type",
                "type": "enum",
                "container": {
                    "class": ReportType,
                    "atleast": 1,
                    "atmost": 1
                }
            },
            {
                "label": "Date (YYYY-MM-DD)",
                "key": "start_date",
                "type": "str",
                "validate": ReportManager.check_date
            }
        ]

    @staticmethod
    def get_output_steps(report):
        """Returns the output steps for displaying reports."""
        return [
            {
                "label": "Report Summary",
                "type": "list",
                "container": {
                    "items": report["summary"],
                    "show": lambda x: f"{x['label']}: {x['value']}"
                }
            },
            {
                "label": "Detailed Analysis",
                "type": "list",
                "container": {
                    "items": report["details"],
                    "show": lambda x: f"{x['label']}: {x['value']}"
                }
            },
            {
                "label": "Recommendations",
                "type": "list",
                "container": {
                    "items": report["recommendations"],
                    "show": lambda x: f"• {x}"
                }
            }
        ]

# Example usage for GUI integration
def main():
    # Assume you have these managers from previous code
    from .WorkoutManager import WorkoutManager, ExerciseType
    from .NutritionManager import NutritionManager, MealType, MacronutrientType
    from .GoalManager import GoalManager, GoalType
    rm = ReportManager()
    wm = rm.workout_manager
    nm = rm.nutrition_manager
    gm = rm.goal_manager

    # Log some sample data
    wm.log_workout(ExerciseType.RUNNING, 30, 300, notes="Morning run", value=5.0)
    wm.log_workout(ExerciseType.WEIGHTLIFTING, 45, 400, notes="Upper body", goal="Strength", value=80)
    wm.log_workout(ExerciseType.YOGA, 60, 200, notes="Relaxing session")

    nm.log_meal(
        meal_type=MealType.BREAKFAST,
        time_eaten=datetime.now().replace(hour=8, minute=0),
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
        time_eaten=datetime.now().replace(hour=13, minute=0),
        calories=600,
        macronutrients={
            MacronutrientType.PROTEIN: 30,
            MacronutrientType.CARBS: 70,
            MacronutrientType.FATS: 20,
        },
        description="Chicken rice bowl",
    )

    today = datetime.now().date()
    week_later = today + timedelta(days=7)
    gm.set_goal(GoalType.CALORIES_BURN, 2000, week_later)
    gm.log_progress(GoalType.CALORIES_BURN, 300)

    # Create the report manager

    # Example: Get fitness report for today
    fitness_report = rm.generate_fitness_report(date=today)
    print("Fitness Report:", fitness_report)

    # Example: Get nutrition report for today
    nutrition_report = rm.generate_nutrition_report(date=today)
    print("Nutrition Report:", nutrition_report)

    # Example: Get performance analysis for last 7 days
    performance_analysis = rm.fitness_performance_analysis(days=7)
    print("Performance Analysis:", performance_analysis)

if __name__ == "__main__":
    main()
