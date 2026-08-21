from typing import List, Any, Dict, Union, Set, Tuple
import numpy as np
from enum import Enum

class State(Enum):
    START = 1
    PARAMETER_NAME = 2
    PARAMETER_COLON = 3
    PARAMETER_VALUE = 4
    AFTER_VALUE = 5
    COMMA = 6
    END = 7
    DONE = 8


class Generate_params():
    def __init__(self, model, function, question):
        self.model = model
        self.function = function
        self.question = question
        self.state = State.START
        self.current_parameter = None
        self.current_parameter_tokens = []
        self.finished_parameters = []


        self.parameter_tokens = {
            name : np.array(self.model.encode(f'"{name}"'))[0]
            for name in self.function.parameters
        }


    def build_prompt(self):
        prompt = """
You are a function parameter extractor.

Your task:
    - Read the user request.
    - Extract the values for the function parameters.
    - Return ONLY the parameters.
    - Do not explain anything.

Function:
    """

        prompt += f"\n{self.function.name}"

        prompt += "\n\nParameters:"

        for name, parameter in self.function.parameters.items():
            prompt += f"\n{name}: {parameter.type}"

        prompt += f"\n\nQuestion: {self.question.prompt}"
        prompt += "\nArguments (JSON only):"

        return prompt


    def encode_prompt(self, prompt):
        return np.array(self.model.encode(prompt)[0]).tolist()

    def select_token(self, logits, allowed_tokens):
        return max(
            allowed_tokens, key=lambda token_id : logits[token_id]
        )

    def get_next_token(self, input_ids, allowed_tokens):

        logits = self.model.get_logits_from_input_ids(
            input_ids
        )

        return self.select_token(
            logits,
            allowed_tokens
        )

    def get_next_parameter_tokens(self, generated):
        allowed_tokens = []

        for name, tokens in self.parameter_tokens.items():

            if name in self.finished_parameters:
                continue

            generated_array = np.array(generated)

            if len(generated_array) > len(tokens):
                continue

            if np.array_equal(
                tokens[:len(generated_array)],
                generated_array
            ):
                if len(tokens) > len(generated_array):
                    next_token = int(tokens[len(generated_array)])

                    if next_token not in allowed_tokens:
                        allowed_tokens.append(next_token)

        return allowed_tokens


    def get_allowed_tokens(self, state, generated):

        if state == State.START:
            return np.array(
                self.model.encode("{")
            )[0].tolist()

        elif state == State.PARAMETER_NAME:
            return self.get_next_parameter_tokens(generated)

        elif state == State.PARAMETER_COLON:
            return np.array(
                self.model.encode(":")
            )[0].tolist()

        elif state == State.PARAMETER_VALUE:
            return self.get_value_allowed_tokens()

        elif state == State.COMMA:
            return np.array(
                self.model.encode(",")
            )[0].tolist()

        elif state == State.END:
            return np.array(
                self.model.encode("}")
            )[0].tolist()

        return []

    def has_remaining_parameters(self):
        return len(self.finished_parameters) < len(self.function.parameters)

    def get_value_allowed_tokens(self):

        parameter_type = self.function.parameters[
            self.current_parameter
        ].type

        if parameter_type == "number":

            allowed_tokens = self.get_number_tokens()

            if self.has_next_parameter():

                comma = np.array(
                    self.model.encode(",")
                )[0].tolist()

                allowed_tokens.extend(comma)

            else:

                end = np.array(
                    self.model.encode("}")
                )[0].tolist()

                allowed_tokens.extend(end)

            return allowed_tokens

        return []

    def get_current_parameter_name(self):

        current_tokens = np.array(
            self.current_parameter_tokens
        )

        for name, tokens in self.parameter_tokens.items():

            if np.array_equal(current_tokens, tokens):
                return name

        return None

    def update_state(self, next_token):

        if self.state == State.START:

            self.state = State.PARAMETER_NAME
            self.current_parameter_tokens = []

        elif self.state == State.PARAMETER_NAME:

            self.current_parameter_tokens.append(next_token)

            parameter_name = self.get_current_parameter_name()

            if parameter_name is not None:
                self.current_parameter = parameter_name
                self.state = State.PARAMETER_COLON

        elif self.state == State.PARAMETER_COLON:

            self.state = State.PARAMETER_VALUE

        elif self.state == State.PARAMETER_VALUE:

            comma = int(
                np.array(self.model.encode(","))[0][0]
            )

            end = int(
                np.array(self.model.encode("}"))[0][0]
            )

            if next_token == comma:
                self.finished_parameters.append(
                    self.current_parameter
                )

                self.current_parameter = None
                self.current_parameter_tokens = []

                if self.has_unfinished_parameters():
                    self.state = State.PARAMETER_NAME
                else:
                    self.state = State.END

            elif next_token == end:
                self.finished_parameters.append(
                    self.current_parameter
                )

                self.current_parameter = None
                self.current_parameter_tokens = []

                self.state = State.DONE

    def has_unfinished_parameters(self):
        for name in self.function.parameters:
            if name not in self.finished_parameters:
                return True
        return False

    def has_next_parameter(self):

        for name in self.function.parameters:
            if (
                name != self.current_parameter
                and name not in self.finished_parameters
            ):
                return True

        return False

    def get_number_tokens(self):
        allowed_tokens = []

        for digit in "0123456789":
            token = np.array(
                self.model.encode(digit)
            )[0]

            for token_id in token:
                if int(token_id) not in allowed_tokens:
                    allowed_tokens.append(int(token_id))

        return allowed_tokens


    ############ ==>>>  string

    def get_allowed_sting_token():
        ...

    def get_string_tokens(self, value: str):
        return np.array(
            self.model.encode(f'"{value}')
        )[0].tolist()


    def generate(self):

        prompt = self.build_prompt()
        ids = self.encode_prompt(prompt)

        generated = []

        while self.state != State.DONE:

            allowed_tokens = self.get_allowed_tokens(
                self.state,
                self.current_parameter_tokens
            )

            if not allowed_tokens:
                raise ValueError(
                    f"No allowed tokens for state: {self.state}"
                )

            next_token = self.get_next_token(
                ids,
                allowed_tokens
            )

            next_token = int(next_token)

            ids.append(next_token)
            generated.append(next_token)

            self.update_state(next_token)

        return self.model.decode(generated)