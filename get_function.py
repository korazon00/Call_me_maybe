from loader import Function_definition

def get_function(name: str, functions) -> Function_definition:
    for function in functions:
        if name == function.name:
            return function