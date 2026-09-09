from .loader import load_functions, load_prompts
from llm_sdk import Small_LLM_Model  # type: ignore
from .params_generate import Generate_params
from .function_name import Func_name_generator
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
    model = Small_LLM_Model()

    functions = load_functions(
        "data/input/functions_definition.json"
    )

    prompts = load_prompts(
        "data/input/function_calling_tests.json"
    )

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
    print(f"\n Generation time: {(end - start)/60}")

    path: str = "data/output"
    os.makedirs(path, exist_ok=True)

    with open("data/output/function_calling_results.json", "w") as file:
        json.dump(result, file, indent=4)
