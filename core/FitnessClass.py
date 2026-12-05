"""
### 3. Fitness Class Class
#### Properties:
- Class ID
- Name (e.g., Yoga, HIIT, Strength Training)
- Trainer (Assigned Trainer)
- Capacity (Max members allowed)
- Current Enrollments (Number of booked members)
- Schedule (Date & Time)
#### Methods:
1. Constructor: Initializes class details.
2. enroll_member(member): Registers a member if space is available.
3. cancel_booking(member): Removes a member from the class.
"""

from .ID import ID
from .Person import Person
from .TUI import TUI
from .Error import ErrorInputString
from enum import Enum


class FitnessClass(ID):
    """
    Represents a fitness class in the gym system.

    Attributes:
        ALL_CLASSES_LIST (dict): Class variable that stores all FitnessClass instances by their ID.
        _name (str): The name of the fitness class.
        _trainer (Trainer): The trainer assigned to this class.
        _capacity (int): The maximum number of members allowed in the class.
        _schedule (str): The schedule for the class (e.g., 'Monday 6pm').
        _enrolled_members (dict): Dictionary of enrolled members, keyed by member ID.
    """

    ALL_CLASSES_LIST = {}  # class variable to store all FitnessClass instances by id

    def __init__(self, name, capacity, schedule, trainer=None, members=None):
        """
        Initializes a new FitnessClass instance.

        Args:
            name (str): The name of the fitness class.
            capacity (int): The maximum number of members for the class.
            schedule (str): The schedule for the class (e.g., 'Monday 6pm').
            trainer (Trainer, optional): The trainer assigned to this class. Defaults to None.
            members (dict, optional): Dictionary of enrolled members, keyed by member ID. Defaults to empty dict.
        """
        ID.__init__(self)  # Initialize the ID superclass to assign a unique ID
        self._name = name  # Name of the fitness class
        self._trainer = trainer
        if self._trainer:
            self._trainer.assign_class(self)
        self._capacity = capacity  # Maximum number of members allowed
        self._schedule = schedule  # Schedule of the class
        self._enrolled_members = (
            members if members is not None else {}
        )  # Members enrolled in the class
        for member in self._enrolled_members.values():
            member.book_class(self)
        FitnessClass.ALL_CLASSES_LIST[self.id] = (
            self  # Register this instance in the class registry
        )

    # ---------- Properties ----------

    @property
    def name(self):
        """str: The name of the fitness class."""
        return self._name

    @property
    def trainer(self):
        """Trainer: The trainer assigned to this fitness class."""
        return self._trainer

    @trainer.setter
    def trainer(self, value):
        """
        Set a new trainer for this class. If replacing an existing trainer,
        print a message indicating the old trainer is removed.

        Args:
            value (Trainer): The new trainer to assign.
        """
        if self._trainer:
            print(f"Old trainer removed: {self._trainer.id} - {self._trainer.name}")
        self._trainer = value

    @property
    def capacity(self):
        """int: The maximum number of members allowed in the class."""
        return self._capacity

    @property
    def schedule(self):
        """str: The schedule for the fitness class."""
        return self._schedule

    @schedule.setter
    def schedule(self, val):
        """list of tuples of day and time: The schedule for the fitness class."""
        for v in val:
            if v in self._schedule:
                print("Schedule overlaps with existing schedule.")
                return
            self._schedule.append(v)

    def schedule_remove(self, val):
        """
        Remove a schedule from the fitness class.

        Args:
            val (tuple of day and time): The schedule to remove.
        """
        if val in self._schedule:
            self._schedule.remove(val)
        else:
            print("Schedule not found.")

    @property
    def current_enrollments(self):
        """int: The current number of enrolled members."""
        return len(self._enrolled_members)

    @property
    def enrolled_members(self):
        """dict: The dictionary of enrolled members, keyed by member ID."""
        return self._enrolled_members

    # ---------- Public Methods ----------

    def enroll_member(self, member):
        """
        Attempt to enroll a member in the class if capacity allows.

        Args:
            member (Member): The member to enroll.

        Returns:
            bool: True if enrollment succeeded, False if class is full.
        """
        if (
            member
            and member.id not in self._enrolled_members
            and self.current_enrollments < self._capacity
        ):
            self._enrolled_members[member.id] = member  # Add member to enrolled members
            return True
        return False

    def cancel_booking(self, member):
        """
        Cancel a member's booking for this class.

        Args:
            member (Member): The member to remove.

        Returns:
            bool: Always returns True (operation is idempotent).
        """
        if member:
            self._enrolled_members.pop(
                member.id, None
            )  # Remove member if present, do nothing otherwise
            return True
        return False

    def remove(self):
        """
        Remove this class from all enrolled members and from the assigned trainer.
        Calls the appropriate removal methods on each member and the trainer.
        """
        print("Removing class from each registered member")
        for member in self._enrolled_members.values():
            member.remove_class_booking(
                self
            )  # Remove this class from each member's bookings

        print("Remove class from trainer")
        if self._trainer:
            self._trainer.remove_class(
                self
            )  # Remove this class from the trainer's assigned classes

    def __str__(self):
        """
        Return a string representation of the fitness class, including its name, trainer,
        capacity, current enrollment, and schedule.

        Returns:
            str: Human-readable string describing the class.
        """
        trainer_str = (
            f"{Person.__str__(self._trainer)}, {ID.__str__(self._trainer)}"
            if self._trainer
            else "None"
        )
        return (
            f"FitnessClass - {super().__str__()}\n"
            f"\tName: {self._name}\n"
            f"\tTrainer: {trainer_str}\n"
            f"\tCapacity: {self._capacity}\n"
            f"\tCurrent Enrollments: {self.current_enrollments}\n"
            f"\tSchedule: {self._schedule}"
        )

    @staticmethod
    def class_selection_show_fitness_class(fitness_class):
        trainer_str = (
            Person.__str__(fitness_class.trainer)
            if fitness_class.trainer
            else "No trainer"
        )
        return f"{ID.__str__(fitness_class)}. {fitness_class.name} by {trainer_str}"

    @staticmethod
    def class_selection(available_classes):
        """
        Allows the user to select one or more fitness classes to book from a dictionary of available classes.

        Args:
            available_classes (dict): Dictionary of available FitnessClass instances, keyed by class ID.

        Returns:
            dict: Dictionary of selected FitnessClass instances, keyed by class ID.
        """
        class_bookings = {}
        if available_classes:
            print("\nAvailable classes to book:")
            for cls_obj in available_classes.values():
                print(FitnessClass.class_selection_show_fitness_class(cls_obj))

            print(
                "Enter class numbers to book, separated by commas (or leave blank for none):"
            )
            while True:
                class_input = input("Class numbers: ").strip()
                if not class_input:
                    break  # No classes booked
                try:
                    indices = [
                        int(i.strip()) for i in class_input.split(",") if i.strip()
                    ]
                    good = True
                    for i in indices:
                        try:
                            class_bookings[i] = available_classes[i]
                        except KeyError:
                            print(
                                "One or more numbers are out of range. Please try again."
                            )
                            good = False
                    if good:
                        break
                except ValueError:
                    print(
                        "Invalid input. Please enter numbers separated by commas, or leave blank for none."
                    )
        else:
            print("No classes available.")
        return class_bookings

    class DaysOfWeek(Enum):
        MONDAY = 1
        TUESDAY = 2
        WEDNESDAY = 3
        THURSDAY = 4
        FRIDAY = 5
        SATURDAY = 6
        SUNDAY = 7

        def __str__(self):
            return self.name.capitalize()

    @staticmethod
    def schedule_input():
        """
        Interactively collects all necessary information from the user to create a new FitnessClass instance.
        Includes validation for class name, trainer selection, capacity, schedule, and member selection.
        """
        schedule = []
        print(
            "Enter class schedule. For each session, select the day and enter the time."
        )
        print("Type 'done' when finished.")
        while True:
            # Show day options
            day = TUI.TakeInput(
                "enum",
                "Day",
                {"atleast": 1, "atmost": 1, "class": FitnessClass.DaysOfWeek},
            )
            # Time input with validation
            time = TUI.TakeInput("time", "Time")
            # Check for overlap
            if (day, time) in schedule:
                print(f"Error: {day} at {time} is already scheduled.")
                continue

            schedule.append((day, time))
            print(f"Added: {day} at {time}")

        return schedule

    @staticmethod
    def validate_name(name):
        if not name:
            raise ErrorInputString("Class name cannot be empty.")
        if len(name) > 50:
            raise ErrorInputString("Class name too long (max 50 chars).")
        return name.title()

    @staticmethod
    def validate_capacity(capacity):
        if capacity <= 0:
            raise ErrorInputString("Capacity must be positive.")
        return capacity

    @staticmethod
    def input(available_trainers=None, available_members=None):
        """
        Interactively collects all necessary information from the user to create a new FitnessClass instance.
        Includes validation for class name, trainer selection, capacity, schedule, and member selection.

        Args:
            available_trainers (dict, optional): Dictionary of available Trainer instances, keyed by trainer ID.
            available_members (dict, optional): Dictionary of available Member instances, keyed by member ID.

        Returns:
            FitnessClass: The newly created FitnessClass instance.
        """
        # --- Name input ---
        name = None
        while True:
            name = TUI.TakeInput("str", "Fitness Class Name")
            try:
                name = FitnessClass.validate_name(name)
                break
            except ErrorInputString as e:
                print(e)

        # --- Trainer selection ---
        from .Trainer import Trainer

        trainer_dict = TUI.TakeInput(
            "dict",
            "Trainer",
            {
                "class": Trainer,
                "atleast": 0,
                "atmost": 1,
                "show": (lambda x: f"{x.id}. {x.name}"),
                "items": available_trainers,
            },
        )
        trainer = (
            trainer_dict[list(trainer_dict.keys())[0]]
            if len(trainer_dict) > 0
            else None
        )

        # --- Capacity input ---
        capacity = None
        while True:
            capacity = TUI.TakeInput("int", "Capacity")
            try:
                capacity = FitnessClass.validate_capacity(capacity)
                break
            except ErrorInputString as e:
                print(e)

        # --- Schedule input ---
        # schedule = FitnessClass.schedule_input()
        schedule = TUI.TakeInput(
            "repeat",
            "Schedule",
            {
                "type": "pair",
                "label": "Schedule",
                "atleast": 1,
                "atmost": 5,
                "type1": "enum",
                "type2": "time",
                "label1": "Day",
                "label2": "Time",
                "container1": {
                    "class": FitnessClass.DaysOfWeek,
                    "atleast": 1,
                    "atmost": 1,
                },
                "show": (lambda x: f"{x[0]} at {x[1]}"),
                "validate": (
                    lambda schedules, schedule: (
                        schedule not in schedules,
                        f"Repeated Schedule {schedule} is already in the schedule!"
                        if schedule in schedules
                        else None,
                    )
                ),
            },
        )

        # --- Member selection ---
        from .Member import Member

        members = TUI.TakeInput(
            "dict",
            "Members",
            {
                "class": Member,
                "atleast": 0,
                "atmost": len(available_members),
                "show": (lambda x: f"{x.id}. {Person.__str__(x)}"),
                "items": available_members,
            },
        )

        # --- Create and return the FitnessClass instance ---
        return FitnessClass(name, capacity, schedule, trainer, members)

    def get_input_steps(available_trainers=None, available_members=None):
        steps = []
        steps.append(
            {
                "label": "Name",
                "key": "name",
                "type": "str",
                "validate": FitnessClass.validate_name,
            }
        )
        from .Trainer import Trainer

        steps.append(
            {
                "label": "Trainer",
                "key": "trainer",
                "type": "dict",
                "container": {
                    "class": Trainer,
                    "atleast": 0,
                    "atmost": 1,
                    "show": (lambda x: f"{x.id}. {x.name}" if x else "None"),
                    "items": available_trainers,
                },
            }
        )
        steps.append(
            {
                "label": "Capacity",
                "key": "capacity",
                "type": "int",
                "validate": FitnessClass.validate_capacity,
            }
        )
        steps.append(
            {
                "label": "Schedule",
                "key": "schedule",
                "type": "repeat",
                "container": {
                    "label": "Day and Time",
                    "type": "pair",
                    "type1": "enum",
                    "type2": "time",
                    "label1": "Day",
                    "label2": "Time",
                    "atleast": 1,
                    "atmost": 5,
                    "container1": {
                        "class": FitnessClass.DaysOfWeek,
                        "atleast": 1,
                        "atmost": 1,
                    },
                    "show": (lambda x: f"{x[0]} at {x[1]}"),
                    "validate": (
                        lambda schedules, schedule: (
                            schedule not in schedules,
                            f"Repeated Schedule {schedule} is already in the schedule!",
                        )
                    ),
                },
            }
        )
        from .Member import Member

        steps.append(
            {
                "label": "Members",
                "key": "members",
                "type": "dict",
                "container": {
                    "class": Member,
                    "atleast": 0,
                    "atmost": len(available_members),
                    "show": (lambda x: f"{x.id}. {Person.__str__(x)}"),
                    "items": available_members,
                },
            }
        )
        return steps

    @staticmethod
    def create_from_dict(answers):
        if answers is None:
            return None
        trainer_dict = answers["trainer"]
        trainer = (
            trainer_dict[list(trainer_dict.keys())[0]]
            if len(trainer_dict) > 0
            else None
        )
        fc = FitnessClass(
            answers["name"],
            answers["capacity"],
            answers["schedule"],
            trainer,
            answers["members"],
        )
        return fc
    
    def output_steps(self):
        from .Trainer import Trainer
        from .Member import Member
        from datetime import datetime
        steps = [
            {
                "label": "Name",
                "key": "name",
                "type": "str",
                "value": self.name
            },
            {
                "label": "Trainer",
                "key": "trainer",
                "type": Trainer,
                "show": lambda x: f"{x.id}. {x.name}" if x else "None",
                "value": self.trainer
            },
            {
                "label": "Capacity",
                "key": "capacity",
                "type": "int",
                "value": self.capacity
            },
            {
                "label": "Schedule",
                "key": "schedule",
                "type": "list",
                "container": {
                    "class": (FitnessClass.DaysOfWeek, datetime.time),
                    "show": lambda x: f"{x[0]} at {x[1]}",
                    "items": self.schedule
                }
            },
            {
                "label": "Members",
                "key": "members",
                "type": "dict",
                "container": {
                    "class": Member,
                    "show": lambda x: f"{x.id}. {Person.__str__(x)}",
                    "items": self.enrolled_members
                }
            }
        ]
        return steps
    


# Example usage (assuming Trainer and Member have __str__ methods):
if __name__ == "__main__":
    from .Member import Member, MembershipType, FitnessGoals
    from .Trainer import Trainer, Specialization
    from .FitnessClass import FitnessClass

    # Create a Trainer (inherits from Person)
    trainer = Trainer("Bob", "Builder", Specialization.Yoga)

    # Create Members (inherits from Person)

    member1 = Member(
        "Alice",
        "Wonderland",
        30,
        MembershipType.Basic,
        [FitnessGoals.Endurance, FitnessGoals.MuscleGain],
        {},
    )
    member2 = Member(
        "Bob",
        "Builder",
        23,
        MembershipType.VIP,
        [FitnessGoals.WeightLoss, FitnessGoals.MuscleGain],
        {},
    )

    # Create a FitnessClass and assign the trainer
    fitness_class = FitnessClass("Yoga", 2, "2024-06-01 09:00", trainer)

    # Print class details
    print(fitness_class)

    # Enroll members
    print("Enroll Alice:", fitness_class.enroll_member(member1))  # Should be True
    print("Enroll John:", fitness_class.enroll_member(member2))  # Should be True

    print("hello")
    print(member1)

    # Try enrolling Alice again (should be False)
    print(
        "Enroll Alice again:", fitness_class.enroll_member(member1)
    )  # Should be False (already enrolled)

    # Show current enrollments
    print("Current Enrollments:", fitness_class.current_enrollments)  # Should be 2

    # Cancel Alice's booking
    print("Cancel Alice:", fitness_class.cancel_booking(member1))  # Should be True

    # Show current enrollments after cancellation
    print("Current Enrollments:", fitness_class.current_enrollments)  # Should be 1

    # Print updated class details
    print(fitness_class)

    # Show all classes
    print("\nAll Fitness Classes:")
    for fc in FitnessClass.ALL_CLASSES_LIST.values():
        print(fc)

    FitnessClass.input(
        {trainer.id: trainer}, {member1.id: member1, member2.id: member2}
    )

    print(FitnessClass.ALL_CLASSES_LIST)
