from typing import List, Any, Dict, Union, Set, Tuple


class Generate_params():
    def __init__(self, model, functions, question):
        self.model = model
        self.function = function
        self.question = question


    def build_prompt(self, question)