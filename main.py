# from llm_sdk import Small_LLM_Model
# from loader import load_functions, parse_prompt
# from build_prompt import build_prompt
# from generator import generate, get_token_id, select_allowed_token
# from function_name import Func_name_generator
# from params_generate import Generate_params
# from get_function import get_function
# import numpy as np
# from rich import print



# model = Small_LLM_Model()
# functions = load_functions("data/input/functions_definition.json")
# prompts = parse_prompt("data/input/function_calling_tests.json")

# prompt = build_prompt(functions, prompts[0])
# # print(prompt)
# prompt_ids = model.encode(prompt)
# # print(prompt_ids)
# ids = prompt_ids[0].tolist()
# logits = model.get_logits_from_input_ids(ids)
# # print("\nnumber of logits: ", len(logits))


# # output = generate(model, "1 + 2")
# # print(output)

# # token_id = get_token_id(model, "{")
# # print(model.decode(token_id)                                                        )
# # print(token_id)

# gen = Func_name_generator(model, functions, prompts[0])

# prooompt = gen.build_prompt()
# name = gen.generate()
# # print(name)
# fn = get_function(name, functions)

# gen_param = Generate_params(model, fn, prompts[0])
# params_prompt = gen_param.build_prompt()
# # print(params_prompt)
# # print(gen_param.generate())

# for digit in "0123456789":
#     print(digit, np.array(model.encode(digit))[0])

# print("23:", np.array(model.encode("23"))[0])
# print("265:", np.array(model.encode("265"))[0])
# print("345:", np.array(model.encode("345"))[0])



from loader import load_functions, parse_prompt
from llm_sdk import Small_LLM_Model
from params_generate import Generate_params


def main():
    model = Small_LLM_Model()

    functions = load_functions(
        "data/input/functions_definition.json"
    )

    prompts = parse_prompt(
        "data/input/function_calling_tests.json"
    )

    function = functions[0]
    question = prompts[0]

    generator = Generate_params(
        model,
        function,
        question
    )

    result = generator.generate()

    print("Generated:")
    print(result)


if __name__ == "__main__":
    main()