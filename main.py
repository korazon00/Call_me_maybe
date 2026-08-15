from llm_sdk import Small_LLM_Model
from loader import load_functions, parse_prompt
from build_prompt import build_prompt
from generator import generate


model = Small_LLM_Model()
functions = load_functions("data/input/functions_definition.json")
prompts = parse_prompt("data/input/function_calling_tests.json")

prompt = build_prompt(functions, prompts[0])
# # print(prompt)
# prompt_ids = model.encode(prompt)
# # print(prompt_ids)
# ids = prompt_ids[0].tolist()
# logits = model.get_logits_from_input_ids(ids)
# # print("\nnumber of logits: ", len(logits))

# best_token_id = max(range(len(logits)), key=lambda i: logits[i])

# print("\nBest token ID:")
# print(best_token_id)

# print("\nBest token:")
# print(model.decode([best_token_id]))

# print("\nBest logit:")
# print(logits[best_token_id])

output = generate(model, "hi")
print(output)