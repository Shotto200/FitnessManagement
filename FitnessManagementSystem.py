"""
### 5. Fitness Management System
#### Properties:
- List of Members
- List of Trainers
- List of Fitness Classes
- List of Transactions
#### Methods:
1. register_member(member): Adds a new member to the system.
2. view_members(): Displays all registered members.
3. add_trainer(trainer): Registers a new trainer.
4. schedule_class(class_obj): Adds a new fitness class to the system.
5. generate_revenue_report(): Summarizes total earnings from memberships and bookings.
6. view_member_progress(member_id): Displays a member's fitness progress.
7. cancel_membership(member_id): Removes a member from the system.
Example Usage Scenario
1. New Member Registration: A user registers with a "Premium" membership.
2. Class Booking: The member books a "Yoga" class.
3. Payment Processing: The system records the payment.
4. Fitness Progress Tracking: The member updates weight loss progress.
5. Receipt Generation:
Receipt for Transaction #45678
Member: Alice Smith
Membership: Premium ($50/month)
Date: 2025-03-10
Amount Paid: $50.00
6. Revenue Report:
Total Revenue: $5000
Top Class: HIIT Training (20 members)
Active Members: 120
Menu-Driven Interaction Example
Welcome to Smart Fitness Management System
1. Register New Member
2. View All Members
3. Book a Fitness Class
4. Process Payment
5. Generate Revenue Report
6. View Member Progress
7. Exit
Enter your choice:
"""

from core.ID import ID
from core.Person import Person
from core.Member import Member, MembershipType, TrackProgress, FitnessGoals
from core.Trainer import Trainer, Specialization
from core.FitnessClass import FitnessClass
from core.Transaction import Transaction
from core.FitnessClassMenu import modify_fitness_class_menu
from core.WorkoutManager import WorkoutManager
from core.GoalManager import GoalManager
from core.NutritionManager import NutritionManager, MacronutrientType
from core.ReportManager import ReportManager, ReportType
from core.Error import ErrorInputString


from core.Menu import (
    Choice,
    MainMenu,
    RegisterRemoveMenu,
    TransactionMenu,
    ViewTransactionsMenu,
    MemberOptionsMenu,
    TrainerOptionsMenu,
)

from core.UI import UI, UIType
from enum import Enum
from datetime import datetime


class InterfaceMode(Enum):
    TUI = 1
    GUI = 2


class FitnessManagementSystem:
    def __init__(self, ui):
        self.ui = ui

    # 1. Register a new member
    def register_member(self, member):
        # Member is automatically added to Member.ALL_MEMBER_LIST in its constructor
        print(f"Member registered with ID: {member.id}")

    # 2. View all members
    def view_members(self):
        if not Member.ALL_MEMBER_LIST:
            self.ui.Output([{
                "label": "Members",
                "type": "str",
                "value": "No members registered."
            }])
        else:
            steps = []
            for m in Member.ALL_MEMBER_LIST.values():
                steps.extend(m.output_steps())
            self.ui.Output(steps)

    # 2.1. View all trainer
    def view_trainers(self):
        if not Trainer.ALL_TRAINER_LIST:
            self.ui.Output([{
                "label": "Trainers",
                "type": "str",
                "value": "No trainers registered."
            }])
        else:
            steps = []
            for t in Trainer.ALL_TRAINER_LIST.values():
                steps.extend(t.output_steps())
            self.ui.Output(steps)

    # 2.1. View all trainer
    def view_fitness_classes(self):
        if not FitnessClass.ALL_CLASSES_LIST:
            self.ui.Output([{
                "label": "Fitness Classes",
                "type": "str",
                "value": "No fitness classes registered."
            }])
        else:
            steps = []
            for c in FitnessClass.ALL_CLASSES_LIST.values():
                steps.extend(c.output_steps())
            self.ui.Output(steps)

    # 3. Add a new trainer
    def add_trainer(self, trainer):
        # Trainer is automatically added to Trainer.ALL_TRAINER_LIST in its constructor
        print(f"Trainer registered with ID: {trainer.id}")

    # 4. Schedule a new fitness class
    def schedule_class(self, class_obj):
        # FitnessClass is automatically added to FitnessClass.ALL_CLASSES_LIST in its constructor
        print(f"Fitness class scheduled with ID: {class_obj.id}")

    # 5. Generate revenue report
    def generate_revenue_report(self):
        # total_revenue = sum(t.amount_paid for t in self.transactions)
        total_revenue = sum(
            t.amount_paid for t in Transaction.ALL_TRANSACTION_LIST.values()
        )
        # Find top class by enrollments
        if FitnessClass.ALL_CLASSES_LIST:
            top_class = max(
                FitnessClass.ALL_CLASSES_LIST.values(),
                key=lambda fc: getattr(fc, "current_enrollments", 0),
            )
            top_class_str = f"{top_class.name} ({getattr(top_class, 'current_enrollments', 0)} members)"
        else:
            top_class_str = "N/A"
        active_members = len(Member.ALL_MEMBER_LIST)
        print(f"Total Revenue: ${total_revenue:.2f}")
        print(f"Top Class: {top_class_str}")
        print(f"Active Members: {active_members}")

    # 6. View member progress by member ID
    def view_member_progress(self, member):
        if member:
            if hasattr(member, "progress"):
                print(f"Progress for {ID.__str__(member), Person.__str__(member)}:")
                print(member.progress_str())
            else:
                print("No progress data available.")
        else:
            print("Member not found.")

    # 7. Cancel membership
    def cancel_membership(self, member):
        if member:
            member.remove()
            del Member.ALL_MEMBER_LIST[member.id]
            print(f"Membership for {member} cancelled.")
        else:
            print("Member not found.")

    # Book a class for a member
    def book_class(self, member, fitness_class):
        if member and fitness_class:
            if fitness_class.enroll_member(member):
                member.book_class(fitness_class)
                print(
                    f"#{member.id} {member.name} successfully booked for #{fitness_class.id} {fitness_class.name}."
                )
            else:
                print("Class is full or already booked.")
        else:
            print("Member or class not found.")

    # Process a payment
    def process_payment(self, member, amount, service):
        if member:
            transaction = Transaction(member, amount, service)
            transaction.process_payment(member, amount, service)
            member.add_transaction(transaction)
            print(transaction.generate_receipt())
        else:
            print("Member not found.")

    def handle_member_options(self, member):
        """Handle member-specific options."""
        while True:
                steps = [{
                    "label": "Select member option",
                    "key": "option",
                    "type": "enum",
                    "container": {
                        "class": MemberOptionsMenu,
                        "atleast": 1,
                        "atmost": 1
                    }
                }]
                
                try:
                    answers = self.ui.StepsTraverse(steps)
                    option = answers.get("option", None)
                    if not option:
                        break
                except UI.Back:
                    break

                if option == MemberOptionsMenu.LOG_WORKOUT:
                    answers = self.ui.StepsTraverse(WorkoutManager.get_input_steps())
                    if answers:
                        member.workout_manager.log_workout(**answers)
                        self.ui.Output([{"label": "Success", "type": "str", "value": "Workout logged successfully!"}])
                elif option == MemberOptionsMenu.VIEW_WORKOUT_HISTORY:
                    workouts = member.workout_manager.get_workouts()
                    # self.ui.Output(WorkoutManager.get_output_steps(workouts))
                    self.ui.StepsTraverse(WorkoutManager.get_output_steps(workouts))
                elif option == MemberOptionsMenu.EDIT_REMOVE_WORKOUT:
                    class EditRemoveWorkout(Enum):
                        EDIT = 1
                        REMOVE = 2
                    steps = [
                        {
                            "label": "Select action",
                            "key": "action",
                            "type": "enum",
                            "container": {
                                "class": EditRemoveWorkout,
                                "atleast": 1,
                                "atmost": 1,
                            },
                        }
                    ]
                    try:
                        answers = self.ui.StepsTraverse(steps)
                        action = answers.get("action", None)
                        if not action:
                            continue
                    except UI.Back:
                        continue
                    if action == EditRemoveWorkout.EDIT:
                        from core.WorkoutManager import WorkoutLog
                        steps = [
                            {
                                "label": "Select workout to edit",
                                "key": "workout",
                                "type": "list",
                                "container": {
                                    "class": WorkoutLog,
                                    "items": member.workout_manager.get_workouts(),
                                    "atleast": 1,
                                    "atmost": 1,
                                    "show": lambda x: f"{x['id']}. {x['exercise_type']} {x['date_time']} {x['duration']} {x['notes']}",
                                },
                            }
                        ]
                        try:
                            answers = self.ui.StepsTraverse(steps)
                            workout = answers.get("workout", None)
                            if not workout:
                                continue
                        except UI.Back:
                            continue
                        if workout:
                            answers = self.ui.StepsTraverse(WorkoutManager.get_input_steps())
                            if answers:
                                member.workout_manager.edit_workout(workout['id'], **answers)
                                self.ui.Output([{"label": "Success", "type": "str", "value": "Workout edited successfully!"}])
                        else:
                            self.ui.Output([{"label": "Error", "type": "str", "value": "Workout not found."}])
                    elif action == EditRemoveWorkout.REMOVE:
                        from core.WorkoutManager import WorkoutLog
                        steps = [
                            {
                                "label": "Select workout to remove",
                                "key": "workout",
                                "type": "list",
                                "container": {
                                    "class": WorkoutLog,
                                    "items": member.workout_manager.get_workouts(),
                                    "atleast": 1,
                                    "atmost": 1,
                                    "show": lambda x: f"{x['id']}. {x['exercise_type']} {x['date_time']} {x['duration']} {x['notes']}",
                                },
                            }
                        ]
                        try:
                            answers = self.ui.StepsTraverse(steps)
                            workout = answers.get("workout", None)
                            if not workout:
                                continue
                        except UI.Back:
                            continue
                        if workout:
                            member.workout_manager.delete_workout(workout['id'])
                            self.ui.Output([{"label": "Success", "type": "str", "value": "Workout removed successfully!"}])
                        else:
                            self.ui.Output([{"label": "Error", "type": "str", "value": "Workout not found."}])
                elif option == MemberOptionsMenu.SET_GOAL:
                    answers = self.ui.StepsTraverse(GoalManager.get_input_steps())
                    if answers:
                        goal_type = answers.get("goal_type")
                        if goal_type is None:
                            continue

                        target = answers.get("target_value")
                        if target is None:
                            continue

                        deadline = answers.get("end_date")
                        if deadline is None:
                            continue

                        member.goal_manager.set_goal(
                            goal_type,
                            target,
                            deadline,
                        )
                        self.ui.Output([{"label": "Success", "type": "str", "value": "Goal set successfully!"}])
                elif option == MemberOptionsMenu.VIEW_GOAL_PROGRESS:
                    goals = member.goal_manager.get_progress()
                    self.ui.Output(GoalManager.get_output_steps(goals))
                elif option == MemberOptionsMenu.LOG_GOAL_PROGRESS:
                    from core.GoalManager import GoalType
                    def check_progress(x):
                        if x is None:
                            return ErrorInputString("Progress value must be non-negative")
                        if type(x) != float:
                            return ErrorInputString("Progress value must be a number")
                        if x < 0:
                            return ErrorInputString("Progress value must be non-negative")
                        return x
                    steps = [
                        {
                            "label": "Select goal type",
                            "key": "goal_type",
                            "type": "enum",
                            "container": {
                                "class": GoalType,
                                "atleast": 1,
                                "atmost": 1,
                            },
                        },
                        {
                            "label": "Enter progress value",
                            "key": "value",
                            "type": "float",
                            "validate": check_progress
                        },
                    ]
                    try:
                        answers = self.ui.StepsTraverse(steps)
                        goal_type = answers.get("goal_type")
                        if goal_type is None:
                            continue

                        value = answers.get("value")
                        if value is None:
                            continue

                        member.goal_manager.log_progress(goal_type, value)
                        self.ui.Output([{"label": "Success", "type": "str", "value": "Progress logged successfully!"}])
                    except UI.Back:
                        continue
                elif option == MemberOptionsMenu.LOG_MEAL:
                    answers = self.ui.StepsTraverse(NutritionManager.get_input_steps())
                    if answers:
                        # Get time from the time input
                        time_eaten = answers.pop('time_eaten')
                        # Convert individual macro values to a dictionary
                        macronutrients = {
                            MacronutrientType.PROTEIN: answers.pop('protein'),
                            MacronutrientType.CARBS: answers.pop('carbs'),
                            MacronutrientType.FATS: answers.pop('fats')
                        }
                        # Add macronutrients and time_eaten to answers
                        answers['macronutrients'] = macronutrients
                        answers['time_eaten'] = time_eaten
                        member.nutrition_manager.log_meal(**answers)
                        self.ui.Output([{"label": "Success", "type": "str", "value": "Meal logged successfully!"}])
                elif option == MemberOptionsMenu.VIEW_MEAL_HISTORY:
                    meals = member.nutrition_manager.get_meal_history()
                    self.ui.StepsTraverse(NutritionManager.get_output_steps(meals))
                elif option == MemberOptionsMenu.GENERATE_FITNESS_REPORT:
                    # answers = self.ui.StepsTraverse(ReportManager.get_input_steps())
                    report = member.report_manager.generate_fitness_report()
                    self.ui.Output(ReportManager.get_output_steps(report))
                elif option == MemberOptionsMenu.GENERATE_NUTRITION_REPORT:
                    # answers = self.ui.StepsTraverse(ReportManager.get_input_steps())
                    report = member.report_manager.generate_nutrition_report()
                    self.ui.Output(ReportManager.get_output_steps(report))
                elif option == MemberOptionsMenu.VIEW_PERFORMANCE_ANALYSIS:
                    # answers = self.ui.StepsTraverse(ReportManager.get_input_steps())
                    report = member.report_manager.fitness_performance_analysis()
                    self.ui.Output(ReportManager.get_output_steps(report))
                elif option == MemberOptionsMenu.ASSIGN_REMOVE_FITNESS_CLASS:
                    steps = [
                        {
                            "label": "Select action",
                            "key": "action",
                            "type": "enum",
                            "container": {
                                "class": RegisterRemoveMenu,
                                "atleast": 1,
                                "atmost": 1,
                            },
                        }
                    ]
                    try:
                        answers = self.ui.StepsTraverse(steps)
                        action = answers.get("action", None)
                        if not action:
                            continue
                    except UI.Back:
                        continue

                    if action == RegisterRemoveMenu.REGISTER:
                        fitness_class = self.ui.StepsTraverse([{
                            "label": "Select fitness class",
                            "key": "fitness_class",
                            "type": "dict",
                            "container": {
                                "class": FitnessClass,
                                "show": lambda x: f"{x.id}. {x.name}",
                                "items": FitnessClass.ALL_CLASSES_LIST,
                                "atleast": 1,
                                "atmost": 1,
                            }
                        }]).get("fitness_class", None)
                        if fitness_class:
                            if fitness_class.enroll_member(member):
                                member.book_class(fitness_class)
                                self.ui.Output([{"label": "Success", "type": "str", "value": "Class booked successfully!"}])
                            else:
                                self.ui.Output([{"label": "Error", "type": "str", "value": "Class is full or already booked."}])
                    elif action == RegisterRemoveMenu.REMOVE:
                        if member.classBookings:
                            fitness_class = self.ui.StepsTraverse([{
                                "label": "Select class to remove",
                                "key": "fitness_class",
                                "type": "dict",
                                "container": {
                                    "class": FitnessClass,
                                    "show": lambda x: f"{x.id}. {x.name}",
                                    "items": member.classBookings,
                                    "atleast": 1,
                                    "atmost": 1,
                                }
                            }]).get("fitness_class", None)
                            if fitness_class:
                                member.remove_class_booking(fitness_class)
                                fitness_class.cancel_booking(member)
                                self.ui.Output([{"label": "Success", "type": "str", "value": "Class removed successfully!"}])
                        else:
                            self.ui.Output([{"label": "Info", "type": "str", "value": "No classes booked."}])
                elif option == MemberOptionsMenu.VIEW_MEMBER:
                    self.ui.Output(member.output_steps())
                elif option == MemberOptionsMenu.UPDATE_MEMBERSHIP:
                    steps = [
                        {
                            "label": "Select new membership type",
                            "key": "membership_type",
                            "type": "enum",
                            "container": {
                                "class": MembershipType,
                                "atleast": 1,
                                "atmost": 1
                            }
                        }
                    ]
                    try:
                        answers = self.ui.StepsTraverse(steps)
                        new_type = answers.get("membership_type", None)
                        if new_type:
                            member.membership_type = new_type
                            self.ui.Output([{"label": "Success", "type": "str", "value": f"Membership updated to {new_type}"}])
                    except UI.Back:
                        continue
                elif option == MemberOptionsMenu.CHANGE_FITNESS_GOALS:
                    steps = [
                        {
                            "label": "Select fitness goals",
                            "key": "fitness_goals",
                            "type": "enum",
                            "container": {
                                "class": FitnessGoals,
                                "atleast": 0,
                                "atmost": len(FitnessGoals)
                            }
                        }
                    ]
                    try:
                        answers = self.ui.StepsTraverse(steps)
                        goals = answers.get("fitness_goals", None)
                        if goals:
                            member.fitness_goals = goals
                            self.ui.Output([{"label": "Success", "type": "str", "value": "Fitness goals updated successfully!"}])
                    except UI.Back:
                        continue
                elif option == MemberOptionsMenu.TRACK_PROGRESS:
                    steps = [
                        {
                            "label": "Select progress type",
                            "key": "progress_type",
                            "type": "enum",
                            "container": {
                                "class": TrackProgress,
                                "atleast": 1,
                                "atmost": 1
                            }
                        },
                        {
                            "label": "Enter value",
                            "key": "value",
                            "type": "float",
                            "container": {"atleast": 1, "atmost": 1}
                        }
                    ]
                    try:
                        answers = self.ui.StepsTraverse(steps)
                        progress_type = answers.get("progress_type", None)
                        value = answers.get("value", None)
                        if progress_type and value is not None:
                            member.track_progress((progress_type, value))
                            self.ui.Output([{"label": "Success", "type": "str", "value": "Progress tracked successfully!"}])
                    except UI.Back:
                        continue

def main():
    # Create UI instance with default TUI mode
    Member("Test", "User", 20, MembershipType.Basic)
    ui = UI(UIType.TUI)
    system = FitnessManagementSystem(ui)
    print("Welcome to Smart Fitness Management System")

    # Select interface mode
    steps = [
        {
            "label": "Select interface mode",
            "key": "mode",
            "type": "enum",
            "container": {"class": InterfaceMode, "atleast": 1, "atmost": 1},
        }
    ]

    try:
        answers = ui.StepsTraverse(steps)
        mode = answers.get("mode", None)
        # Update UI type based on user selection
        if mode == InterfaceMode.GUI:
            ui.set_ui_type(UIType.GUI)
    except UI.Back:
        print("Exiting system...")
        return

    # Continue with selected UI mode
    while True:
        steps = [
            {
                "label": "Select an option",
                "key": "option",
                "type": "enum",
                "container": {"class": MainMenu, "atleast": 1, "atmost": 1},
            }
        ]

        try:
            answers = ui.StepsTraverse(steps)
            choice = answers.get("option", None)
            if not choice:
                continue
        except UI.Back:
            print("Exiting system...")
            break

        if choice == MainMenu.REGISTER_REMOVE:
            steps = [
                {
                    "label": "Select action",
                    "key": "action",
                    "type": "enum",
                    "container": {
                        "class": RegisterRemoveMenu,
                        "atleast": 1,
                        "atmost": 1,
                    },
                }
            ]

            try:
                answers = ui.StepsTraverse(steps)
                action = answers.get("action", None)
                if not action:
                    continue
            except UI.Back:
                continue

            if action == RegisterRemoveMenu.REGISTER:
                steps = [
                    {
                        "label": "Select entity to register",
                        "key": "entity",
                        "type": "enum",
                        "container": {"class": Choice, "atleast": 1, "atmost": 1},
                    }
                ]

                try:
                    answers = ui.StepsTraverse(steps)
                    entity = answers.get("entity", None)
                    if not entity:
                        continue
                except UI.Back:
                    continue

                if entity == Choice.Member:
                    member_dict = ui.StepsTraverse(Member.get_input_steps(FitnessClass.ALL_CLASSES_LIST))
                    if member_dict:
                        try:
                            member = Member.create_from_dict(member_dict)
                            if member:
                                system.register_member(member)
                        except Exception as e:
                            print(f"Error creating member: {e}")
                elif entity == Choice.Trainer:
                    trainer_dict = ui.StepsTraverse(Trainer.get_input_steps(FitnessClass.ALL_CLASSES_LIST))
                    if trainer_dict:
                        try:
                            trainer = Trainer.create_from_dict(trainer_dict)
                            if trainer:
                                system.add_trainer(trainer)
                        except Exception as e:
                            print(f"Error creating trainer: {e}")
                elif entity == Choice.FitnessClass:
                    fitness_class_dict = ui.StepsTraverse(FitnessClass.get_input_steps(Trainer.ALL_TRAINER_LIST, Member.ALL_MEMBER_LIST))
                    if fitness_class_dict:
                        try:
                            fitness_class = FitnessClass.create_from_dict(fitness_class_dict)
                            if fitness_class:
                                system.schedule_class(fitness_class)
                        except Exception as e:
                            print(f"Error creating fitness class: {e}")

            elif action == RegisterRemoveMenu.REMOVE:
                steps = [
                    {
                        "label": "Select entity to remove",
                        "key": "entity",
                        "type": "enum",
                        "container": {"class": Choice, "atleast": 1, "atmost": 1},
                    }
                ]

                try:
                    answers = ui.StepsTraverse(steps)
                    entity = answers.get("entity", None)
                    if not entity:
                        continue
                except UI.Back:
                    continue

                if entity == Choice.Member:
                    member = ui.StepsTraverse([{
                        "label": "Select member",
                        "key": "member",
                        "type": "dict",
                        "container": {
                            "class": Member,
                            "show": lambda x: f"{x.id}. {x.name}",
                            "items": Member.ALL_MEMBER_LIST,
                            "atleast": 1,
                            "atmost": 1,
                        }
                    }]).get("member", None)
                    if member:
                        system.cancel_membership(member)
                elif entity == Choice.Trainer:
                    trainer = ui.StepsTraverse([{
                        "label": "Select trainer",
                        "key": "trainer",
                        "type": "dict",
                        "container": {
                            "class": Trainer,
                            "show": lambda x: f"{x.id}. {x.name}",
                            "items": Trainer.ALL_TRAINER_LIST,
                            "atleast": 1,
                            "atmost": 1,
                        }
                    }]).get("trainer", None)
                    if trainer:
                        trainer.remove()
                        del Trainer.ALL_TRAINER_LIST[trainer.id]
                elif entity == Choice.FitnessClass:
                    fitness_class = ui.StepsTraverse([{
                        "label": "Select fitness class",
                        "key": "fitness_class",
                        "type": "dict",
                        "container": {
                            "class": FitnessClass,
                            "show": lambda x: f"{x.id}. {x.name}",
                            "items": FitnessClass.ALL_CLASSES_LIST,
                            "atleast": 1,
                            "atmost": 1,
                        }
                    }]).get("fitness_class", None)
                    if fitness_class:
                        fitness_class.remove()
                        del FitnessClass.ALL_CLASSES_LIST[fitness_class.id]

        elif choice == MainMenu.VIEW_ALL:
            steps = [
                {
                    "label": "Select entity to view",
                    "key": "entity",
                    "type": "enum",
                    "container": {"class": Choice, "atleast": 1, "atmost": 1},
                }
            ]

            try:
                answers = ui.StepsTraverse(steps)
                entity = answers.get("entity", None)
                if not entity:
                    continue
            except UI.Back:
                continue

            if entity == Choice.Member:
                system.view_members()
            elif entity == Choice.Trainer:
                system.view_trainers()
            elif entity == Choice.FitnessClass:
                system.view_fitness_classes()

        elif choice == MainMenu.TRANSACTION_OPTIONS:
            steps = [
                {
                    "label": "Select transaction option",
                    "key": "option",
                    "type": "enum",
                    "container": {"class": TransactionMenu, "atleast": 1, "atmost": 1},
                }
            ]

            try:
                answers = ui.StepsTraverse(steps)
                option = answers.get("option", None)
                if not option:
                    continue
            except UI.Back:
                continue

            if option == TransactionMenu.MEMBER_PAYMENT:
                member = ui.StepsTraverse([{
                    "label": "Select member",
                    "key": "member",
                    "type": "dict",
                    "container": {
                        "class": Member,
                        "show": lambda x: f"{x.id}. {x.name}",
                        "items": Member.ALL_MEMBER_LIST,
                        "atleast": 1,
                        "atmost": 1,
                    }
                }]).get("member", None)
                if member:
                    steps = [
                        {
                            "label": "Enter payment amount",
                            "key": "amount",
                            "type": "float",
                            "container": {"atleast": 1, "atmost": 1},
                        },
                        {
                            "label": "Enter service description",
                            "key": "service",
                            "type": "str",
                            "container": {"atleast": 1, "atmost": 1},
                        },
                    ]

                    try:
                        answers = ui.StepsTraverse(steps)
                        amount = answers.get("amount", None)
                        service = answers.get("service", None)
                        if amount is not None and service:
                            system.process_payment(member, amount, service)
                    except UI.Back:
                        continue

            elif option == TransactionMenu.VIEW_ALL_TRANSACTIONS:
                steps = [
                    {
                        "label": "Select view option",
                        "key": "option",
                        "type": "enum",
                        "container": {
                            "class": ViewTransactionsMenu,
                            "atleast": 1,
                            "atmost": 1,
                        },
                    }
                ]

                try:
                    answers = ui.StepsTraverse(steps)
                    view_option = answers.get("option", None)
                    if not view_option:
                        continue
                except UI.Back:
                    continue

                if view_option == ViewTransactionsMenu.VIEW_PAID_MEMBERS:
                    print("Paid Members:")
                    for t in Transaction.ALL_TRANSACTION_LIST.values():
                        if t.is_paid:
                            print(t)
                elif view_option == ViewTransactionsMenu.VIEW_UNPAID_MEMBERS:
                    print("Unpaid Members:")
                    for t in Transaction.ALL_TRANSACTION_LIST.values():
                        if not t.is_paid:
                            print(t)
                elif view_option == ViewTransactionsMenu.VIEW_ALL_TRANSACTIONS:
                    print("All Transactions:")
                    for t in Transaction.ALL_TRANSACTION_LIST.values():
                        print(t)

            elif option == TransactionMenu.GENERATE_REVENUE_REPORT:
                system.generate_revenue_report()

        elif choice == MainMenu.MODIFY_OPTIONS:
            steps = [
                {
                    "label": "Select entity to modify",
                    "key": "entity",
                    "type": "enum",
                    "container": {"class": Choice, "atleast": 1, "atmost": 1},
                }
            ]

            try:
                answers = ui.StepsTraverse(steps)
                entity = answers.get("entity", None)
                if not entity:
                    continue
            except UI.Back:
                continue

            if entity == Choice.Member:
                member = ui.StepsTraverse([{
                    "label": "Select member",
                    "key": "member",
                    "type": "dict",
                                "container": {
                        "class": Member,
                        "show": lambda x: f"{x.id}. {x.name}",
                        "items": Member.ALL_MEMBER_LIST,
                                    "atleast": 1,
                                    "atmost": 1,
                    }
                }]).get("member", None)
                if member:
                    system.handle_member_options(member)

            elif entity == Choice.Trainer:
                trainer = ui.StepsTraverse([{
                    "label": "Select trainer",
                    "key": "trainer",
                    "type": "dict",
                                    "container": {
                        "class": Trainer,
                        "show": lambda x: f"{x.id}. {x.name}",
                        "items": Trainer.ALL_TRAINER_LIST,
                                        "atleast": 1,
                                        "atmost": 1,
                    }
                }]).get("trainer", None)
                if trainer:
                    while True:
                        steps = [
                            {
                                "label": "Select trainer option",
                                "key": "option",
                                "type": "enum",
                                "container": {
                                    "class": TrainerOptionsMenu,
                                    "atleast": 1,
                                    "atmost": 1,
                                },
                            }
                        ]

                        try:
                            answers = ui.StepsTraverse(steps)
                            option = answers.get("option", None)
                            if not option:
                                break
                        except UI.Back:
                            break

                        if option == TrainerOptionsMenu.ASSIGN_REMOVE_FITNESS_CLASS:
                            steps = [
                                {
                                    "label": "Select action",
                                    "key": "action",
                                    "type": "enum",
                                    "container": {
                                        "class": RegisterRemoveMenu,
                                        "atleast": 1,
                                        "atmost": 1,
                                    },
                                }
                            ]

                            try:
                                answers = ui.StepsTraverse(steps)
                                action = answers.get("action", None)
                                if not action:
                                    continue
                            except UI.Back:
                                continue

                            if action == RegisterRemoveMenu.REGISTER:
                                fitness_class = ui.StepsTraverse([{
                                    "label": "Select fitness class",
                                    "key": "fitness_class",
                                    "type": "dict",
                                    "container": {
                                        "class": FitnessClass,
                                        "show": lambda x: f"{x.id}. {x.name}",
                                        "items": FitnessClass.ALL_CLASSES_LIST,
                                        "atleast": 1,
                                        "atmost": 1,
                                    }
                                }]).get("fitness_class", None)
                                if fitness_class:
                                    trainer.assign_class(fitness_class)
                                    fitness_class.trainer = trainer
                                    print("Class assigned to trainer.")
                            elif action == RegisterRemoveMenu.REMOVE:
                                if trainer.assigned_classes:
                                    print("Assigned Classes:")
                                    for fc in trainer.assigned_classes.values():
                                        print(f"{fc.id}. {fc.name}")
                                    fitness_class = ui.StepsTraverse([{
                                        "label": "Select fitness class",
                                        "key": "fitness_class",
                                        "type": "dict",
                                        "container": {
                                            "class": FitnessClass,
                                            "show": lambda x: f"{x.id}. {x.name}",
                                            "items": FitnessClass.ALL_CLASSES_LIST,
                                            "atleast": 1,
                                            "atmost": 1,
                                        }
                                    }]).get("fitness_class", None)
                                    if fitness_class:
                                        trainer.remove_class(fitness_class)
                                        fitness_class.trainer = None
                                        ui.Output([{
                                            "label": "Class removed from trainer.",
                                            "type": "str",
                                            "value": f"{fitness_class.id}. {fitness_class.name}"
                                        }])
                                else:
                                    ui.Output([{
                                        "label": "No classes assigned.",
                                        "type": "str",
                                        "value": ""
                                    }])

                        elif option == TrainerOptionsMenu.VIEW_TRAINER:
                            # print(trainer)
                            ui.Output(trainer.output_steps())

                        elif option == TrainerOptionsMenu.UPDATE_SPECIALIZATION:
                            steps = [
                                {
                                    "label": "Select specialization",
                                    "key": "specialization",
                                    "type": "enum",
                                    "container": {
                                        "class": Specialization,
                                        "atleast": 1,
                                        "atmost": 1,
                                    },
                                }
                            ]

                            try:
                                answers = ui.StepsTraverse(steps)
                                specialization = answers.get("specialization", None)
                                if specialization:
                                    trainer.specialization = specialization
                                    ui.Output([{
                                        "label": "Specialization updated.",
                                        "type": "str",
                                        "value": f"{trainer.specialization}"
                                    }])
                            except UI.Back:
                                continue

                        elif option == TrainerOptionsMenu.VIEW_SCHEDULE:
                            # print("Trainer Schedule:")
                            steps = [{
                                "label": "Trainer Schedule",
                                "type": "str",
                                "value": f"{trainer.name} - {trainer.specialization}"
                            }]
                            for fc in trainer.assigned_classes.values():
                                print(f"{fc.id}. {fc.name} - {fc.schedule}")
                                steps.extend({
                                    "label": "{fc.id}.",
                                    "type": "str",
                                    "value": f" {fc.name} - {fc.schedule}"
                                })
                            ui.Output(steps)

            elif entity == Choice.FitnessClass:
                modify_fitness_class_menu()

        elif choice == MainMenu.EXIT:
            print("Exiting system...")
            break


# MODE = "TEST"
MODE = ""
if __name__ == "__main__" and MODE != "TEST":
    main()
# Example usage scenario
if __name__ == "__main__" and MODE == "TEST":
    system = FitnessManagementSystem()

    # 1. Register new member
    member = Member("Alice Smith", 28, MembershipType.Premium)
    system.register_member(member)

    # 2. Add trainer and class
    trainer = Trainer("Bob Trainer", Specialization.Yoga)
    system.add_trainer(trainer)
    fitness_class = FitnessClass("Yoga", trainer, 20, "2025-03-10 09:00")
    system.schedule_class(fitness_class)

    # 3. Book a class
    system.book_class(member.id, fitness_class.id)

    # 4. Process payment
    system.process_payment(member.id, 50.00, MembershipType.Premium)

    # 5. Track progress
    member.track_progress((TrackProgress.Weight, 70))
    system.view_member_progress(member.id)

    # 6. Generate revenue report
    system.generate_revenue_report()

    # 7. Cancel membership
    system.cancel_membership(member.id)
