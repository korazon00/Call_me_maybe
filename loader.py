import json
from pareser import Function_definition

def load_function(json_file: str) -> list[Function_definition]:
    with open(json_file, "r") as file:
        data = json.load(file)

    return [
        Function_definition.model_validate(func)
        for func in data
    ]