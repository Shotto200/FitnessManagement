from .Error import ErrorInputString
from enum import Enum
from datetime import datetime

class TUI:
    class Back(Exception):
        pass

    class InvalidInput(Exception):
        def __init__(self, message):
            self.message = message
            super().__init__(self.message)
    @staticmethod
    def TakeInput(type, label, selector=None):
        label = label + ": > "
        while True:
            try:
                if type == "str":
                    value = input(label).strip()
                    if value == "back":
                        raise TUI.Back
                    if not value:
                        print("Input cannot be empty. Please try again.")
                        continue
                    return value
                elif type == "int":
                    value = input(label).strip()
                    if value == "back":
                        raise TUI.Back
                    try:
                        return int(value)
                    except ValueError:
                        print("Invalid input. Please enter a valid number.")
                        continue
                elif type == "float":
                    value = input(label).strip()
                    if value == "back":
                        raise TUI.Back
                    try:
                        return float(value)
                    except ValueError:
                        print("Invalid input. Please enter a valid number.")
                        continue
                elif type == "time":
                    value = input(label).strip()
                    if value == "back":
                        raise TUI.Back
                    try:
                        time = datetime.strptime(value, "%H:%M")
                        return f"{time.hour}:{time.minute:02d}"
                    except ValueError:
                        print("Invalid input. Please enter a valid time in 24-hour format (e.g., 14:00).")
                        continue
                elif type == "repeat":
                    atleast = selector["atleast"]
                    atmost = selector["atmost"]
                    result = []
                    if atleast == 0:
                        if input("Leave schedule empty? press any key to continue, press 'y' to leave empty: > ") == "y":
                            return result
                    while atmost > 0:
                        try:
                            print(f"Repeat input: {selector['label']}, atmost: {atmost}, atleast: {atleast}")
                            item = TUI.TakeInput(selector["type"], selector["label"], selector)
                            validation = selector.get("validate")
                            evaluation = validation(result, item) if validation else None
                            if validation and not evaluation[0]:
                                print(f"Invalid input: {evaluation[1]}")
                                continue
                            result.append(item)
                            atmost -= 1
                            atleast = atleast -1 if atleast > 0 else 0
                            if atleast == 0 and input("Add another? press any key to continue, press 'n' to stop: > ") == "n":
                                break
                        except TUI.Back:
                            break
                    return result
                elif type == "pair":
                    try:
                        print(f"Pair input: {selector['label1']} and {selector['label2']}")
                        item1 = TUI.TakeInput(selector["type1"], selector["label1"], selector.get("container1"))
                        item2 = TUI.TakeInput(selector["type2"], selector["label2"], selector.get("container2"))
                        return (item1, item2)
                    except TUI.Back:
                        return None
                elif type == "enum":
                    user_enum = selector["class"]
                    enum_atleast_selection = selector["atleast"]
                    enum_atmost_selection = selector["atmost"]
                    check_is_enum = False
                    try:
                        check_is_enum = user_enum is not None and issubclass(user_enum, Enum)
                    except TypeError as e:
                        check_is_enum = False
                        raise TUI.InvalidInput("f{e}")
                    if not check_is_enum:
                        raise TUI.InvalidInput("Enum parameter must be an instance of Enum and not None")
                    # Show all enums for this enum class
                    show_label = f"Select atleast {enum_atleast_selection} and atmost {enum_atmost_selection} of the following options"
                    if enum_atleast_selection == 0:
                        show_label += " leave blank for none"

                    steps = [
                        {
                            "label": show_label,
                            "type": "enum",
                            "container": {
                                "class": user_enum,
                            }
                        }
                    ]
                    TUI.Output(steps)
                    result = []
                    user_string = input(label).strip()
                    if user_string == "back":
                        raise TUI.Back
                    elif user_string == "" and enum_atleast_selection == 0:
                        return result
                    elif user_string == "" and enum_atleast_selection != 0:
                        raise ValueError(f"Please enter atleast {enum_atleast_selection} numbers")
                    digits = [int(x) for x in user_string.split(",") if x.strip().isdigit()]
                    if len(digits) == 0: # there should be atleast one digit here becasuse we handled the empty case above
                        raise ValueError(f"Please enter a list of numbers separated by commas")
                    if len(digits) < enum_atleast_selection:
                        raise ValueError(f"Please enter atleast {enum_atleast_selection} numbers")
                    if len(digits) > enum_atmost_selection:
                        raise ValueError(f"Please enter atmost {enum_atmost_selection} numbers")
                    for digit in digits:
                        if not 1 <= digit < len(user_enum._member_names_) + 1:
                            raise IndexError(f"Please enter a number between 1 and {len(user_enum._member_names_)}")
                        result.append(user_enum[user_enum._member_names_[digit - 1]])
                    if enum_atleast_selection == 1 and enum_atmost_selection == 1:
                        return result[0]
                    return result
                elif type == "dict":
                    user_dict_item_class = selector["class"]
                    dict_atleast_selection = selector["atleast"]
                    dict_atmost_selection = selector["atmost"]
                    dict_item_show = selector["show"]
                    dict_items = selector["items"]

                    check_is_dict = False
                    try:
                        check_is_dict = dict_items is not None and isinstance(dict_items, dict)
                    except TypeError as e:
                        check_is_dict = False
                        raise TUI.InvalidInput(f"{e}, {dict_items}")
                    if not check_is_dict:
                        raise TUI.InvalidInput(f"Dict parameter must be an instance of dict and not None {dict_items}")

                    check_is_dict_item_show = False
                    try:
                        check_is_dict_item_show = dict_item_show is not None and callable(dict_item_show)
                    except TypeError as e:
                        check_is_dict_item_show = False
                        raise TUI.InvalidInput(f"{e}, {dict_item_show}")
                    if not check_is_dict_item_show:
                        raise TUI.InvalidInput(f"Dict item show parameter must be an instance of callable and not None {dict_item_show}")

                    if len(dict_items) == 0:
                        print(f"No {user_dict_item_class.__name__} to select from")
                        return {}

                    steps = [
                        {
                            "label": f"Select atleast {dict_atleast_selection} and atmost {dict_atmost_selection} of the following options",
                            "type": "dict",
                            "container": {
                                "class": user_dict_item_class,
                                "items": dict_items,
                                "show": dict_item_show
                            }
                        }
                    ]
                    TUI.Output(steps)
                    result = {}
                    user_string = input(label).strip()
                    if user_string == "back":
                        raise TUI.Back
                    elif user_string == "" and dict_atleast_selection == 0:
                        return result
                    elif user_string == "" and dict_atleast_selection != 0:
                        raise ValueError(f"Please enter atleast {dict_atleast_selection} numbers")
                    digits = [int(x) for x in user_string.split(",") if x.strip()]
                    if len(digits) == 0: # there should be atleast one digit here becasuse we handled the empty case above
                        raise ValueError(f"Please enter a list of numbers separated by commas")
                    if len(digits) < dict_atleast_selection:
                        raise ValueError(f"Please enter atleast {dict_atleast_selection} numbers")
                    if len(digits) > dict_atmost_selection:
                        raise ValueError(f"Please enter atmost {dict_atmost_selection} numbers")
                    # check all digits are valid keys in dict_items.keys()
                    for digit in digits:
                        if digit not in dict_items.keys():
                            raise ValueError(f"Please enter a valid number from the list")
                    for digit in digits:
                        result[digit] = dict_items[digit]
                    if dict_atleast_selection == 1 and dict_atmost_selection == 1:
                        return result[digits[0]]
                    return result
                elif type == "list":
                    user_list_item_class = selector["class"]
                    list_atleast_selection = selector["atleast"]
                    list_atmost_selection = selector["atmost"]
                    list_item_show = selector["show"]
                    list_items = selector["items"]

                    check_is_list = False
                    try:
                        check_is_list = list_items is not None and isinstance(list_items, list)
                    except TypeError as e:
                        check_is_list = False
                        raise TUI.InvalidInput(f"{e}, {list_items}")
                    if not check_is_list:
                        raise TUI.InvalidInput(f"List parameter must be an instance of list and not None {list_items}")
                    
                    check_is_list_item_show = False
                    try:
                        check_is_list_item_show = list_item_show is not None and callable(list_item_show)
                    except TypeError as e:
                        check_is_list_item_show = False
                        raise TUI.InvalidInput(f"{e}, {list_item_show}")
                    if not check_is_list_item_show:
                        raise TUI.InvalidInput(f"List item show parameter must be an instance of callable and not None {list_item_show}")
                    
                    steps = [
                        {
                            "label": f"Select atleast {list_atleast_selection} and atmost {list_atmost_selection} of the following options",
                            "type": "list",
                            "container": {
                                "class": user_list_item_class,
                                "items": list_items,
                                "show": list_item_show
                            }
                        }
                    ]
                    TUI.Output(steps)
                    result = []
                    user_string = input(label).strip()
                    if user_string == "back":
                        raise TUI.Back
                    elif user_string == "" and list_atleast_selection == 0:
                        return result
                    elif user_string == "" and list_atleast_selection != 0:
                        raise ValueError(f"Please enter atleast {list_atleast_selection} numbers")
                    digits = [int(x) for x in user_string.split(",") if x.strip()]
                    if len(digits) == 0: # there should be atleast one digit here becasuse we handled the empty case above
                        raise ValueError(f"Please enter a list of numbers separated by commas")
                    if len(digits) < list_atleast_selection:
                        raise ValueError(f"Please enter atleast {list_atleast_selection} numbers")
                    if len(digits) > list_atmost_selection:
                        raise ValueError(f"Please enter atmost {list_atmost_selection} numbers")
                    # for digit in digits:
                    #     if digit not in list_items:
                    #         raise ValueError(f"Please enter a valid number from the list")
                    for digit in digits:
                        result.append(list_items[digit-1])
                    if list_atleast_selection == 1 and list_atmost_selection == 1:
                        return result[0]
                    return result
                else:
                    raise ValueError(f"Invalid input type: {type}")

            except KeyError as e:
                print("KeyError: ", str(e))
                raise
            except ValueError as e:
                print("ValueError: ", str(e))
            except IndexError as e:
                print("IndexError: ", str(e))
            except TypeError as e:
                print("TypeError: ", str(e))
            except KeyboardInterrupt as e:
                print("\nInput cancelled by user: ", str(e))
                raise
            except EOFError as e:
                print("\nEnd of input reached: ", str(e))
                break
            except IOError as e:
                print("IOError: ", str(e))
                raise
            except TUI.Back:
                print("Previous menu!")
                raise
            except TUI.InvalidInput as e:
                print("InvalidInput: ", str(e))
                raise
            except Exception as e:
                print("Exception: ", str(e))
                raise
    
    @staticmethod
    def StepsTraverse(steps):
        answers = {}
        
        for step in steps:
            while True:
                answer = TUI.TakeInput(step["type"], step["label"], step.get("container", None))
                try:
                    if step["type"] != "enum" and step["type"] != "dict" and step["type"] != "repeat" and step["type"] != "list":
                        answer = step["validate"](answer)
                    answers[step["key"]] = answer
                    break
                except ErrorInputString as e:
                    print(e.message)
                except KeyError as e:
                    print(f"Key error. {str(e)}")
                except TUI.Back:
                    return None
                except Exception as e:
                    print(f"An error occurred: {str(e)}")
        return answers
    
    @staticmethod
    def Output(steps):
        for step in steps:
            if step["type"] == "repeat":
                print(f"{step['label']}: ")
                for item in step["container"]["items"]:
                    print(f"\t{step['container']['show'](item)}")
            elif step["type"] == "enum":
                user_enum = step["container"]["class"]
                print(step["label"] + ":")
                for i, name in enumerate(user_enum._member_names_, 1):
                    print(f"\t{i}: {name}")
            elif step["type"] == "dict":
                print(step["label"] + ":")
                for value in step["container"]["items"].values():
                    print(f"\t{step['container']['show'](value)}")
            elif step["type"] == "list":
                print(step["label"] + ":")
                for item in step["container"]["items"]:
                    print(f"\t{step['container']['show'](item)}")
            else:
                show = step.get("show", lambda x: x)
                print(f"{step['label']}: {show(step['value'])}")
    
if __name__ == "__main__":
    # Give an example of enum input usage
    from enum import Enum
    Color = Enum("Color", ["Red", "Green", "Blue"])
    steps = [
        {
            "label": "Favorite Color",
            "key": "favorite_color",
            "type": "enum",
            "container": {
                "class": Color,
                "atleast": 0,
                "atmost": 2
            }
        }
    ]

    TUI.Output(steps)
    answers = TUI.StepsTraverse(steps)
    print(answers)

    class Person:
        def __init__(self, id, name, age):
            self.id = id
            self.name = name
            self.age = age
        def __str__(self):
            return f"{self.id}: {self.name} is {self.age} years old"

    steps = [
        {
            "label": "People",
            "key": "people",
            "type": "dict",
            "container": {
                "class": Person,
                "items": {
                    1: Person(1, "John", 20),
                    2: Person(2, "Jane", 21),
                    3: Person(3, "Jim", 22)
                },
                "show": (lambda x: f"{x.id}: {x.name} is {x.age} years old"),
                "atleast": 0,
                "atmost": 2
            }
        }
    ]

    TUI.Output(steps)
    answers = TUI.StepsTraverse(steps)
    print(answers)
    print(answers["people"])
    for key, person in answers["people"].items():
        print(person)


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
    
    steps = [
        {
            "label": "Schedule",
            "key": "schedule",
            "type": "repeat",
            "container": {
                "type": "pair",
                "items": [
                    (DaysOfWeek.MONDAY, "12:00"),
                    (DaysOfWeek.TUESDAY, "13:00"),
                    (DaysOfWeek.WEDNESDAY, "14:00"),
                    (DaysOfWeek.THURSDAY, "15:00")
                ],
                "type1": "enum",
                "type2": "time",
                "label1": "Day",
                "label2": "Time",
                "container1": {
                    "class": DaysOfWeek,
                    "atleast": 1,
                    "atmost": 1
                },
                "show": (lambda x: f"{x[0]} at {x[1]}"),
                "atleast": 1,
                "atmost": 5,
                "label": "Schedule",
                "validate": (lambda schedules, schedule: (schedule not in schedules, "Repeated Schedule" if schedule in schedules else None))
            }
        }
    ]
    TUI.Output(steps)
    # breakpoint()
    # import pdbp; pdbp.set_trace()
    answers = TUI.StepsTraverse(steps)
    print(answers)

