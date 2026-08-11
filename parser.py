from pydantic import BaseModel
import json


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
