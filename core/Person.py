import re
from .TUI import TUI
from .Error import ErrorInputString

class Person:
    """
    Represents a person with a validated first and last name.

    Class Attributes:
        MAX_FIRST_NAME_LEN (int): Maximum allowed length for the first name.
        MAX_LAST_NAME_LEN (int): Maximum allowed length for the last name.
    """

    MAX_FIRST_NAME_LEN = 30
    MAX_LAST_NAME_LEN = 20

    def __init__(self, firstName, lastName):
        """
        Initializes a Person instance with a first and last name.

        Args:
            firstName (str): The person's first name.
            lastName (str): The person's last name (will be stored in uppercase).
        """
        super().__init__()
        self._firstName = " ".join(word.capitalize() for word in firstName.split())
        self._lastName = lastName.upper()

    @property
    def firstName(self):
        """str: The person's first name."""
        return self._firstName

    @property
    def lastName(self):
        """str: The person's last name (in uppercase)."""
        return self._lastName

    @property
    def name(self):
        """str: Full name in the format 'Name: FirstName LASTNAME'."""
        return f"Name: {self._firstName} {self._lastName}"

    def __str__(self):
        """
        Returns a string representation of the person.

        Returns:
            str: The formatted full name.
        """
        return self.name

    @staticmethod
    def title_case(name):
        """Helper to capitalize each word in the first name."""
        return " ".join(word.capitalize() for word in name.split())

    @staticmethod
    def validate_first_name(first):
        """
        Validates the first name of a person.

        Args:
            first (str): The first name to validate.

        Returns:
        """
        if len(first) == 0:
            raise ErrorInputString("First name cannot be empty.")
        if len(first) > Person.MAX_FIRST_NAME_LEN:
            raise ErrorInputString(f"First name too long (>{Person.MAX_FIRST_NAME_LEN} characters).")
        if not re.fullmatch(r"[A-Za-z ]+", first):
            raise ErrorInputString("First name must contain only letters and spaces.")
        return Person.title_case(first)

    @staticmethod
    def validate_last_name(last):
        """
        Validates the last name of a person.

        Args:
            last (str): The last name to validate.

        Returns:
        """
        if len(last) == 0:
            raise ErrorInputString("Last name cannot be empty.")
        if len(last) > Person.MAX_LAST_NAME_LEN:
            raise ErrorInputString(f"Last name too long (>{Person.MAX_LAST_NAME_LEN} characters).")
        if " " in last:
            raise ErrorInputString("Last name cannot contain spaces.")
        if not last.isalpha():
            raise ErrorInputString("Last name must contain only letters.")
        return last.capitalize()

    @classmethod
    def get_input_steps(cls):
        return [
            {
                "label": "First Name",
                "type": "str",
                "container": None,
                "validate": Person.validate_first_name,
                "key": "first_name"
            },
            {
                "label": "Last Name ",
                "type": "str",
                "container": None,
                "validate": Person.validate_last_name,
                "key": "last_name"
            }
        ]

    @classmethod
    def input(cls):
        """
        Prompts the user for a valid first and last name, performing validation on input.

        Returns:
            tuple: (firstName, lastName) with proper formatting.
        """
        # First name input and validation
        try:
            while first := TUI.TakeInput("str", "First Name"):
                try:
                    first = Person.validate_first_name(first)
                    break
                except ErrorInputString as e:
                    print(e.message)
        except TUI.Back:
            return None
        # Last name input and validation
        try:
            while last := TUI.TakeInput("str", "Last Name"):
                try:
                    last = Person.validate_last_name(last)
                    break
                except ErrorInputString as e:
                    print(e.message)
        except TUI.Back:
            return None
        return (first, last)

    def get_output_steps(self):
        return [
            {
                "label": "First Name",
                "key": "firstName",
                "container": None,
                "type": "str",
                "value": self.firstName
            }, 
            {
                "label": "Last Name",
                "key": "lastName",
                "container": None,
                "type": "str",
                "value": self.lastName
            }
        ]


# Demo/testing block
if __name__ == "__main__":

    print("Create a new Person:")
    steps = Person.get_input_steps()
    answers = TUI.StepsTraverse(steps)
    print(answers)
    person = Person(*[answers[step["key"]] for step in steps])
    print(type(person), person)
    steps = person.get_output_steps()
    TUI.Output(steps)