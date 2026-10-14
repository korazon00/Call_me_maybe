"""Define data models and command-line argument parsing.

This module provides Pydantic models for function definitions,
parameters, and user prompts. It also defines custom exceptions
and handles command-line arguments for the application.
"""

from pydantic import BaseModel, ConfigDict
from argparse import ArgumentParser
from typing import Literal


class ParserError(Exception):
    """Exception raised when a parsing error occurs."""


class Parameters(BaseModel):
    """Represent the type definition of a function parameter.

    Attributes:
        type: The data type of the parameter.
    """

    model_config = ConfigDict(extra="forbid")

    type: Literal['number', 'integer', 'boolean', 'string', 'null']


class Function_definition(BaseModel):
    """Represent a function definition used by the function-calling parser.

    Attributes:
        name: The name of the function.
        description: A description explaining what the function does.
        parameters: A mapping of parameter names to their type definitions.
        returns: The type definition of the function's return value.
    """
    model_config = ConfigDict(extra="forbid")
    name: str

    description: str

    parameters: dict[str, Parameters]

    returns: Parameters


class Prompt(BaseModel):
    """Represent a user prompt that should be processed.

    Attributes:
        prompt: The text of the user's request.
    """

    model_config = ConfigDict(extra="forbid")

    prompt: str


class Parser():
    """Parse and store command-line arguments for the application.

    This class handles the command-line options used to specify the input
    file, output file, and function definitions file.

    Attributes:
        input (str): Path to the input file.
        output (str): Path to the output file.
        functions_definition (str): Path to the function definitions file.
    """
    def get_arguments(self) -> None:
        """Parse command-line arguments and store their values.

        The method reads the optional command-line arguments for the input
        file, output file, and function definitions file. If an argument is
        not provided, its default path is used.

        Returns:
            None: The parsed arguments are stored as instance attributes.
        """

        parser = ArgumentParser()
        parser.add_argument(
            "--input",
            default="data/input/function_calling_tests.json")
        parser.add_argument(
            "--output",
            default="data/output/function_calling_results.json")
        parser.add_argument(
            "--functions_definition",
            default="data/input/functions_definition.json")

        arguments = parser.parse_args()

        self.input: str = arguments.input
        self.output: str = arguments.output
        self.functions_definition: str = arguments.functions_definition
