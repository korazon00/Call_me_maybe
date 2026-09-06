from .parser import Function_definition, Prompt


def build_prompt(
    functions: list[Function_definition],
    prompt: Prompt
) -> str:
    result = "Available functions:\n"

    for function in functions:
        result += f"\nFunction: {function.name}\n"
        result += f"Description: {function.description}\n"
        result += "Parameters:\n"

        for name, parameter in function.parameters.items():
            result += f"- {name}: {parameter.type}\n"

        result += f"Returns: {function.returns.type}\n"

    result += f"\nUser request: {prompt.prompt}\n"

    return result
