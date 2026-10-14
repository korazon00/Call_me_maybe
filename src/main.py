"""Run the function-calling pipeline.

This module loads function definitions and user prompts,
uses a language model to select functions and generate parameters,
and saves the results to a JSON output file.
"""

from .loader import load_functions, load_prompts
from llm_sdk import Small_LLM_Model  # type: ignore
from .params_generate import Generate_params
from .function_name import Func_name_generator
from .parser_classes import Parser
import json
import os
import time


def main() -> None:
    """Run the function-calling pipeline.

    Loads the function definitions and test prompts, uses the language model
    to identify the appropriate function and generate its parameters, then
    saves the results to a JSON output file.

    Returns:
        None: The function writes the generated results to a JSON file.
    """

    parser = Parser()
    parser.get_arguments()

    functions = load_functions(
        parser.functions_definition
    )

    prompts = load_prompts(
        parser.input
    )

    model = Small_LLM_Model()

    result = []
    start = time.perf_counter()
    for prompt in prompts:
        fun_generator = Func_name_generator(
            model,
            functions,
            prompt
        )

        function_name = fun_generator.generate()

        for function in functions:
            if function.name == function_name:
                func = function
                break

        params_generator = Generate_params(
            model,
            func,
            prompt
        )
        params = params_generator.generate()

        result.append(
            {
                "prompt": prompt.prompt,
                "name": function_name,
                "parameters": params
            }
        )
    end = time.perf_counter()
    gen_time = end - start
    minute, second = divmod(gen_time, 60)
    print(f"\n Generation time: {int(minute)}m {second:.2f}s")

    path: str = "data/output"
    os.makedirs(path, exist_ok=True)

    with open(parser.output, "w") as file:
        json.dump(result, file, indent=4)
