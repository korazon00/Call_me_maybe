from pydantic import BaseModel


class ParserError(Exception):
    pass


class Parameters(BaseModel):
    type: str


class Function_definition(BaseModel):
    name: str
    description: str
    parameters: dict[str, Parameters]
    returns: Parameters


class Prompt(BaseModel):
    prompt: str
