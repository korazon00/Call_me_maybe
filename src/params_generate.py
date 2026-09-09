import numpy as np
from typing import List, Dict, Any
from .parser_classes import Prompt


class Generate_params:

    def __init__(self, model: Any, function: Any, question: Prompt) -> None:
        self.model = model
        self.function = function
        self.question = question
        self.generated_parameters: Dict[str, Any] = {}

    def build_prompt(self) -> str:

        return f"""
            You are a function-calling assistant that
            extracts the parameters needed to call a function.

            Function:
            {self.function.name}

            Parameters:
            {self.function.parameters}

            Description:
            {self.function.description}

            Example 1:
                User prompt:
                What is the weather in Tokyo in celsius?
                Parameters:
                location: "Tokyo"
                unit: "celsius"

            Example 2:
                User prompt:
                Replace all digits in "I've 3 apples and 12 oranges" with NUM
                Parameters:
                source_string: "I've 3 apples and 12 oranges",
                regex: "\\d+",
                replacement: "NUM"

            Example 3:
                User prompt:
                Replace all vowels in 'Hello World' with '#'
                Parameters:
                source_string: "Hello World"
                regex: "[aeiouAEIOU]"
                replacement: "#"


            Rules:
            - Generate ONLY the parameters.
            - Use exactly the parameter names from the function.
            - Extract values from the user prompt.
            - Do not execute the function.
            - Do not calculate the function result.
            - Do not transform input values.

            STRING PARAMETERS:
            - Extract the original string exactly as it appears in
              the user prompt.
            - Do not reverse, modify, escape, or transform the string.
            - Do not add or remove characters.
            - Keep punctuation and spaces unchanged.

            NUMBER PARAMETERS:
            - Extract the original number from the user prompt.
            - Do not calculate with the number.

            REGEX PARAMETERS:
            - Generate ONLY the regex pattern needed to match the
              target described by the user.
            - The regex must be the simplest exact pattern.
            - Do not add parentheses.
            - Do not add capturing groups.
            - Do not add .* or other unnecessary characters.
            - Do not add characters before or after the pattern.
            - Do not copy the actual values found in the source string.
            - Do not include the replacement value.
            - Return the regex itself, not a larger expression.

            IMPORTANT:
            The regex describes WHAT to match.
            The replacement describes WHAT the matched text becomes.
            The source_string is the COMPLETE original text.

            User prompt:
            {self.question}

            Parameters:
            """

    def encode_prompt(self, prompt: str) -> List[int]:
        encoded: List[int] = np.array(
            self.model.encode(prompt)[0]).tolist()
        return encoded

    def get_next_token(
            self, input_ids: List[int], allowed_tokens: List[int], type: str
            ) -> int:
        logits = self.model.get_logits_from_input_ids(input_ids)
        if type == 'string':
            return max(
                range(len(logits)), key=lambda token_id: logits[token_id]
                )
        else:
            return max(
                allowed_tokens, key=lambda token_id: logits[token_id]
            )

    def get_allowed_tokens(self, type: str) -> Any:
        if type == "number":
            return self.get_number_tokens()

        if type == "integer":
            return self.get_integer_tokens()

        if type == "boolean":
            return self.get_boolean_tokens()

        if type == "string":
            return []

    def get_number_tokens(self) -> List[int]:
        allowed_tokens = []

        for number in "-0123456789.":
            token = self.model.encode(number)[0].item()

            if token not in allowed_tokens:
                allowed_tokens.append(token)

        return allowed_tokens

    def get_integer_tokens(self, pos: int = 0) -> List[int]:
        allowed_tokens = []
        integers = "-0123456789"

        if pos:
            integers = "0123456789"

        for number in integers:
            token = self.model.encode(number)[0].item()

            if token not in allowed_tokens:
                allowed_tokens.append(token)

        return allowed_tokens

    def get_string_tokens(self) -> List[int]:
        return []

    def get_boolean_tokens(self) -> List[int]:
        allowed_tokens = []

        for element in ["true",
                        "false",
                        "True", "False", "TRUE", "FALSE", '0', '1']:
            token = self.model.encode(element)[0].item()

            if token not in allowed_tokens:
                allowed_tokens.append(token)

        return allowed_tokens

    def generate_value(self, parameter_name: str, prompt: str) -> Any:
        ids = self.encode_prompt(prompt)
        param_type = self.function.parameters[parameter_name].type
        allowed_tokens = self.get_allowed_tokens(param_type)
        generated: List[int] = []
        quote_token = self.model.encode('"')[0].item()
        started = False
        len_prompt = len(self.question.prompt)

        while (len(generated) < len_prompt):
            if started:
                current_allowed = allowed_tokens + [quote_token]
            else:
                current_allowed = allowed_tokens

            next_token = self.get_next_token(ids, current_allowed, param_type)
            print(
                "TOKEN:",
                next_token,
                self.model.decode([next_token])
            )
            token_text = self.model.decode([next_token])
            if '"' in token_text:
                break
            if '.' in token_text and param_type == "number":
                len_prompt = len(generated) + 2
            ids.append(next_token)
            generated.append(next_token)

            if param_type == "boolean" and len(generated) == 1:
                break

            started = True

        value = self.model.decode(generated)

        if param_type in ["integer", "number"]:
            return float(value)

        if param_type == "boolean":
            return value.lower() == "true"

        return value.strip("()").lstrip()

    def prompt_editor(self, prompt: str, param_name: str, state: str) -> str:
        if state == "start":
            prompt += "{" + f'"{param_name}": "'
        elif state == "middle":
            prompt += f', "{param_name}": "'

        return prompt

    def generate(self) -> Dict:
        prompt = self.build_prompt()
        state = "start"
        for parameter_name in self.function.parameters:
            prompt = self.prompt_editor(prompt, parameter_name, state)
            value = self.generate_value(
                parameter_name, prompt
            )
            prompt += str(value)

            self.generated_parameters[
                parameter_name
            ] = value

            state = "middle"

        return self.generated_parameters
