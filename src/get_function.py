from .loader import Function_definition
from typing import Any


def get_function(name: str, functions: Any) -> Function_definition:
    for function in functions:
        if name == function.name:
            return function
