"""Действия, которые контроллеры передают приложению."""
from enum import Enum


class Action(Enum):
    START = "start"
    BACK = "back"
    QUIT = "quit"
