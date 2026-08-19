from typing import List, Any, Dict, Union, Set, Tuple
import numpy as np

class Generate_params():
    def __init__(self, model, function, question):
        self.model = model
        self.function = function
        self.question = question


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
        prompt += "\nArguments:"

        return prompt


    def encode_prompt(self, prompt):
        return self.model.encode(prompt)[0].tolist()

    def get_next_token(self, input_ids):
        logits = self.model.get_logits_from_input_ids(input_ids)
        return np.argmax(logits)

    def generate(self):
        prompt = self.build_prompt()
        ids = self.encode_prompt(prompt)

        generated = []

        for _ in range(30):
            next_token = self.get_next_token(ids)
            next_token = int(next_token)

            print("token:", next_token)
            print("decoded:", repr(self.model.decode([next_token])))

            ids.append(next_token)
            generated.append(next_token)

        return self.model.decode(generated)