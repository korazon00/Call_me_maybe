from typing import List
import numpy as np

def get_best_token_id(logits : List[float]) -> int:
    return max(
        range(len(logits)), key=lambda i: logits[i]
    )

def generate(model, prompt: str, max_token: int = 20):

    input_ids = model.encode(prompt)
    ids = np.array(input_ids[0]).tolist()

    for _ in range(max_token):
        logits = model.get_logits_from_input_ids(ids)
        next_token_id = get_best_token_id(logits)
        ids.append(next_token_id)

    return model.decode(ids)

def get_token_id(model, token: str) -> int:
    ids = model.encode(token)
    if len(ids[0]) != 1:
        raise ValueError(f"{token} is not a single token")
    return ids[0][0].item()

def select_allowed_token(logits: List[float], allowed_token: int) -> int:
    return allowed_token
