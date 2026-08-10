from pydantic import BaseModel


class Parameters(BaseModel):
    type: str


class Function_definition(BaseModel):
    name: str
    description: str
    parameters: dict[str, Parameters]
    returns: Parameters


data = {
    "name": "fn_add_numbers",
    "description": "Add two numbers together and return their sum.",
    "parameters": {
        "a": {
            "type": "number"
        },
        "b": {
            "type": "number"
        }
    },
    "returns": {
        "type": "number"
    }
}

function = Function_definition.model_validate(data)

print(function.name)
print(function.parameters["a"].type)
print(function.returns.type)