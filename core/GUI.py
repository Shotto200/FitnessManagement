# GUI.py
# This module implements the graphical user interface for the fitness management system using tkinter.

import tkinter as tk
from tkinter import ttk, messagebox
from enum import Enum
from typing import Any, Dict, List, Optional, Union, Callable
from datetime import datetime

# --- Example Enums and Classes ---
class Color(Enum):
    Red = 1
    Green = 2
    Blue = 3

class Person:
    def __init__(self, id, name, age):
        self.id = id
        self.name = name
        self.age = age
    def __str__(self):
        return f"{self.id}: {self.name} is {self.age} years old"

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

# --- Steps Definition ---
steps = [
    {
        "label": "Favorite Color",
        "key": "favorite_color",
        "type": "enum",
        "container": {
            "class": Color,
            "atleast": 1,
            "atmost": 2
        }
    },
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
            "atleast": 1,
            "atmost": 2
        }
    },
    {
        "label": "Schedule",
        "key": "schedule",
        "type": "repeat",
        "container": {
            "type": "pair",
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
            "label": "Schedule"
        }
    }
]

class GUI:
    class Back(Exception):
        pass
    """
    A simple GUI implementation that follows the same step-based input pattern as TUI.
    Uses tkinter to create a basic one-page application.
    """
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Fitness Management System")
        self.root.geometry("900x600")  # Increased window size
        
        # Main container
        self.main_frame = ttk.Frame(self.root, padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Current step widgets
        self.current_widgets = []
        self.current_vars = []  # Store variables separately
        self.answers = {}
        self.current_step_index = 0
        self.steps = []
        self.error_label = None  # Store reference to error label
        
    def clear_widgets(self):
        """Clear all current widgets from the main frame."""
        # Destroy all widgets in the main frame
        for widget in self.main_frame.winfo_children():
            widget.destroy()
            
        # Clear the current widgets list
        self.current_widgets.clear()
        
        # Clear variables
        self.current_vars.clear()
        
        # Reset error label
        self.error_label = None
        
    def create_enum_widget(self, step: Dict[str, Any]) -> None:
        """Create widgets for enum input."""
        # Create a frame for the options
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.X, pady=10)
        
        # Add label
        label = ttk.Label(frame, text=step["label"], font=("Arial", 12))
        label.pack(pady=5)
        self.current_widgets.append(label)
        
        # Get container info
        container = step["container"]
        atleast = container.get("atleast", 1)
        atmost = container.get("atmost", 1)
        enum_class = container["class"]
        
        # Store selected values
        self.selected_enums = []
        
        # Create checkboxes for multiple selection or radio buttons for single selection
        if atmost > 1:
            # Multiple selection using checkboxes
            for member in enum_class:
                var = tk.BooleanVar()
                self.current_vars.append(var)
                cb = ttk.Checkbutton(
                    frame,
                    text=member.name.replace("_", " ").title(),
                    variable=var,
                    command=lambda m=member, v=var: self._update_enum_selection(m, v)
                )
                cb.pack(anchor=tk.W, pady=2)
                self.current_widgets.append(cb)
        else:
            # Single selection using radio buttons
            var = tk.StringVar()
            self.current_vars.append(var)
            for member in enum_class:
                rb = ttk.Radiobutton(
                    frame,
                    text=member.name.replace("_", " ").title(),
                    value=member.name,
                    variable=var
                )
                rb.pack(anchor=tk.W, pady=2)
            self.current_widgets.append(rb)
        
        # Add error label
        self.error_label = ttk.Label(frame, text="", foreground="red")
        self.error_label.pack(pady=2)
        
        self.current_widgets.extend([frame, self.error_label])
        
    def _update_enum_selection(self, member: Enum, var: tk.BooleanVar) -> None:
        """Update the selected enums list when a checkbox is toggled."""
        if var.get():
            self.selected_enums.append(member)
        else:
            self.selected_enums.remove(member)
        
    def create_str_widget(self, step: Dict[str, Any]) -> None:
        """Create widgets for string input."""
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.X, pady=10)
        
        label = ttk.Label(frame, text=step["label"], font=("Arial", 12))
        label.pack(pady=5)
        
        entry = ttk.Entry(frame, width=40)
        entry.pack(pady=5)
        
        # Add error label
        self.error_label = ttk.Label(frame, text="", foreground="red")
        self.error_label.pack(pady=2)
        
        self.current_widgets.extend([frame, label, entry, self.error_label])
        
    def create_int_widget(self, step: Dict[str, Any]) -> None:
        """Create widgets for integer input."""
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.X, pady=10)
        
        label = ttk.Label(frame, text=step["label"], font=("Arial", 12))
        label.pack(pady=5)
        
        entry = ttk.Entry(frame, width=40)
        entry.pack(pady=5)
        
        # Add error label
        self.error_label = ttk.Label(frame, text="", foreground="red")
        self.error_label.pack(pady=2)
        
        self.current_widgets.extend([frame, label, entry, self.error_label])
        
    def create_float_widget(self, step: Dict[str, Any]) -> None:
        """Create widgets for float input."""
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.X, pady=10)
        
        label = ttk.Label(frame, text=step["label"], font=("Arial", 12))
        label.pack(pady=5)
        
        entry = ttk.Entry(frame, width=40)
        entry.pack(pady=5)
        
        # Add error label
        self.error_label = ttk.Label(frame, text="", foreground="red")
        self.error_label.pack(pady=2)
        
        self.current_widgets.extend([frame, label, entry, self.error_label])
        
    def create_dict_widget(self, step: Dict[str, Any]) -> None:
        """Create widgets for dictionary selection input."""
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.X, pady=10)
        
        # Add label
        label = ttk.Label(frame, text=step["label"], font=("Arial", 12))
        label.pack(pady=5)
        
        # Get container info
        container = step["container"]
        items = container.get("items", {})
        atleast = container.get("atleast", 0)
        atmost = container.get("atmost", 1)
        
        # If no items and atleast is 0, allow empty selection
        if not items:
            if atleast == 0:
                self.answers[step["key"]] = {}
                no_items_label = ttk.Label(frame, text="No items available for selection", font=("Arial", 10))
                no_items_label.pack(pady=5)
                self.current_widgets.extend([frame, label, no_items_label])
                return
            else:
                no_items_label = ttk.Label(frame, text="No items available for selection", font=("Arial", 10))
                no_items_label.pack(pady=5)
                self.current_widgets.extend([frame, label, no_items_label])
                return
            
        # Create checkbuttons for each item
        self.selected_items = {}
        for key, item in items.items():
            var = tk.BooleanVar()
            self.current_vars.append(var)
            cb = ttk.Checkbutton(
                frame,
                text=container["show"](item),
                variable=var,
                command=lambda k=key, v=var: self._update_dict_selection(k, v)
            )
            cb.pack(anchor=tk.W, pady=2)
            self.current_widgets.append(cb)
        
        # Add error label
        self.error_label = ttk.Label(frame, text="", foreground="red")
        self.error_label.pack(pady=2)
        
        self.current_widgets.extend([frame, label, self.error_label])
        
    def _update_dict_selection(self, key: Any, var: tk.BooleanVar) -> None:
        """Update the selected items dictionary when a checkbox is toggled."""
        if var.get():
            self.selected_items[key] = self.steps[self.current_step_index]["container"]["items"][key]
        else:
            self.selected_items.pop(key, None)
            
    def create_repeat_widget(self, step: Dict[str, Any]) -> None:
        """Create widgets for repeat input (e.g., schedule selection)."""
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.X, pady=10)
        
        # Add label
        label = ttk.Label(frame, text=step["label"], font=("Arial", 12))
        label.pack(pady=5)
        
        # Get container info
        container = step["container"]
        atleast = container.get("atleast", 0)
        atmost = container.get("atmost", 5)
        
        # Create a frame for the items
        items_frame = ttk.Frame(frame)
        items_frame.pack(fill=tk.X, pady=5)
        
        # Initialize the items list
        if not hasattr(self, 'repeat_items'):
            self.repeat_items = []
        
        # Add button to add new item
        add_btn = ttk.Button(
            frame,
            text="Add Schedule",
            command=lambda: self._add_repeat_item(step, items_frame)
        )
        add_btn.pack(pady=5)
        
        # Add error label
        self.error_label = ttk.Label(frame, text="", foreground="red")
        self.error_label.pack(pady=2)
        
        self.current_widgets.extend([frame, label, items_frame, add_btn, self.error_label])
        
    def _add_repeat_item(self, step: Dict[str, Any], items_frame: ttk.Frame) -> None:
        """Add a new item to the repeat input."""
        container = step["container"]
        
        # Check if we've reached the maximum number of items
        current_items = self.get_current_input() or []
        if len(current_items) >= container.get("atmost", 5):
            if self.error_label and self.error_label.winfo_exists():
                self.error_label.config(text=f"Maximum number of items ({container.get('atmost', 5)}) reached")
            return
        
        # Create a frame for this item
        item_frame = ttk.Frame(items_frame)
        item_frame.pack(fill=tk.X, pady=2)
        
        # Create widgets for each part of the pair
        if container["type"] == "pair":
            # First part (enum for day)
            day_var = tk.StringVar()
            day_label = ttk.Label(item_frame, text=container["label1"] + ":")
            day_label.pack(side=tk.LEFT, padx=5)
            
            # Get container1 info for day selection
            container1 = container.get("container1", {})
            day_combo = ttk.Combobox(
                item_frame,
                textvariable=day_var,
                values=[day.name for day in container1.get("class", [])],
                state="readonly"
            )
            day_combo.pack(side=tk.LEFT, padx=5)
            
            # Second part (time)
            time_var = tk.StringVar()
            time_label = ttk.Label(item_frame, text=container["label2"] + ":")
            time_label.pack(side=tk.LEFT, padx=5)
            
            # Get container2 info for time input if available
            container2 = container.get("container2", {})
            time_entry = ttk.Entry(item_frame, textvariable=time_var, width=10)
            time_entry.pack(side=tk.LEFT, padx=5)
            
            # Add time validation
            def validate_time(*args):
                time = time_var.get()
                try:
                    if time:
                        datetime.strptime(time, "%H:%M")
                        time_entry.configure(foreground="black")
                    else:
                        time_entry.configure(foreground="black")
                except ValueError:
                    time_entry.configure(foreground="red")
            time_var.trace_add("write", validate_time)
            
            # Remove button
            remove_btn = ttk.Button(
                item_frame,
                text="Remove",
                command=lambda f=item_frame, v=(day_var, time_var): self._remove_repeat_item(f, v)
            )
            remove_btn.pack(side=tk.LEFT, padx=5)
            
            self.current_widgets.extend([item_frame, day_label, day_combo, time_label, time_entry, remove_btn])
            self.current_vars.extend([day_var, time_var])
            
    def _remove_repeat_item(self, frame: ttk.Frame, vars: tuple) -> None:
        """Remove an item from the repeat input."""
        frame.destroy()
        for var in vars:
            self.current_vars.remove(var)
        
    def get_current_input(self) -> Any:
        """Get the current input value based on widget type."""
        if not self.current_widgets:
            return None
            
        current_step = self.steps[self.current_step_index]
        
        # Handle list type
        if current_step["type"] == "list":
            container = current_step["container"]
            atleast = container.get("atleast", 0)
            atmost = container.get("atmost", 1)
            list_items = container["items"]
            
            if atmost > 1:
                # Return list of selected items for multiple selection
                selected_indices = self.selected_items if hasattr(self, 'selected_items') else []
                return [list_items[i] for i in selected_indices]
            else:
                # Return single item for single selection
                for var in self.current_vars:
                    if isinstance(var, tk.StringVar):
                        value = var.get()
                        if value:
                            return list_items[int(value)]
                return None

        # Handle repeat type
        if current_step["type"] == "repeat":
            container = current_step["container"]
            if container["type"] == "pair":
                items = []
                # Get all pairs of variables
                for i in range(0, len(self.current_vars), 2):
                    if i + 1 < len(self.current_vars):
                        day_var, time_var = self.current_vars[i], self.current_vars[i + 1]
                        day = day_var.get()
                        time = time_var.get()
                        if day and time:
                            try:
                                # Validate time format
                                datetime.strptime(time, "%H:%M")
                                # Convert day to enum using container1
                                container1 = container.get("container1", {})
                                day_enum = container1.get("class", {})[day]
                                items.append((day_enum, time))
                            except ValueError:
                                if self.error_label and self.error_label.winfo_exists():
                                    self.error_label.config(text="Invalid time format. Please use HH:MM")
                                return None
                return items
            return []
            
        # Handle enum type
        if current_step["type"] == "enum":
            container = current_step["container"]
            atmost = container.get("atmost", 1)
            
            if atmost > 1:
                # Return list of selected enums for multiple selection
                return self.selected_enums if hasattr(self, 'selected_enums') else []
            else:
                # Return single enum for single selection
                for var in self.current_vars:
                    if isinstance(var, tk.StringVar):
                        value = var.get()
                        if value:
                            enum_class = container["class"]
                            return enum_class[value]
                return None
        
        # Handle dict type
        if current_step["type"] == "dict":
            container = current_step["container"]
            atleast = container.get("atleast", 0)
            atmost = container.get("atmost", 1)
            
            # Get the selected items
            selected_items = self.selected_items if hasattr(self, 'selected_items') else {}
            
            # If atleast and atmost are both 1, return the single value
            if atleast == 1 and atmost == 1:
                if selected_items:
                    # Return the first (and only) value
                    return next(iter(selected_items.values()))
                return None
            
            # Otherwise return the dictionary of selected items
            return selected_items
        
        # Then check entry widgets
        for widget in self.current_widgets:
            if isinstance(widget, ttk.Entry):
                value = widget.get()
                if value:
                    try:
                        if current_step["type"] == "int":
                            return int(value)
                        elif current_step["type"] == "float":
                            return float(value)
                        return value
                    except ValueError:
                        pass
        return None
        
    def validate_current_step(self) -> bool:
        """Validate the current step's input."""
        value = self.get_current_input()
        current_step = self.steps[self.current_step_index]
        
        # Handle repeat type
        if current_step["type"] == "repeat":
            container = current_step["container"]
            atleast = container.get("atleast", 0)
            atmost = container.get("atmost", 5)
            
            # If no items and atleast is 0, empty list is valid
            if not value and atleast == 0:
                return True
                
            if len(value) < atleast:
                if self.error_label and self.error_label.winfo_exists():
                    self.error_label.config(text=f"Please add at least {atleast} item(s)")
                return False
            if len(value) > atmost:
                if self.error_label and self.error_label.winfo_exists():
                    self.error_label.config(text=f"Please add at most {atmost} item(s)")
                return False
                
            # Validate each item
            if "validate" in container:
                # Create a copy of the list without the current item for validation
                for i, item in enumerate(value):
                    # Create a list without the current item
                    other_items = value[:i] + value[i+1:]
                    is_valid, error_message = container["validate"](other_items, item)
                    if not is_valid:
                        if self.error_label and self.error_label.winfo_exists():
                            self.error_label.config(text=error_message)
                        return False
            return True
            
        # Special handling for enum type
        if current_step["type"] == "enum":
            container = current_step["container"]
            atleast = container.get("atleast", 1)
            atmost = container.get("atmost", 1)
            
            if atmost > 1:
                # Multiple selection validation
                if len(value) < atleast:
                    if self.error_label and self.error_label.winfo_exists():
                        self.error_label.config(text=f"Please select at least {atleast} option(s)")
                    return False
                if len(value) > atmost:
                    if self.error_label and self.error_label.winfo_exists():
                        self.error_label.config(text=f"Please select at most {atmost} option(s)")
                    return False
                return True
            else:
                # Single selection validation
                if value is None:
                    if self.error_label and self.error_label.winfo_exists():
                        self.error_label.config(text="Please select an option")
                    return False
                return True
        
        # Special handling for dict type
        if current_step["type"] == "dict":
            container = current_step["container"]
            atleast = container.get("atleast", 0)
            atmost = container.get("atmost", 1)
            
            # If atleast and atmost are both 1, we expect a single value
            if atleast == 1 and atmost == 1:
                if value is None:
                    if self.error_label and self.error_label.winfo_exists():
                        self.error_label.config(text="Please select an item")
                    return False
                return True
            
            # For multiple selection, check the length of the dictionary
            if len(value) < atleast:
                if self.error_label and self.error_label.winfo_exists():
                    self.error_label.config(text=f"Please select at least {atleast} item(s)")
                return False
            if len(value) > atmost:
                if self.error_label and self.error_label.winfo_exists():
                    self.error_label.config(text=f"Please select at most {atmost} item(s)")
                return False
            return True
        
        if value is None:
            if self.error_label and self.error_label.winfo_exists():
                self.error_label.config(text="Please enter a value")
            return False
            
        # Use the validation function from the step if it exists
        if "validate" in current_step and current_step["validate"] is not None:
            try:
                validation_result = current_step["validate"](value)
                from core.Error import ErrorInputString
                if isinstance(validation_result, ErrorInputString):
                    if self.error_label and self.error_label.winfo_exists():
                        self.error_label.config(text=str(validation_result))
                    return False
                if isinstance(validation_result, tuple):
                    is_valid, error_message = validation_result
                    if not is_valid:
                        if self.error_label and self.error_label.winfo_exists():
                            self.error_label.config(text=error_message)
                        return False
                return True
            except Exception as e:
                if self.error_label and self.error_label.winfo_exists():
                    self.error_label.config(text=str(e))
                return False
                
        return True
        
    def next_step(self):
        """Move to the next step or finish if all steps are complete."""
        # Store the current answer
        current_step = self.steps[self.current_step_index]
        value = self.get_current_input()
        
        # For dict type with no items and atleast=0, proceed automatically
        if current_step["type"] == "dict":
            container = current_step["container"]
            if not container.get("items", {}) and container.get("atleast", 0) == 0:
                self.answers[current_step["key"]] = {}
                self.current_step_index += 1
                if self.current_step_index >= len(self.steps):
                    self.root.quit()
                    return
                self.show_current_step()
                return
        
        # Validate the input
        if not self.validate_current_step():
            return
            
        # Store the value if validation passes
        self.answers[current_step["key"]] = value
        
        self.current_step_index += 1
        if self.current_step_index >= len(self.steps):
            self.root.quit()
            return
            
        # Show next step
        self.show_current_step()
        
    def back_step(self):
        """Move to the previous step or quit if at the beginning."""
        if len(self.steps) == 1 or self.current_step_index == 0:
            self.root.quit()  # Quit the mainloop to show the previous step
            raise GUI.Back
        if self.current_step_index > 0:
            self.current_step_index -= 1
            self.show_current_step()  # Show the previous step
        else:
            # If we're at the first step, propagate the Back exception
            raise GUI.Back
            
    def show_current_step(self):
        """Display the current step's widgets."""
        self.clear_widgets()
        current_step = self.steps[self.current_step_index]
        
        # Create appropriate widgets based on step type
        if current_step["type"] == "enum":
            self.create_enum_widget(current_step)
        elif current_step["type"] == "str":
            self.create_str_widget(current_step)
        elif current_step["type"] == "int":
            self.create_int_widget(current_step)
        elif current_step["type"] == "float":
            self.create_float_widget(current_step)
        elif current_step["type"] == "dict":
            self.create_dict_widget(current_step)
        elif current_step["type"] == "repeat":
            self.create_repeat_widget(current_step)
        elif current_step["type"] == "time":
            self.create_time_widget(current_step)
        elif current_step["type"] == "list":
            self.create_list_widget(current_step)
            
        # Add navigation buttons
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=20)
        
        back_btn = ttk.Button(button_frame, text="Back", command=self.back_step)
        back_btn.pack(side=tk.LEFT, padx=5)
        
        next_btn = ttk.Button(button_frame, text="Next", command=self.next_step)
        next_btn.pack(side=tk.LEFT, padx=5)
        
        self.current_widgets.append(button_frame)
        
    def StepsTraverse(self, steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Traverse through a series of input steps using a GUI interface.
        """
        self.steps = steps
        self.current_step_index = 0
        self.answers = {}
        
        while True:
            try:
                self.show_current_step()
                self.root.mainloop()
                break  # If we get here, the user completed all steps
            except GUI.Back:
                raise  # Propagate Back exception to caller

        # Validate all answers before returning
        for step in steps:
            if step["type"] not in ["enum", "dict", "repeat"] and "validate" in step:
                try:
                    self.answers[step["key"]] = step["validate"](self.answers[step["key"]])
                except Exception as e:
                    print(f"Validation error: {str(e)}")
                    return None
        
        return self.answers
        
    @staticmethod
    def Output(steps):
        """
        Output the steps in the current GUI window.
        
        Args:
            steps: List of step definitions to output
        """
        # Create a new window for output
        root = tk.Tk()
        root.title("Output")
        root.geometry("900x600")  # Increased window size for output
        
        # Create main frame with padding
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a canvas with scrollbar
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack the canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Add content
        for step in steps:
            if step["type"] == "repeat":
                label = ttk.Label(scrollable_frame, text=f"{step['label']}:", font=("Arial", 12, "bold"))
                label.pack(anchor=tk.W, pady=(10, 5))
                for item in step["container"]["items"]:
                    item_label = ttk.Label(scrollable_frame, text=f"\t{step['container']['show'](item)}")
                    item_label.pack(anchor=tk.W, pady=2)
            elif step["type"] == "enum":
                if "container" in step:
                    user_enum = step["container"]["class"]
                    label = ttk.Label(scrollable_frame, text=f"{step['label']}:", font=("Arial", 12, "bold"))
                    label.pack(anchor=tk.W, pady=(10, 5))
                    for i, name in enumerate(user_enum._member_names_, 1):
                        item_label = ttk.Label(scrollable_frame, text=f"\t{i}: {name}")
                        item_label.pack(anchor=tk.W, pady=2)
                else:
                    # Handle custom enum type with show function
                    show = step.get("show", lambda x: x.name)
                    label = ttk.Label(scrollable_frame, text=f"{step['label']}: {show(step['value'])}", font=("Arial", 12))
                    label.pack(anchor=tk.W, pady=5)
            elif step["type"] == "dict":
                label = ttk.Label(scrollable_frame, text=f"{step['label']}:", font=("Arial", 12, "bold"))
                label.pack(anchor=tk.W, pady=(10, 5))
                if "container" in step:
                    show = step["container"].get("show", lambda x: str(x))
                    for value in step["container"]["items"].values():
                        item_label = ttk.Label(scrollable_frame, text=f"\t{show(value)}")
                        item_label.pack(anchor=tk.W, pady=2)
                else:
                    for key, value in step["value"].items():
                        item_label = ttk.Label(scrollable_frame, text=f"\t{key}: {value}")
                        item_label.pack(anchor=tk.W, pady=2)
            elif step["type"] == "list":
                label = ttk.Label(scrollable_frame, text=f"{step['label']}:", font=("Arial", 12, "bold"))
                label.pack(anchor=tk.W, pady=(10, 5))
                if "container" in step:
                    show = step["container"].get("show", lambda x: str(x))
                    optional = step["container"].get("optional", {})
                    
                    for item in step["container"]["items"]:
                        # Create a frame for each item
                        item_frame = ttk.Frame(scrollable_frame)
                        item_frame.pack(fill=tk.X, pady=2)
                        
                        # Show the item text
                        item_label = ttk.Label(item_frame, text=f"\t{show(item)}")
                        item_label.pack(anchor=tk.W, pady=2)
                        
                        # If optional bar data is provided, create a progress bar
                        if optional and optional.get("type") == "bar":
                            # Get the target and current values
                            target = optional["target"](item)
                            current = optional["current"](item)
                            units = optional["units"](item)
                            
                            # Create a frame for the progress bar
                            bar_frame = ttk.Frame(item_frame)
                            bar_frame.pack(fill=tk.X, padx=20, pady=2)
                            
                            # Create the progress bar
                            progress = ttk.Progressbar(
                                bar_frame,
                                length=200,
                                mode='determinate',
                                maximum=target
                            )
                            progress['value'] = current
                            progress.pack(side=tk.LEFT, padx=5)
                            
                            # Add a label showing the current/target values
                            value_label = ttk.Label(
                                bar_frame,
                                text=f"{current}/{target} {units}"
                            )
                            value_label.pack(side=tk.LEFT, padx=5)
                else:
                    for item in step["value"]:
                        item_label = ttk.Label(scrollable_frame, text=f"\t{item}")
                        item_label.pack(anchor=tk.W, pady=2)
            else:
                # Handle basic types and custom types with show function
                show = step.get("show", lambda x: str(x))
                label = ttk.Label(scrollable_frame, text=f"{step['label']}: {show(step['value'])}", font=("Arial", 12))
                label.pack(anchor=tk.W, pady=5)
        
        # Add close button
        close_btn = ttk.Button(scrollable_frame, text="Close", command=root.destroy)
        close_btn.pack(pady=20)
        
        # Make the window modal
        root.transient(root.master)
        root.grab_set()
        
        # Wait for the window to be closed
        root.wait_window()
        
        # Return to the main window
        if root.master:
            root.master.focus_set()

    def create_time_widget(self, step: Dict[str, Any]) -> None:
        """Create widget for time input."""
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.X, pady=10)
        
        # Add label
        label = ttk.Label(frame, text=step["label"], font=("Arial", 12))
        label.pack(pady=5)
        self.current_widgets.append(label)
        
        # Create time entry
        time_var = tk.StringVar()
        time_entry = ttk.Entry(frame, textvariable=time_var, width=10)
        time_entry.pack(pady=5)
        
        # Add time validation
        def validate_time(*args):
            time = time_var.get()
            try:
                if time:
                    datetime.strptime(time, "%H:%M")
                    time_entry.configure(foreground="black")
                else:
                    time_entry.configure(foreground="black")
            except ValueError:
                time_entry.configure(foreground="red")
        time_var.trace_add("write", validate_time)
        
        # Add placeholder text
        time_entry.insert(0, "HH:MM")
        time_entry.bind("<FocusIn>", lambda e: time_entry.delete(0, tk.END) if time_entry.get() == "HH:MM" else None)
        time_entry.bind("<FocusOut>", lambda e: time_entry.insert(0, "HH:MM") if not time_entry.get() else None)
        
        self.current_widgets.extend([frame, label, time_entry])
        self.current_vars.append(time_var)

    def create_list_widget(self, step: Dict[str, Any]) -> None:
        """Create widgets for list input."""
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.X, pady=10)
        
        # Add label
        label = ttk.Label(frame, text=step["label"], font=("Arial", 12))
        label.pack(pady=5)
        self.current_widgets.append(label)
        
        # Get container info
        container = step["container"]
        list_items = container["items"]
        list_item_show = container["show"]
        
        # Create a frame for filters if optional filters exist
        if "optional" in container and "filter" in container["optional"]:
            filter_frame = ttk.LabelFrame(frame, text="Filters")
            filter_frame.pack(fill=tk.X, pady=5)
            
            # Create filter widgets
            filter_vars = {}
            for idx, (filter_name, filter_func) in sorted(container["optional"]["filter"].items()):
                label_text = "Date:" if filter_name in ("date_time", "time_eaten") else filter_name.replace('_', ' ').title() + ":"
                filter_label = ttk.Label(filter_frame, text=label_text)
                filter_label.pack(side=tk.LEFT, padx=5)
                
                if filter_name in ("date_time", "time_eaten"):
                    unique_dates = sorted(set(item[filter_name].date() if not isinstance(item[filter_name], str) else datetime.strptime(item[filter_name].split()[0], "%Y-%m-%d") for item in list_items))
                    date_var = tk.StringVar()
                    date_combo = ttk.Combobox(filter_frame, textvariable=date_var, state="readonly")
                    date_combo['values'] = [''] + [d.strftime("%Y-%m-%d") for d in unique_dates]
                    date_combo.pack(side=tk.LEFT, padx=5)
                    filter_vars[filter_name] = date_var
                else:
                    filter_var = tk.StringVar()
                    filter_combo = ttk.Combobox(filter_frame, textvariable=filter_var, state="readonly")
                    unique_values = sorted(set(item[filter_name] for item in list_items))
                    filter_combo['values'] = [''] + unique_values
                    filter_combo.pack(side=tk.LEFT, padx=5)
                    filter_vars[filter_name] = filter_var
            
            # Add Apply Filter button
            def apply_filters():
                filtered_items = list_items.copy()
                for idx, (filter_name, filter_func) in sorted(container["optional"]["filter"].items()):
                    value = filter_vars[filter_name].get()
                    if value:
                        if filter_name in ("date_time", "time_eaten"):
                            try:
                                filter_date = datetime.strptime(value, "%Y-%m-%d").date()
                                def get_dt(obj):
                                    dt = obj[filter_name]
                                    if isinstance(dt, str):
                                        try:
                                            return datetime.strptime(dt, "%Y-%m-%d %H:%M:%S.%f")
                                        except ValueError:
                                            try:
                                                return datetime.strptime(dt, "%Y-%m-%d %H:%M:%S")
                                            except ValueError:
                                                return datetime.strptime(dt.split()[0], "%Y-%m-%d")
                                    return dt
                                filtered_items = [item for item in filtered_items 
                                                  if container["optional"]["filter"][idx][1](get_dt(item), filter_date)]
                            except ValueError:
                                continue
                        else:
                            filtered_items = [item for item in filtered_items 
                                              if container["optional"]["filter"][idx][1](item[filter_name], value)]
                # Update the list display
                for widget in items_frame.winfo_children():
                    widget.destroy()
                for item in filtered_items:
                    item_label = ttk.Label(items_frame, text=list_item_show(item))
                    item_label.pack(anchor=tk.W, pady=2)
            
            apply_btn = ttk.Button(filter_frame, text="Apply Filters", command=apply_filters)
            apply_btn.pack(side=tk.LEFT, padx=5)
            
            # Add Clear Filters button
            def clear_filters():
                for var in filter_vars.values():
                    if isinstance(var, tk.StringVar):
                        var.set('')
                for widget in items_frame.winfo_children():
                    widget.destroy()
                for item in list_items:
                    item_label = ttk.Label(items_frame, text=list_item_show(item))
                    item_label.pack(anchor=tk.W, pady=2)
            clear_btn = ttk.Button(filter_frame, text="Clear Filters", command=clear_filters)
            clear_btn.pack(side=tk.LEFT, padx=5)
            self.current_widgets.extend([filter_frame, apply_btn, clear_btn])
        # Create a frame for the list items with scrollbar
        list_container = ttk.Frame(frame)
        list_container.pack(fill=tk.BOTH, expand=True, pady=5)
        scrollbar = ttk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas = tk.Canvas(list_container, yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=canvas.yview)
        items_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=items_frame, anchor=tk.NW)
        for item in list_items:
            item_label = ttk.Label(items_frame, text=list_item_show(item))
            item_label.pack(anchor=tk.W, pady=2)
        def configure_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        items_frame.bind("<Configure>", configure_scroll_region)
        self.error_label = ttk.Label(frame, text="", foreground="red")
        self.error_label.pack(pady=2)
        self.current_widgets.extend([frame, list_container, items_frame, self.error_label])

if __name__ == "__main__":
    app = GUI()
    app.StepsTraverse(steps)
    app.root.mainloop()
