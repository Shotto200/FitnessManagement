from enum import Enum
from .Trainer import Trainer
from .Member import Member
from .Menu import Entity, RegisterRemoveMenu
from .FitnessClass import FitnessClass
from .UI import UI
from .Error import ErrorInputString


class FitnessClassModifyOption(Enum):
    """
    Enum representing the different modification options available for a FitnessClass.
    """

    MODIFY_NAME = 1
    ADD_REMOVE_TRAINER = 2
    MODIFY_CAPACITY = 3
    MODIFY_ENROLLMENTS = 4
    MODIFY_SCHEDULE = 5
    VIEW_CLASS = 6
    BACK = 7

    def __str__(self):
        return self.name.replace("_", " ").title()


def modify_fitness_class_menu():
    """
    Presents a menu to modify various attributes of a FitnessClass instance using TUI.
    Allows the user to select an option and performs the corresponding modification.

    Returns:
        None
    """
    ui = UI()
    # Select fitness class
    steps = [
            {
                "label": "Select a Fitness Class",
                "key": "fitness_class",
                "type": "dict",
                "container": {
                    "class": FitnessClass,
                    "items": FitnessClass.ALL_CLASSES_LIST,
                    "show": lambda x: f"{x.id}. {x.name} by {x.trainer.name if x.trainer else 'No trainer'}",
                    "atleast": 1,
                    "atmost": 1,
                },
            }
        ]

    try:
        answers = ui.StepsTraverse(steps)
        fitness_class = answers.get("fitness_class", None)
        if fitness_class is None:
            return
    except UI.Back:
        raise UI.Back
    while FitnessClass.ALL_CLASSES_LIST and len(FitnessClass.ALL_CLASSES_LIST) > 0:
        print(
            f"\nModifying Fitness Class: {fitness_class.name} (ID: {fitness_class.id})"
        )

        # Main menu options
        steps = [
            {
                "label": "Select an option",
                "key": "option",
                "type": "enum",
                "container": {
                    "class": FitnessClassModifyOption,
                    "atleast": 1,
                    "atmost": 1,
                },
            }
        ]

        try:
            answers = ui.StepsTraverse(steps)
            option = answers.get("option", None)
        except UI.Back:
            continue

        if option == FitnessClassModifyOption.MODIFY_NAME:
            steps = [
                {
                    "label": "Enter new class name",
                    "key": "new_name",
                    "type": "str",
                    "validate": lambda x: x.strip().title(),
                }
            ]
            try:
                answers = ui.StepsTraverse(steps)
                new_name = answers.get("new_name")
                if new_name is None:
                    continue
                fitness_class._name = new_name
                print("Class name updated.")
            except UI.Back:
                continue

        elif option == FitnessClassModifyOption.ADD_REMOVE_TRAINER:
            print(f"Current trainer: {fitness_class.trainer}")

            steps = [
                {
                    "label": "Select trainer action",
                    "key": "trainer_action",
                    "type": "enum",
                    "container": {
                        "class": Enum(
                            "TrainerAction", ["ADD_CHANGE", "REMOVE", "BACK"]
                        ),
                        "atleast": 1,
                        "atmost": 1,
                    },
                }
            ]

            try:
                answers = ui.StepsTraverse(steps)
                action = answers.get("trainer_action", None)
                if action is None:
                    continue
            except UI.Back:
                continue

            if action.name == "ADD_CHANGE":
                if not Trainer.ALL_TRAINER_LIST:
                    print("No Trainers!")
                    continue

                steps = [
                    {
                        "label": "Select trainer",
                        "key": "trainer",
                        "type": "dict",
                        "container": {
                            "class": Trainer,
                            "items": {
                                t.id: t for t in Trainer.ALL_TRAINER_LIST.values()
                            },
                            "show": lambda x: f"{x.name} ({x.specialization})",
                            "atleast": 1,
                            "atmost": 1,
                        },
                    }
                ]

                try:
                    answers = ui.StepsTraverse(steps)
                    trainer = answers.get("trainer", None)
                    if trainer is None:
                        continue
                    fitness_class.trainer = trainer
                    trainer.assign_class(fitness_class)
                    print("Trainer assigned.")
                except UI.Back:
                    continue

            elif action.name == "REMOVE":
                if fitness_class.trainer:
                    fitness_class.trainer.remove_class(fitness_class)
                    fitness_class.trainer = None
                    print("Trainer removed.")
                else:
                    print("No trainer to remove.")

        elif option == FitnessClassModifyOption.MODIFY_CAPACITY:
            steps = [
                {
                    "label": "Enter new capacity",
                    "key": "new_capacity",
                    "type": "int",
                    "validate": lambda x: x
                    if x <= 0 or fitness_class.current_enrollments <= x
                    else ErrorInputString(
                        "New capacity cannot be less than current enrollments or 0."
                    ),
                }
            ]

            try:
                answers = ui.StepsTraverse(steps)
                new_capacity = answers.get("new_capacity", None)
                if new_capacity is None:
                    continue
                if new_capacity < fitness_class.current_enrollments:
                    print("New capacity cannot be less than current enrollments.")
                else:
                    fitness_class._capacity = new_capacity
                    print("Capacity updated.")
            except UI.Back:
                continue

        elif option == FitnessClassModifyOption.MODIFY_ENROLLMENTS:
            steps = [
                {
                    "label": "Select enrollment action",
                    "key": "enrollment_action",
                    "type": "enum",
                    "container": {
                        "class": Enum("EnrollmentAction", ["ADD", "REMOVE", "BACK"]),
                        "atleast": 1,
                        "atmost": 1,
                    },
                }
            ]

            try:
                answers = ui.StepsTraverse(steps)
                action = answers.get("enrollment_action", None)
                if action is None:
                    continue
            except UI.Back:
                continue

            if action.name == "ADD":
                if not Member.ALL_MEMBER_LIST:
                    print("No Members!")
                    continue

                steps = [
                    {
                        "label": "Select member to enroll",
                        "key": "member",
                        "type": "dict",
                        "container": {
                            "class": Member,
                            "items": {m.id: m for m in Member.ALL_MEMBER_LIST.values()},
                            "show": lambda x: f"{x.name}",
                            "atleast": 1,
                            "atmost": 1,
                        },
                    }
                ]

                try:
                    answers = ui.StepsTraverse(steps)
                    member = answers.get("member", None)
                    if member is None:
                        continue
                    if fitness_class.enroll_member(member):
                        member.book_class(fitness_class)
                        print("Member enrolled.")
                    else:
                        print("Class is full or already enrolled.")
                except UI.Back:
                    continue

            elif action.name == "REMOVE":
                if not fitness_class.enrolled_members:
                    print("No Members!")
                    continue

                steps = [
                    {
                        "label": "Select member to remove",
                        "key": "member",
                        "type": "dict",
                        "container": {
                            "class": Member,
                            "items": {
                                m.id: m for m in fitness_class.enrolled_members.values()
                            },
                            "show": lambda x: f"{x.name}",
                            "atleast": 1,
                            "atmost": 1,
                        },
                    }
                ]

                try:
                    answers = ui.StepsTraverse(steps)
                    member = answers.get("member", None)
                    if member is None:
                        continue
                    fitness_class.cancel_booking(member)
                    member.remove_class_booking(fitness_class)
                    print("Member removed from class.")
                except UI.Back:
                    continue

        elif option == FitnessClassModifyOption.MODIFY_SCHEDULE:
            steps = [
                {
                    "label": "Select schedule action",
                    "key": "schedule_action",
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
                choice = answers.get("schedule_action", None)
                if choice is None:
                    continue
            except UI.Back:
                break

            if choice == RegisterRemoveMenu.REGISTER:
                # schedule = FitnessClass.schedule_input()
                steps = [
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
                ]
                answers = ui.StepsTraverse(steps)
                schedule = answers.get("schedule", None)
                if schedule is None:
                    continue
                fitness_class.schedule = schedule
                # print("Schedule updated.")
            elif choice == RegisterRemoveMenu.REMOVE:
                if not fitness_class.schedule:
                    print("No schedules!")
                    continue

                steps = [
                    {
                        "label": "Select schedule to remove",
                        "key": "schedule",
                        "type": "dict",
                        "container": {
                            "class": str,
                            "items": {
                                i: s for i, s in enumerate(fitness_class.schedule)
                            },
                            "show": lambda x: str(x),
                            "atleast": 1,
                            "atmost": 1,
                        },
                    }
                ]

                try:
                    answers = ui.StepsTraverse(steps)
                    schedule = answers.get("schedule", None)
                    if schedule is None:
                        continue
                    fitness_class.schedule_remove(schedule)
                    print("Schedule removed.")
                except UI.Back:
                    continue

        elif option == FitnessClassModifyOption.VIEW_CLASS:
            # print(fitness_class)
            ui.Output(fitness_class.output_steps())

        elif option == FitnessClassModifyOption.BACK:
            break
        elif option == None:
            break
