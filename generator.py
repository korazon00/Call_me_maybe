from typing import List

def get_best_token_id(logits : List[float]) -> int:
    return max(
        range(len(logits)), key=lambda i: logits[i]
    )

def generate(model, prompt: str, max_token: int = 20):

    input_ids = model.encode(prompt)
    ids = input_ids[0].tolist()

    for _ in range(max_token):
        logits = model.get_logits_from_input_ids(ids)
        next_token_id = get_best_token_id(logits)
        ids.append(next_token_id)

    return model.decode(ids)