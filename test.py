from llm_sdk.llm_sdk import Small_LLM_Model

model = Small_LLM_Model()

text = "how are you"

input_ids = model.encode(text)

print(input_ids)