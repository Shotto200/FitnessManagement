from enum import Enum
from typing import Any, Dict, List, Optional, Union, Callable
from .TUI import TUI
from .GUI import GUI

class UIType(Enum):
    """Enum for different UI types"""
    TUI = 1
    GUI = 2

class UI:
    _instance = None
    _ui = None
    _ui_type = None

    def __new__(cls, ui_type=None):
        if cls._instance is None:
            cls._instance = super(UI, cls).__new__(cls)
            if ui_type is not None:
                cls._ui_type = ui_type
                cls._ui = cls._instance._create_ui()
        return cls._instance

    def __init__(self, ui_type=None):
        """
        Initialize the UI with the specified type.
        If the UI type is different from the current one, update it.

        Args:
            ui_type: The type of UI to use (TUI or GUI)
        """
        if ui_type is not None and ui_type != self._ui_type:
            self._ui_type = ui_type
            self._ui = self._create_ui()

    def set_ui_type(self, ui_type):
        """
        Change the UI type and recreate the UI instance.

        Args:
            ui_type: The new UI type to use (TUI or GUI)
        """
        if ui_type != self._ui_type:
            self._ui_type = ui_type
            self._ui = self._create_ui()

    def _create_ui(self):
        """
        Create and return the appropriate UI instance based on the UI type.
        """
        if self._ui_type == UIType.TUI:
            return TUI()
        elif self._ui_type == UIType.GUI:
            return GUI()
        else:
            raise ValueError(f"Invalid UI type: {self._ui_type}")

    def StepsTraverse(self, steps):
        """
        Traverse through the steps and collect user input.

        Args:
            steps: List of step configurations

        Returns:
            dict: Dictionary of collected answers
        """
        return self._ui.StepsTraverse(steps)

    def Output(self, steps):
        """
        Display output using the current UI.

        Args:
            steps: List of output configurations
        """
        self._ui.Output(steps)

    class Back(Exception):
        """Exception raised when user wants to go back."""
        pass 