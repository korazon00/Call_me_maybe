from loader import load_functions, parse_prompt
from llm_sdk import Small_LLM_Model
from params_generate import Generate_params
from function_name import Func_name_generator
import json

def main() -> None:
    model = Small_LLM_Model()

    functions = load_functions(
        "data/input/functions_definition.json"
    )

    prompts = parse_prompt(
        "data/input/function_calling_tests.json"
    )

    result = []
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

    with open("output.json", "w") as file:
        json.dump(result, file, indent=4)
    

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("ERROR: ", e)