"""
### 1. Member Class
#### Properties:
- Member ID
- Name
- Age
- Membership Type (e.g., Basic, Premium, VIP)
- Fitness Goals (e.g., Weight Loss, Muscle Gain, Endurance)
- Class Bookings (List of booked fitness classes)
#### Methods:
1. Constructor: Initializes member details.
2. update_membership(new_type): Upgrades or downgrades the membership.
3. book_class(class_obj): Adds a fitness class to the member's booking list.
4. track_progress(progress_data): Records fitness progress (e.g., weight, running speed).
"""

from enum import Enum
from .Person import Person
from .ID import ID
from .FitnessClass import FitnessClass
from datetime import datetime
from .Error import ErrorInputString
from .TUI import TUI
from .ReportManager import ReportManager


class MembershipType(Enum):
    """
    Enum representing available membership types for gym members.
    """

    Basic = 1
    Premium = 2
    VIP = 3

    def __str__(self):
        """
        Returns the name of the membership type.
        """
        return self.name


class FitnessGoals(Enum):
    """
    Enum representing possible fitness goals for members.
    """

    WeightLoss = 1
    MuscleGain = 2
    Endurance = 3

    def __str__(self):
        """
        Returns the name of the fitness goal.
        """
        return self.name


class TrackProgress(Enum):
    """
    Enum representing types of progress that can be tracked for a member.
    """

    Weight = 1
    RunningSpeed = 2
    Log = 3


class DatedValue:
    """
    Represents a value with an associated timestamp.

    Attributes:
        DATE_FORMAT (str): The format used for displaying the date and time.
        _value: The value being tracked.
        _date (str): The timestamp when the value was recorded.
    """

    DATE_FORMAT = "%H:%M:%S %Y/%m/%d"

    def __init__(self, value):
        """
        Initializes a DatedValue with the given value and the current timestamp.

        Args:
            value: The value to be stored with a timestamp.
        """
        self._value = value
        self._date = datetime.now().strftime(DatedValue.DATE_FORMAT)

    def __str__(self):
        """
        Returns a string representation of the value and its timestamp.

        Returns:
            str: The value and timestamp in the format '<value> @ <date>'.
        """
        return f"{str(self._value)}\t@ {self._date}"


class Member(ID, Person):
    """
    Represents a gym member with personal details, membership type, fitness goals,
    class bookings, progress tracking, and transaction history.

    Class Attributes:
        ALL_MEMBER_LIST (dict): Registry of all Member instances, keyed by member ID.
    """

    ALL_MEMBER_LIST = {}

    def __init__(
        self,
        firstName,
        lastName,
        age,
        membershipType,
        fitnessGoals=None,
        classBookings=None,
    ):
        """
        Initializes a new Member instance.

        Args:
            firstName (str): Member's first name.
            lastName (str): Member's last name.
            age (int): Member's age.
            membershipType (MembershipType): The type of membership.
            fitnessGoals (list, optional): List of FitnessGoals enums.
            classBookings (dict, optional): Dictionary of booked FitnessClass instances, keyed by class ID.
        """
        ID.__init__(self)
        Person.__init__(self, firstName, lastName)
        self._age = age
        self._membershipType = membershipType
        self._fitnessGoals = fitnessGoals if fitnessGoals is not None else []
        self._classBookings = classBookings if classBookings is not None else {}
        self._progress = {
            TrackProgress.Weight: [],
            TrackProgress.RunningSpeed: [],
            TrackProgress.Log: [],
        }
        self._transactions = {}
        for fclass in self._classBookings.values():
            fclass.enroll_member(self)
        
        # Initialize ReportManager which will create its own managers
        self._report_manager = ReportManager()
        
        Member.ALL_MEMBER_LIST[self.id] = self  # Add to member registry

    @property
    def workout_manager(self):
        """Returns the workout manager instance."""
        return self._report_manager.workout_manager

    @property
    def goal_manager(self):
        """Returns the goal manager instance."""
        return self._report_manager.goal_manager

    @property
    def nutrition_manager(self):
        """Returns the nutrition manager instance."""
        return self._report_manager.nutrition_manager

    @property
    def report_manager(self):
        """Returns the report manager instance."""
        return self._report_manager

    # ---------- Removal Methods ----------

    def remove(self):
        """
        Cancels this member's booking from each registered class.
        """
        print("Cancelling booking from each registered class...")
        for fclass in self._classBookings.values():
            fclass.cancel_booking(self)

    # ---------- Transaction Methods ----------

    def latest_transaction(self):
        """
        Returns the most recent transaction based on payment date.

        Returns:
            Transaction or None: The latest transaction object, or None if no transactions exist.
        """
        if not self._transactions:
            return None
        return max(self._transactions.values(), key=lambda t: t._payment_date)

    def add_transaction(self, transaction_obj):
        """
        Adds a transaction to the member's transaction history.

        Args:
            transaction_obj: The transaction object to add.
        """
        if transaction_obj.id not in self._transactions:
            self._transactions[transaction_obj.id] = transaction_obj

    def remove_transaction(self, transaction_obj):
        """
        Removes a transaction from the member's transaction history.

        Args:
            transaction_obj: The transaction object to remove.
        """
        self._transactions.pop(transaction_obj.id, None)

    @property
    def transactions(self):
        """
        Returns the member's transaction history.

        Returns:
            dict: Dictionary of transaction objects, keyed by transaction ID.
        """
        return self._transactions

    # ---------- Personal Info Properties ----------

    @property
    def age(self):
        """int: The member's age."""
        return self._age

    @property
    def membershipType(self):
        """MembershipType: The member's current membership type."""
        return self._membershipType

    def update_membership(self, new_type):
        """
        Updates the member's membership type.

        Args:
            new_type (MembershipType): The new membership type.

        Raises:
            ValueError: If new_type is not a MembershipType.
        """
        if isinstance(new_type, MembershipType):
            self._membershipType = new_type
        else:
            raise ValueError("Invalid membership type.")

    # ---------- Fitness Goals Methods ----------

    @property
    def fitnessGoals(self):
        """list: The member's fitness goals."""
        return self._fitnessGoals

    def add_fitness_goal(self, goal):
        """
        Adds a fitness goal to the member's list, if not already present.

        Args:
            goal (FitnessGoals): The fitness goal to add.
        """
        if goal not in self._fitnessGoals:
            self._fitnessGoals.append(goal)

    def remove_fitness_goal(self, goal):
        """
        Removes a fitness goal from the member's list, if present.

        Args:
            goal (FitnessGoals): The fitness goal to remove.
        """
        if goal in self._fitnessGoals:
            self._fitnessGoals.remove(goal)

    def show_goals(self):
        """
        Returns a comma-separated string of the member's fitness goals.

        Returns:
            str: Comma-separated fitness goals.
        """
        return ", ".join(str(goal) for goal in self._fitnessGoals)

    # ---------- Class Booking Methods ----------

    @property
    def classBookings(self):
        """dict: The member's class bookings, keyed by class ID."""
        return self._classBookings

    def book_class(self, class_obj):
        """
        Books a fitness class for the member.

        Args:
            class_obj (FitnessClass): The class to book.
        """
        if class_obj.id not in self._classBookings:
            self._classBookings[class_obj.id] = class_obj

    def remove_class_booking(self, class_obj):
        """
        Removes a booked class from the member's bookings.

        Args:
            class_obj (FitnessClass): The class to remove.
        """
        self._classBookings.pop(class_obj.id, None)

    # ---------- Progress Tracking Methods ----------

    def track_progress(self, progress_data):
        """
        Records a new progress entry for the member.

        Args:
            progress_data (tuple): Tuple of (TrackProgress, value).

        Raises:
            KeyError: If the progress type is not allowed.
        """
        allowed_keys = [TrackProgress.Weight, TrackProgress.RunningSpeed, TrackProgress.Log]
        if progress_data[0] not in allowed_keys:
            raise KeyError(f"Invalid key: {progress_data[0]} not in {allowed_keys}")
        self._progress[progress_data[0]].append(DatedValue(progress_data[1]))

    @property
    def progress(self):
        """
        Returns the member's progress tracking dictionary.

        Returns:
            dict: Dictionary mapping TrackProgress to lists of DatedValue.
        """
        return self._progress

    def progress_str(self):
        """
        Returns a formatted string of the member's progress entries.

        Returns:
            str: Formatted progress entries.
        """
        return "\n\t\t" + "\n\t\t".join(
            f"{p.name}: " + "\n\t\t\t".join(str(dv) for dv in v)
            for p, v in self._progress.items()
        )

    # ---------- String Representation ----------

    def __str__(self):
        """
        Returns a string representation of the member, including all details.

        Returns:
            str: Human-readable member information.
        """
        goals = self.show_goals()
        bookings = (
            "{\n\t\t"
            + "\n\t\t".join(
                f"class name: {booking.name}, trainer: {(booking.trainer.lastName if booking.trainer else None)}"
                for booking in self._classBookings.values()
            )
            + "\n\t}"
        )
        progress = "\n\t\t".join(
            f"{p.name}: " + "\n\t\t\t".join(str(dv) for dv in v)
            for p, v in self._progress.items()
        )
        return (
            f"Member - {ID.__str__(self)}\n"
            f"\t{Person.__str__(self)}\n"
            f"\tAge: {self._age}\n"
            f"\tMembership Type: {self._membershipType}\n"
            f"\tFitness Goals: {goals}\n"
            f"\tClass Bookings: {bookings}\n"
            f"\tProgress:\n\t\t{progress}"
        )

    @staticmethod
    def validate_age(age):
        if 18 <= age <= 120:
            return age
        raise ErrorInputString("Age must be between 18 and 120.")

    @staticmethod
    def input(available_classes=None):
        """
        Collects and validates user input to create a new Member instance.
        Prompts for name, age, membership type, fitness goals, and class bookings.

        Args:
            available_classes (dict, optional): Dictionary of available FitnessClass instances, keyed by class ID.

        Returns:
            Member: The newly created Member instance.
        """
        # --- Name input and validation (delegated to Person.input) ---
        if names := Person.input():
            first_name, last_name = names
        else:
            return None

        # --- Age input and validation ---
        try:
            while True:
                age = TUI.TakeInput("int", "Age")
                try:
                    if age := Member.validate_age(age):
                        break
                except ErrorInputString as e:
                    print(e.message)
        except TUI.Back:
            return None

        # --- MembershipType selection ---
        try:
            membership_type = TUI.TakeInput("enum", "Membership Type", {
                "class": MembershipType,
                "atleast": 1,
                "atmost": 1
            })
        except TUI.Back:
            return None

        # --- FitnessGoals selection (multiple allowed) ---
        try:
            fitness_goals = TUI.TakeInput("enum", "Fitness Goals", {
                "class": FitnessGoals,
                "atleast": 0,
                "atmost": len(FitnessGoals)
            })
        except TUI.Back:
            return None

        # --- Class bookings selection (optional) ---
        class_bookings = TUI.TakeInput("dict", "Class Bookings", {
            "class": FitnessClass,
            "atleast": 0,
            "atmost": len(available_classes),
            "show": FitnessClass.class_selection_show_fitness_class,
            "items": available_classes
        })

        # class_bookings = FitnessClass.class_selection(available_classes)

        # --- Create and return the Member instance ---
        return Member(
            first_name, last_name, age, membership_type, fitness_goals, class_bookings
        )

    @classmethod
    def get_input_steps(cls, available_classes={}):
        steps = Person.get_input_steps()
        steps.append({
            "label": "Age",
            "key": "age",
            "container": None,
            "type": "int",
            "validate": Member.validate_age
        })
        steps.append({
            "label": "Membership Type",
            "key": "membership_type",
            "type": "enum",
            "container": {
                "class": MembershipType,
                "atleast": 1,
                "atmost": 1
            }
        })
        steps.append({
            "label": "Fitness Goals",
            "key": "fitness_goals",
            "type": "enum",
            "container": {
                "class": FitnessGoals,
                "atleast": 0,
                "atmost": len(FitnessGoals)
            }
        })
        steps.append({
            "label": "Class Bookings",
            "key": "class_bookings",
            "type": "dict",
            "container": {
                "class": FitnessClass,
                "atleast": 0,
                "atmost": len(available_classes),
                "show": FitnessClass.class_selection_show_fitness_class,
                "items": available_classes
            },
        })
        return steps

    @staticmethod
    def create_from_dict(answers):
        if answers is None:
            return None
        return Member(
            answers["first_name"],
            answers["last_name"],
            answers["age"],
            answers["membership_type"],
            answers["fitness_goals"],
            answers["class_bookings"]
        )

    def output_steps(self):
        steps = [
            {
                "label": "Member ID",
                "key": "id",
                "type": "str",
                "value": self.id
            },
            {
                "label": "Name",
                "key": "name",
                "type": "str",
                "value": self.name
            },
            {
                "label": "Age",
                "key": "age",
                "type": "int",
                "value": self.age
            },
            {
                "label": "Membership Type",
                "key": "membership_type",
                "type": MembershipType,
                "show": lambda x: x.name,
                "value": self.membershipType
            },
            {
                "label": "Fitness Goals",
                "key": "fitness_goals",
                "type": "list",
                "container": {
                    "class": FitnessGoals,
                    "show": lambda x: x.name,
                    "items": self.fitnessGoals
                }
            },
            {
                "label": "Class Bookings",
                "key": "class_bookings",
                "type": "dict",
                "container": {
                    "class": FitnessClass,
                    "show": FitnessClass.class_selection_show_fitness_class,
                    "items": self.classBookings
                }
            }
        ]
        return steps

if __name__ == "__main__":
    from .Trainer import Trainer, Specialization
    from .FitnessClass import FitnessClass

    trainer = Trainer("Bob", "Builder", Specialization.Yoga)
    fitness_class = FitnessClass("Yoga", 2, "2024-06-01 09:00", trainer)
    fitness_class1 = FitnessClass("Pilates", 2, "2024-06-01 09:00", trainer)
    fitness_class2 = FitnessClass("Comedy", 2, "2024-06-01 09:00", trainer)

    steps = Member.get_input_steps({fitness_class.id: fitness_class, fitness_class1.id: fitness_class1, fitness_class2.id: fitness_class2})
    answers = TUI.StepsTraverse(steps)
    print(answers)

    member = Member(
        "Alice",
        "Wonderland",
        30,
        MembershipType.Basic,
        [FitnessGoals.Endurance, FitnessGoals.MuscleGain],
        {fitness_class.id: fitness_class},
    )


    member.update_membership(MembershipType.VIP)
    member.add_fitness_goal(FitnessGoals.WeightLoss)
    member.remove_fitness_goal(FitnessGoals.MuscleGain)
    member.book_class(fitness_class1)
    member.track_progress((TrackProgress.Weight, 0))
    member.track_progress((TrackProgress.Weight, 10))

    print(member)

    member = Member.input(
        {fitness_class1.id: fitness_class1, fitness_class2.id: fitness_class2}
    )
    print(member)

    print(Member.ALL_MEMBER_LIST)
