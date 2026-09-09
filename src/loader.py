import json
from pydantic import ValidationError
from .parser_classes import Function_definition, Prompt, ParserError


def load_functions(json_file: str) -> list[Function_definition]:
    try:
        with open(json_file, "r") as file:
            data = json.load(
                file,
                object_pairs_hook=check_duplicate_keys)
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
    try:
        with open(json_file, "r") as file:
            prompts = json.load(
                file,
                object_pairs_hook=check_duplicate_keys)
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
    obj: dict[str, object] = {}

    for key, value in pairs:
        if key in obj:
            raise ParserError(f"duplicate key: {key}")
        obj[key] = value

    return obj


def validate_function(functions: list[Function_definition]) -> None:
    funcs_names = []
    allowed_types = ["string", "number", "integer", "boolean"]

    for function in functions:
        if not function.name.strip():
            raise ParserError(
                "name of function can't empty"
            )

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

    for prompt in prompts:
        if not prompt.prompt.strip():
            raise ParserError(
                "prompt can't be empty"
            )
