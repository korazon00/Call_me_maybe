from pydantic import BaseModel


class ParserError(Exception):
    """Exception raised when a parsing error occurs."""


class Parameters(BaseModel):
    """Represent the type definition of a function parameter.

    Attributes:
        type: The data type of the parameter.
    """

    type: str


class Function_definition(BaseModel):
    """Represent a function definition used by the function-calling parser.

    Attributes:
        name: The name of the function.
        description: A description explaining what the function does.
        parameters: A mapping of parameter names to their type definitions.
        returns: The type definition of the function's return value.
    """

    name: str

    description: str

    parameters: dict[str, Parameters]

    returns: Parameters


class Prompt(BaseModel):
    """Represent a user prompt that should be processed.

    Attributes:
        prompt: The text of the user's request.
    """

    prompt: str
