"""Generate function parameters using a language model.

This module provides a class that extracts parameter values from
user prompts using model logits and token restrictions based on
the expected parameter types.
"""

import numpy as np
from typing import List, Dict, Any
from .parser_classes import Prompt


class Generate_params:
    """Generate parameter values required to call a function.

    The generator uses a language model to extract parameter values from
    a user prompt while restricting generated tokens according to each
    parameter's expected type.
    """
    def __init__(self, model: Any, function: Any, question: Prompt) -> None:
        """Initialize the parameter generator.

        Args:
            model: Language model used to encode prompts and generate tokens.
            function: Function definition whose parameters must be generated.
            question: User prompt containing the values to extract.
        """
        self.model = model
        self.function = function
        self.question = question
        self.generated_parameters: Dict[str, Any] = {}

    def build_prompt(self) -> str:
        """Build the prompt used to extract function parameters.

        The prompt provides the model with the function definition,
        parameter descriptions, examples, and rules for extracting
        parameter values from the user's request.

        Returns:
            The formatted prompt string used for parameter generation.
        """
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
        """Encode a prompt into a list of token IDs.

        Args:
            prompt: Text prompt to encode.

        Returns:
            A list of integer token IDs representing the prompt.
        """
        encoded: List[int] = np.array(
            self.model.encode(prompt)[0]).tolist()
        return encoded

    def get_next_token(
            self, input_ids: List[int], allowed_tokens: List[int], type: str
            ) -> int:
        """Select the most likely next token according to the parameter type.

        For string parameters, all model tokens are considered. For other
        parameter types, only tokens from the allowed token list are considered

        Args:
            input_ids: Token IDs representing the current model input.
            allowed_tokens: Token IDs allowed for the current parameter type.
            type: Parameter data type used to determine token restrictions.

        Returns:
            The token ID with the highest model logit among the allowed tokens.
        """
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
        """Get the allowed tokens for a parameter type.

        Args:
            type: Parameter data type, such as number, integer, boolean,
                or string.

        Returns:
            A collection of token IDs allowed for the given parameter type.
        """
        if type == "number":
            return self.get_number_tokens()

        if type == "integer":
            return self.get_integer_tokens()

        if type == "boolean":
            return self.get_boolean_tokens()

        if type == "string":
            return []

    def get_number_tokens(self) -> List[int]:
        """Get token IDs that can be used to generate a number.

        Returns:
            A list of unique token IDs representing digits, a negative sign,
            and a decimal point.
        """
        allowed_tokens = []

        for number in "-0123456789.":
            token = int(self.model.encode(number)[0])

            if token not in allowed_tokens:
                allowed_tokens.append(token)

        return allowed_tokens

    def get_integer_tokens(self, pos: int = 0) -> List[int]:
        """Get token IDs that can be used to generate an integer.

        Args:
            pos: Position indicator used to determine whether the negative
                sign should be allowed. A non-zero value excludes the sign.

        Returns:
            A list of unique token IDs representing valid integer characters.
        """
        allowed_tokens = []
        integers = "-0123456789"

        if pos:
            integers = "0123456789"

        for number in integers:
            token = int(self.model.encode(number)[0])

            if token not in allowed_tokens:
                allowed_tokens.append(token)

        return allowed_tokens

    def get_string_tokens(self) -> List[int]:
        """Get allowed token IDs for string parameters.

        Returns:
            An empty list because string parameters do not use a restricted
            token set.
        """
        return []

    def get_boolean_tokens(self) -> List[int]:
        """Get token IDs that can represent boolean values.

        Returns:
            A list of unique token IDs representing supported boolean values.
        """
        allowed_tokens = []

        for element in ["true",
                        "false",
                        "True", "False", "TRUE", "FALSE", '0', '1']:
            token = int(self.model.encode(element)[0])

            if token not in allowed_tokens:
                allowed_tokens.append(token)

        return allowed_tokens

    def generate_value(self, parameter_name: str, prompt: str) -> Any:
        """Generate a value for a specific function parameter.

        Args:
            parameter_name: Name of the parameter whose value is generated.
            prompt: Prompt containing the function and parameter information.

        Returns:
            The generated parameter value converted to its expected type.
        """
        ids = self.encode_prompt(prompt)
        param_type = self.function.parameters[parameter_name].type
        allowed_tokens = self.get_allowed_tokens(param_type)
        generated: List[int] = []
        quote_token = int(self.model.encode('"')[0])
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
            return value.lower() in ["true", "True", 1]

        return value.strip("()").lstrip()

    def prompt_editor(self, prompt: str, param_name: str, state: str) -> str:
        """Add a parameter entry to the parameter-generation prompt.

        Args:
            prompt: Current prompt text.
            param_name: Name of the parameter to add.
            state: Current prompt state, determining whether the parameter
                is the first parameter or follows another parameter.

        Returns:
            The updated prompt containing the parameter name and formatting.
        """
        if state == "start":
            prompt += "{" + f'"{param_name}": "'
        elif state == "middle":
            prompt += f', "{param_name}": "'

        return prompt

    def generate(self) -> Dict:
        """Generate values for all parameters of the selected function.

        Returns:
            A dictionary mapping parameter names to their generated values.
        """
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
