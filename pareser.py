import json
from pydantic import BaseModel

Class Parameters(BaseModel):
    type: str

Class Function_definition(BaseModel):
    name: str
    description: str
    parameters: dict[str, Parameters]
    returns: str
