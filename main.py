from llm_sdk import Small_LLM_Model
from loader import load_functions, parse_prompt
from build_prompt import build_prompt
from generator import generate, get_token_id, select_allowed_token
from function_name import func_name_generator
from rich import print



model = Small_LLM_Model()
functions = load_functions("data/input/functions_definition.json")
prompts = parse_prompt("data/input/function_calling_tests.json")

prompt = build_prompt(functions, prompts[0])
# print(prompt)
prompt_ids = model.encode(prompt)
# print(prompt_ids)
ids = prompt_ids[0].tolist()
logits = model.get_logits_from_input_ids(ids)
# print("\nnumber of logits: ", len(logits))


# output = generate(model, "1 + 2")
# print(output)

# token_id = get_token_id(model, "{")
# print(model.decode(token_id)                                                        )
# print(token_id)

gen = func_name_generator(model, functions, prompts[0])

prooompt = gen.build_prompt()
name = gen.generate()
print(name)