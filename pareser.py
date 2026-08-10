from pydantic import BaseModel
import json

class Parameters(BaseModel):
    type: str

class Function_definition(BaseModel):
    name: str
    description: str
    parameters: dict[str, Parameters]
    returns: Parameters


data = {
    "name": "fn_reverse_string",
    "description": "Reverse a string and return the reversed result.",
    "parameters": {
      "s": {
        "type": "string"
      }
    },
    "returns": {
      "type": "string"
    }
}

function = Function_definition.model_validate(data)

function = Function_definition(**data)

print(function.description)