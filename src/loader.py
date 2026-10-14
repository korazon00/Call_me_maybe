"""Load and validate function definitions and prompts from JSON files.

This module provides functions to read JSON files, validate their
content using Pydantic models, and check for duplicate keys and
invalid function or prompt data.
"""

import json
import keyword
from pydantic import ValidationError
from .parser_classes import Function_definition, Prompt, ParserError


def load_functions(json_file: str) -> list[Function_definition]:
    """Load and validate function definitions from a JSON file.

    Args:
        json_file: Path to the JSON file containing function definitions.

    Returns:
        A list of validated function definitions.

    Raises:
        ParserError: If the file is not found, contains invalid JSON,
            is empty, contains invalid function definitions, or contains
            invalid or duplicate function information.
    """
    try:
        with open(json_file, "r") as file:
            data = json.load(
                file,
                object_pairs_hook=check_duplicate_keys)
            if isinstance(data, dict):
                data = [data]
    except FileNotFoundError:
        raise ParserError("functions file not found")
    except json.JSONDecodeError:
        raise ParserError("invalid json file")

    if not data:
        raise ParserError("functions file can't be empty")

    try:
        functions = [
            Function_definition.model_validate(func)
            for func in data
        ]
    except ValidationError as e:
        raise ParserError(f"invalid function: {e}")

    validate_function(functions)

    return functions


def load_prompts(json_file: str) -> list[Prompt]:
    """Load and validate prompts from a JSON file.

    Args:
        json_file: Path to the JSON file containing prompts.

    Returns:
        A list of validated prompts.

    Raises:
        ParserError: If the file is not found, contains invalid JSON,
            is empty, or contains invalid prompt data.
    """
    try:
        with open(json_file, "r") as file:
            prompts = json.load(
                file,
                object_pairs_hook=check_duplicate_keys)
            if isinstance(prompts, dict):
                prompts = [prompts]
    except FileNotFoundError:
        raise ParserError("prompt file not found")
    except json.JSONDecodeError:
        raise ParserError(
            "invalid json file"
        )
    if not prompts:
        raise ParserError(
            "prompts file can't be empty"
        )
    try:
        prompts = [
            Prompt.model_validate(prompt)
            for prompt in prompts
        ]
    except ValidationError as e:
        raise ParserError(
                f"invalid prompt : {e}"
            )

    validate_prompt(prompts)

    return prompts


def check_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Check for duplicate keys while parsing a JSON object.

    Args:
        pairs: Key-value pairs extracted from a JSON object.

    Returns:
        A dictionary containing the parsed key-value pairs.

    Raises:
        ParserError: If a duplicate key is found.
    """
    obj: dict[str, object] = {}

    for key, value in pairs:
        if key in obj:
            raise ParserError(f"duplicate key: {key}")
        obj[key] = value

    return obj


def validate_function(functions: list[Function_definition]) -> None:
    """Validate function definitions and their parameter types.

    Args:
        functions: A list of function definitions to validate.

    Raises:
        ParserError: If a function has an empty or duplicate name,
            an invalid parameter type, or an invalid return type.
    """
    funcs_names = []
    allowed_types = ["string", "number", "integer", "boolean"]

    for function in functions:
        if not function.name.isidentifier():
            raise ParserError(
                f"invalid function name: {function.name}"
            )

        if keyword.iskeyword(function.name):
            raise ParserError(
                f"invalid function name: {function.name}"
            )

        if not function.description.strip():
            raise ParserError(
                "description can't be empty"
            )

        for k in function.parameters.keys():
            if not k.isidentifier():
                raise ParserError(f"'{k}' is not a valid identifier")

        if function.name in funcs_names:
            raise ParserError(
                f"duplicate function name: {function.name}"
            )
        funcs_names.append(function.name)

        for parameter in function.parameters.values():
            if parameter.type not in allowed_types:
                raise ParserError(
                    f"invalid parameter type: {parameter.type}"
                )

        if function.returns.type not in allowed_types:
            raise ParserError(
                f"invalid returns type: {function.returns.type}"
            )


def validate_prompt(prompts: list[Prompt]) -> None:
    """Validate that prompts are not empty.

    Args:
        prompts: A list of prompts to validate.

    Raises:
        ParserError: If a prompt is empty or contains only whitespace.
    """
    for prompt in prompts:
        if not prompt.prompt.strip():
            raise ParserError(
                "prompt can't be empty"
            )
