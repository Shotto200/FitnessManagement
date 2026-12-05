from .Person import Person
from .Member import Member
from .Trainer import Trainer
from .FitnessClass import FitnessClass
from enum import Enum


# Example Enum
class MainMenu(Enum):
    REGISTER_REMOVE = 1
    VIEW_ALL = 2
    TRANSACTION_OPTIONS = 3
    MODIFY_OPTIONS = 4
    EXIT = 5

class RegisterRemoveMenu(Enum):
    REGISTER = 1
    REMOVE = 2
    BACK = 3

# Mapping for display names (optional, for custom labels)
MAIN_MENU_LABELS = {
    MainMenu.REGISTER_REMOVE: "Register/Remove - Member/Trainer/Fitness Class",
    MainMenu.VIEW_ALL: "View All - Member/Trainer/Fitness Class",
    MainMenu.TRANSACTION_OPTIONS: "Transaction Options",
    MainMenu.MODIFY_OPTIONS: "Modify Options - Member/Trainer/Fitness Class",
    MainMenu.EXIT: "Exit"
}

class TransactionMenu(Enum):
    MEMBER_PAYMENT = 1
    VIEW_ALL_TRANSACTIONS = 2
    GENERATE_REVENUE_REPORT = 3
    BACK = 4

TRANSACTION_MENU_LABELS = {
    TransactionMenu.MEMBER_PAYMENT: "Member - Check/Mark as Paid",
    TransactionMenu.VIEW_ALL_TRANSACTIONS: "View All Transactions",
    TransactionMenu.GENERATE_REVENUE_REPORT: "Generate Revenue Report",
    TransactionMenu.BACK: "Back"
}

class ViewTransactionsMenu(Enum):
    VIEW_PAID_MEMBERS = 1
    VIEW_UNPAID_MEMBERS = 2
    VIEW_ALL_TRANSACTIONS = 3
    BACK = 4

VIEW_TRANSACTIONS_MENU_LABELS = {
    ViewTransactionsMenu.VIEW_PAID_MEMBERS: "View All Paid Members",
    ViewTransactionsMenu.VIEW_UNPAID_MEMBERS: "View All Unpaid Members",
    ViewTransactionsMenu.VIEW_ALL_TRANSACTIONS: "View All Transactions",
    ViewTransactionsMenu.BACK: "Back"
}

class MemberOptionsMenu(Enum):
    ASSIGN_REMOVE_FITNESS_CLASS = 1
    VIEW_MEMBER = 2
    UPDATE_MEMBERSHIP = 3
    CHANGE_FITNESS_GOALS = 4
    TRACK_PROGRESS = 5
    LOG_WORKOUT = 6
    VIEW_WORKOUT_HISTORY = 7
    EDIT_REMOVE_WORKOUT = 8
    SET_GOAL = 9
    VIEW_GOAL_PROGRESS = 10
    LOG_GOAL_PROGRESS = 11
    LOG_MEAL = 12
    VIEW_MEAL_HISTORY = 13
    GENERATE_FITNESS_REPORT = 14
    GENERATE_NUTRITION_REPORT = 15
    VIEW_PERFORMANCE_ANALYSIS = 16
    BACK = 17

MEMBER_OPTIONS_LABELS = {
    MemberOptionsMenu.ASSIGN_REMOVE_FITNESS_CLASS: "Assign/Remove - Fitness Class",
    MemberOptionsMenu.VIEW_MEMBER: "View Member",
    MemberOptionsMenu.UPDATE_MEMBERSHIP: "Update Membership",
    MemberOptionsMenu.CHANGE_FITNESS_GOALS: "Change Fitness Goals",
    MemberOptionsMenu.TRACK_PROGRESS: "Track Progress",
    MemberOptionsMenu.LOG_WORKOUT: "Log Workout",
    MemberOptionsMenu.VIEW_WORKOUT_HISTORY: "View Workout History",
    MemberOptionsMenu.SET_GOAL: "Set Goal",
    MemberOptionsMenu.VIEW_GOAL_PROGRESS: "View Goal Progress",
    MemberOptionsMenu.LOG_MEAL: "Log Meal",
    MemberOptionsMenu.VIEW_MEAL_HISTORY: "View Meal History",
    MemberOptionsMenu.GENERATE_FITNESS_REPORT: "Generate Fitness Report",
    MemberOptionsMenu.GENERATE_NUTRITION_REPORT: "Generate Nutrition Report",
    MemberOptionsMenu.VIEW_PERFORMANCE_ANALYSIS: "View Performance Analysis",
    MemberOptionsMenu.BACK: "Back"
}

FITNESS_GOAL_MENU_LABELS = {
    RegisterRemoveMenu.REGISTER: "Add Goal",
    RegisterRemoveMenu.REMOVE: "Remove Goal",
    RegisterRemoveMenu.BACK: "Back"
}

ASSIGN_REMOVE_LABELS = {
    RegisterRemoveMenu.REGISTER: "Assign",
    RegisterRemoveMenu.REMOVE: "Remove",
    RegisterRemoveMenu.BACK: "Back"
}

class TrainerOptionsMenu(Enum):
    ASSIGN_REMOVE_FITNESS_CLASS = 1
    VIEW_TRAINER = 2
    UPDATE_SPECIALIZATION = 3
    VIEW_SCHEDULE = 4
    BACK = 5

TRAINER_OPTIONS_LABELS = {
    TrainerOptionsMenu.ASSIGN_REMOVE_FITNESS_CLASS: "Assign/Remove - Fitness Class",
    TrainerOptionsMenu.VIEW_TRAINER: "View Trainer",
    TrainerOptionsMenu.UPDATE_SPECIALIZATION: "Update Specialization",
    TrainerOptionsMenu.VIEW_SCHEDULE: "View Schedule",
    TrainerOptionsMenu.BACK: "Back"
}

class ViewEnterMenu(Enum):
    VIEW = 1
    ENTER = 2
    BACK = 3

VIEW_ENTER_LABELS = {
    ViewEnterMenu.VIEW: "View",
    ViewEnterMenu.ENTER: "Enter",
    ViewEnterMenu.BACK: "Back"
}

class Entity(Enum):
    """
    Enum representing selectable entity types in the system.
    """

    Member = 1
    Trainer = 2
    FitnessClass = 3

class Choice(Enum):
    """
    Enum representing selectable entity types in the system.
    """

    Member = 1
    Trainer = 2
    FitnessClass = 3
    Back = 4


def selection(choice, id=False):
    """
    Presents a selection menu for Members, Trainers, or Fitness Classes.
    Displays available entities, prompts for selection by ID, and returns the selected object or ID.

    Args:
        choice (Choice): The type of entity to select (Member, Trainer, or FitnessClass).
        id (bool, optional): If True, returns the selected entity's ID instead of the object. Defaults to False.

    Returns:
        object or int or None: The selected entity object (or its ID if id=True), or None if cancelled or empty.
    """
    # Determine which collection to use and how to display items
    box = None
    displayer = None

    if choice == Entity.Member:
        print("Available Members:")
        box = Member.ALL_MEMBER_LIST
        def displayer(item):
            return f"ID: {item.id} | {Person.__str__(item)}"
    elif choice == Entity.Trainer:
        print("Available Trainers:")
        box = Trainer.ALL_TRAINER_LIST
        def displayer(item):
            return f"ID: {item.id} | {Person.__str__(item)}"
    elif choice == Entity.FitnessClass:
        print("Available Classes:")
        box = FitnessClass.ALL_CLASSES_LIST
        def displayer(item):
            return (
                f"ID: {item.id} | Name: {item.name} | Trainer: "
                f"{item.trainer.lastName if item.trainer else 'None'}"
            )
    else:
        raise KeyError("Invalid choice")

    # Handle empty lists
    if not box or len(box) == 0:
        print("Empty")
        return None

    print('Type "back" to go to the previous page.')
    found = None

    while True:
        # Display all available items
        for item in box.values():
            print(displayer(item))
        # Prompt for selection
        user_input = input("Select ID: > ").strip()
        if user_input.lower() == "back":
            break
        try:
            item_id = int(user_input)
        except ValueError:
            print("Invalid input. Please enter a valid ID number or 'back'.")
            continue
        found = box.get(item_id)
        if found:
            if id:
                return item_id
            return found
        else:
            print("Not found. Please enter a valid ID from the list.")

    return None


def menu_prompt(enum_class, labels=None, exit_strings=("exit",)):
    """
    Prints a menu based on the Enum provided, prompts for user input, 
    and returns the selected Enum member or None if exit is chosen.
    """
    while True:
        print()
        for member in enum_class:
            label = labels[member] if labels and member in labels else member.name.replace("_", " ").title()
            print(f" {member.value}. {label}")
        print(f"Type {', '.join(exit_strings)} to quit")

        choice = input("Enter your choice: > ").strip().lower()
        if choice in exit_strings:
            print("Goodbye!")
            return None

        try:
            choice_int = int(choice)
            selected = enum_class(choice_int)
            return selected
        except (ValueError, KeyError):
            print("Invalid choice. Please try again.\n")
