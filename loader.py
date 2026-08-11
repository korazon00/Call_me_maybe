import json
from pareser import Function_definition
from pareser import Prompt

def load_function(json_file: str) -> list[Function_definition]:
    with open(json_file, "r") as file:
        data = json.load(file)

    return [
        Function_definition.model_validate(func)
        for func in data
    ]

def parse_prompt(json_file: str) -> list[Prompt]:
    with open(json_file, "r") as file:
        prompts = json.load(file)

    return [
        Prompt.model_validate(prompt)
        for prompt in prompts
    ]