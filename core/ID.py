"""
ID class
"""


class ID:
    """
    Base class to provide unique, auto-incrementing IDs for subclasses.

    Attributes:
        IDValue (int): Class variable to keep track of the next available ID.
    """

    IDValue = 1  # Class variable for tracking the next available ID

    def __init_subclass__(cls):
        """
        Resets the IDValue counter for each subclass.
        Ensures that each subclass has its own independent ID sequence.
        """
        super().__init_subclass__()
        cls.IDValue = 1  # Reset ID counter for the subclass

    def __init__(self):
        """
        Assigns a unique ID to the instance upon creation.
        Increments the class-level ID counter for the next instance.
        """
        cls = type(self)
        self._id = cls.IDValue  # Assign current ID value to the instance
        cls.IDValue += 1  # Increment the ID for the next instance

    @property
    def id(self):
        """
        Returns the unique ID of the instance.

        Returns:
            int: The unique ID assigned to the instance.
        """
        return self._id

    def __str__(self):
        """
        Returns a string representation of the ID.

        Returns:
            str: The ID in the format 'ID: <id>'.
        """
        return f"ID: {self._id}"

    def __repr__(self):
        """
        Returns the string representation of the instance for debugging.

        Returns:
            str: The string representation of the instance.
        """
        return self.__str__()


if __name__ == "__main__":
    test_id = ID()
    print(test_id)
    test_id2 = ID()
    print(test_id2)
    print(test_id.id)

    class ID:
        def __init_subclass__(cls):
            super().__init_subclass__()
            cls.IDValue = 0

        def __init__(self):
            cls = type(self)
            self._id = cls.IDValue
            cls.IDValue += 1

        @property
        def id(self):
            return self._id

    class Person:
        def __init__(self, firstName, lastName):
            self._firstName = firstName
            self._lastName = lastName

        @property
        def firstName(self):
            return self._firstName

        @property
        def lastName(self):
            return self._lastName

    class Member(ID, Person):
        def __init__(self, firstName, lastName, age):
            ID.__init__(self)
            Person.__init__(self, firstName, lastName)
            self._age = age

    class Trainer(ID, Person):
        def __init__(self, firstName, lastName, specialty):
            ID.__init__(self)
            Person.__init__(self, firstName, lastName)
            self._specialty = specialty

    m1 = Member("Alice", "Smith", 25)
    m2 = Member("Bob", "Jones", 30)
    t1 = Trainer("Jane", "Doe", "Yoga")
    t2 = Trainer("John", "Doe", "Weights")

    print(m1.id, m2.id)  # 0 1
    print(t1.id, t2.id)  # 0 1
