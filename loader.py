import json
from parser import Function_definition, Prompt
 

def load_functions(json_file: str) -> list[Function_definition]:
    with open(json_file, "r") as file:
        data = json.load(file)

    functions [
        Function_definition.model_validate(func)
        for func in data
    ]

    validate_function(functions)

    return functions

def parse_prompt(json_file: str) -> list[Prompt]:
    with open(json_file, "r") as file:
        prompts = json.load(file)

    prompts [
        Prompt.model_validate(prompt)
        for prompt in prompts
    ]

    validate_prompt(prompts)

    return prompts


def validate_function(functions):
    funcs_names = []
    allowed_types = ["string", "number", "integer", "boolean"]

    for function in functions:
        if not function.name.strip():
            raise ValueError(
                "name of function can't empty"
            )

        if function.name in funcs_names:
            raise ValueError(
                f"duplicate function name: {function.name}"
            )
        funcs_names.append(function.name)

        for parameter in function.parameters.values():
            if parameter.type not in allowed_types:
                raise ValueError(
                    f"invalid parameter type: {parameter.type}"
                )

        params_names = []
        for param_name in function.parameters.keys():
            if param_name in params_names:
                raise ValueError(
                    f"duplicate parameter name: {param_name}"
                )
            params_names.append(param_name)


        if function.returns.type not in allowed_types:
            raise ValueError(
                f"invalid returns type: {function.returns.type}"
            )

def validate_prompt(prompts):
    prompts_texts = []

    for prompt in prompts:
        if not prompt.prompt.strip():
            raise ValueError(
                "prompt can't be empty"
            )

        if prompt.prompt in prompts_texts:
            raise ValueError(
                f"duplicate prompt: {prompt.prompt}"
            )
        prompts_texts.append(prompt.prompt)
