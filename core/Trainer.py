"""
### 2. Trainer Class
#### Properties:
- Trainer ID
- Name
- Specialization (e.g., Yoga, Strength Training, Cardio)
- Assigned Classes (List of classes the trainer handles)
#### Methods:
1. Constructor: Initializes trainer details.
2. assign_class(class_obj): Assigns a trainer to a fitness class.
3. view_schedule(): Displays all classes assigned to the trainer.
"""

from enum import Enum
from .Person import Person
from .ID import ID
from .FitnessClass import FitnessClass
from .TUI import TUI


class Specialization(Enum):
    """
    Enum representing possible trainer specializations.
    """

    Yoga = 1
    StrengthTraining = 2
    Cardio = 3

    def __str__(self):
        """
        Returns the name of the specialization.
        """
        return self.name


class Trainer(ID, Person):
    """
    Represents a gym trainer with a specialization and assigned classes.

    Class Attributes:
        ALL_TRAINER_LIST (dict): Registry of all Trainer instances, keyed by trainer ID.
    """

    ALL_TRAINER_LIST = {}

    def __init__(self, firstName, lastName, specialization, assigned_classes=None):
        """
        Initializes a Trainer instance.

        Args:
            firstName (str): Trainer's first name.
            lastName (str): Trainer's last name.
            specialization (Specialization): Trainer's area of expertise.
            assigned_classes (dict, optional): Classes assigned to the trainer, keyed by class ID.
        """
        ID.__init__(self)
        Person.__init__(self, firstName, lastName)
        self._specialization = specialization
        self._assigned_classes = (
            assigned_classes if assigned_classes is not None else {}
        )
        for fclass in self._assigned_classes.values():
            fclass.trainer = self
        Trainer.ALL_TRAINER_LIST[self.id] = self  # Register this trainer instance

    @property
    def specialization(self):
        """
        Returns the trainer's specialization.

        Returns:
            Specialization: The trainer's area of expertise.
        """
        return self._specialization

    @specialization.setter
    def specialization(self, value):
        """
        Sets the trainer's specialization.

        Args:
            value (Specialization): The new specialization.

        Raises:
            ValueError: If value is not a Specialization.
        """
        if isinstance(value, Specialization):
            self._specialization = value
        else:
            raise ValueError("Invalid specialization type.")

    @property
    def assigned_classes(self):
        """
        Returns the trainer's assigned classes.

        Returns:
            dict: Dictionary of assigned FitnessClass instances, keyed by class ID.
        """
        return self._assigned_classes

    def assign_class(self, class_obj):
        """
        Assigns a class to the trainer.

        Args:
            class_obj (FitnessClass): The class to assign.
        """
        if class_obj.id not in self._assigned_classes:
            self._assigned_classes[class_obj.id] = class_obj

    def remove_class(self, class_obj):
        """
        Removes a class from the trainer's assignments.

        Args:
            class_obj (FitnessClass): The class to remove.
        """
        self._assigned_classes.pop(class_obj.id, None)

    def view_schedule(self):
        """
        Returns a formatted string of the trainer's assigned class schedule.

        Returns:
            str: Schedule of assigned classes or a message if none are assigned.
        """
        if not self._assigned_classes:
            return "No classes assigned."
        return "\t" + "\n\t".join(
            f"{c.id}. {c.name}\n\t\t{c.schedule}"
            for c in self._assigned_classes.values()
        )

    def remove(self):
        # remove trainer from fitness classes
        for fclass in self._assigned_classes.values():
            fclass.trainer = None

    def __str__(self):
        """
        Returns a string representation of the trainer, including ID, name, specialization, and assigned classes.

        Returns:
            str: Human-readable trainer information.
        """
        classes = self.view_schedule()
        return (
            f"Trainer  - {ID.__str__(self)}\n"
            f"\t{Person.__str__(self)}\n"
            f"\tSpecialization: {self._specialization}\n"
            f"\tAssigned Classes: \n{classes if classes else 'None'}"
        )

    @staticmethod
    def input(available_classes=None):
        """
        Collects and validates user input to create a new Trainer instance.
        Prompts for name, specialization, and assigned classes.

        Args:
            available_classes (dict, optional): Dictionary of available FitnessClass instances, keyed by class ID.

        Returns:
            Trainer: The newly created Trainer instance.
        """
        # --- Name input using Person's input method ---
        if names := Person.input():
            first_name, last_name = names
        else:
            return None

        # --- Specialization selection ---
        specialization = TUI.TakeInput("enum", "Specialization", {
            "class": Specialization,
            "atleast": 1,
            "atmost": 1
        })

        # --- Assigned classes selection (optional) ---
        assigned_classes = TUI.TakeInput("dict", "Assigned Classes", {
            "class": FitnessClass,
            "atleast": 0,
            "atmost": len(available_classes),
            "show": FitnessClass.class_selection_show_fitness_class,
            "items": available_classes
        })

        # --- Create and return the Trainer instance ---
        return Trainer(first_name, last_name, specialization, assigned_classes)
    
    @classmethod
    def get_input_steps(cls, available_classes={}):
        steps = Person.get_input_steps()
        steps.append({
            "label": "Specialization",
            "key": "specialization",
            "type": "enum",
            "container": {
                "class": Specialization,
                "atleast": 1,
                "atmost": 1
            }
        })
        steps.append({
            "label": "Assigned Classes",
            "key": "assigned_classes",
            "type": "dict",
            "container": {
                "class": FitnessClass,
                "atleast": 0,
                "atmost": len(available_classes),
                "show": FitnessClass.class_selection_show_fitness_class,
                "items": available_classes
            }
        })
        return steps

    @staticmethod
    def create_from_dict(answers):
        if answers is None:
            return None
        return Trainer(
            answers["first_name"],
            answers["last_name"],
            answers["specialization"],
            answers["assigned_classes"]
        )
    
    def output_steps(self):
        steps = [
            {
                "label": "Trainer ID",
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
                "label": "Specialization",
                "key": "specialization",
                "type": Specialization,
                "value": self.specialization
            },
            {
                "label": "Assigned Classes",
                "key": "assigned_classes",
                "type": "dict",
                "container": {
                    "class": FitnessClass,
                    "show": FitnessClass.class_selection_show_fitness_class,
                    "items": self.assigned_classes,
                    "show": lambda x: f"{ID.__str__(x)}. {x.name}"
                }
            }
        ]
        return steps

# Example usage (assuming FitnessClass has a __str__ method)
if __name__ == "__main__":
    # Dummy FitnessClass for demonstration
    from .FitnessClass import FitnessClass

    dummy_classes = {
        1: FitnessClass("Morning Yoga", 1, []),
        2: FitnessClass("Morning Swimming", 1, []),
    }

    trainer = Trainer("Bob", "Builder", Specialization.Yoga)
    trainer.assign_class(dummy_classes[1])
    trainer.assign_class(dummy_classes[2])
    print(trainer)
    print("Schedule:")
    print(trainer.view_schedule())

    new_trainer = Trainer.input(dummy_classes)
    print("\nCreated Trainer:")
    print(new_trainer)
    print("Schedule:")
    print(new_trainer.view_schedule())

    print(Trainer.ALL_TRAINER_LIST)

    steps = Trainer.get_input_steps(dummy_classes)
    answers = TUI.StepsTraverse(steps)
    print(answers)
