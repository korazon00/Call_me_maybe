from loader import load_functions, parse_prompt


functions = load_functions("data/input/functions_definition.json")
prompts = parse_prompt("data/input/function_calling_tests.json")

print(prompts[0].prompt)