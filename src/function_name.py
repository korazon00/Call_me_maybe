"""Generate function names using a language model.

This module provides a class that selects the most appropriate function
name for a user prompt by using the model's token logits and restricting
the generation to valid function names.
"""

import numpy as np
from typing import Any, List
from .parser_classes import Function_definition, Prompt


class Func_name_generator():
    """Generate the function name that best matches a user prompt.

    The generator uses the language model's token logits to select tokens
    from the available function names. At each step, only tokens that can
    form one of the available function names are considered.
    """
    def __init__(
            self, model: Any,
            functions: List[Function_definition],
            question: Prompt) -> None:
        """Initialize the function name generator.

        Args:
            model: Language model used to encode prompts and obtain logits.
            functions: List of available function definitions.
            question: User prompt from which the function is selected.
        """
        self.model = model
        self.functions = functions
        self.question = question

        self.functions_token: List[Any] = [
            np.array(model.encode(function.name))[0]
            for function in functions
        ]

    def build_prompt(self) -> str:
        """Build the prompt used to select a function.

        The prompt contains the available function names and descriptions,
        followed by the user's question.

        Returns:
            The formatted prompt string sent to the language model.
        """
        prompt = '''
You are a function selector.

Your task:
- Read the user request.
- Choose the BEST function.
- Return ONLY the function name.
- Do not explain anything.
- If no function matches, return: NONE

Available functions: '''
        for function in self.functions:
            prompt += f"\n{function.name}: {function.description}"

        prompt += f"\nquestion: {self.question.prompt}"
        prompt += "\nfunction : "

        return prompt

    def encode_prompt(self, prompt: str) -> list[int]:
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
            self,
            input_ids: List[int],
            generated: list[int]
            ) -> int:
        """Select the most likely allowed next token.

        The model's logits are used to select the token with the highest
        score among the tokens that can continue an available function name.

        Args:
            input_ids: Token IDs of the current model input.
            generated: Token IDs generated so far for the function name.

        Returns:
            The token ID with the highest logit among allowed tokens, or
            None if no valid continuation exists.
        """
        logits = self.model.get_logits_from_input_ids(input_ids)

        allowed_tokens = self.get_allowed_tokens(generated)

        return max(
            allowed_tokens,
            key=lambda token_id: logits[token_id]
        )

    def get_allowed_tokens(self, generated: list[int]) -> list[int]:
        """Find tokens that can continue the generated function name.

        Args:
            generated: Token IDs generated so far for the function name.

        Returns:
            A list of token IDs that can be the next token of at least one
            available function name.
        """
        allowed_tokens: List[int] = []

        for tokens in self.functions_token:

            if np.array_equal(tokens[:len(generated)], generated):

                if len(tokens) > len(generated):
                    next_token = tokens[len(generated)]

                    if next_token not in allowed_tokens:
                        allowed_tokens.append(next_token)

        return allowed_tokens

    def generate(self) -> str:
        """Generate the name of the function matching the user prompt.

        Returns:
            The selected function name, or ``"NONE"`` if no available
            function can be generated from the model's output.
        """
        prompt = self.build_prompt()
        ids: List[int] = self.encode_prompt(prompt)

        generated: List[int] = []

        while True:
            next_token: int = self.get_next_token(ids, generated)

            ids.append(next_token)
            generated.append(next_token)

            for tokens, function in zip(
                self.functions_token,
                self.functions
            ):
                if np.array_equal(tokens, generated):
                    return function.name
