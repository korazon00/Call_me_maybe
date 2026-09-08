*This project has been created as part of the 42 curriculum by faeljedd.*

# Call Me Maybe

## Description

Call Me Maybe is a Python project that uses a small Large Language Model (LLM) to transform natural-language requests into structured function calls.

The program:

1. Selects the best matching function.
2. Extracts the required parameters.
3. Produces a structured result in `output.json`.

The project uses constrained decoding for all parameter types.

## How It Works

```text
User request
     ↓
Function selection
     ↓
Parameter extraction
     ↓
Structured result
     ↓
output.json
```

## Function Selection

Available function names are encoded into token IDs.

At each generation step, only tokens that can continue one of the available function names are allowed. The token with the highest logit is selected.

If no valid continuation exists, the generator returns:

```text
NONE
```

## Parameter Extraction

After selecting a function, its parameters are generated one by one according to their defined types.

```text
number   → -0123456789.
integer  → -0123456789
boolean  → true, false, True, False, TRUE, FALSE, 0, 1
string   → generated from the model vocabulary
```

## Algorithm: Constrained Decoding

The model produces logits for the next token. Instead of selecting from the entire vocabulary, the program selects the highest-logit token from the allowed tokens:

```python
next_token = max(
    allowed_tokens,
    key=lambda token_id: logits[token_id]
)
```

For function names, allowed tokens are determined by comparing the generated tokens with prefixes of the available function names.

For parameters, the allowed generation depends on the parameter type.

## Design Decisions

* Function selection and parameter extraction are separated into two generators.
* Function definitions are the source of truth for parameter names and types.
* Constrained decoding reduces invalid outputs.
* Highest-logit selection is used instead of random sampling, making generation deterministic for the same model state and input.
* The model extracts parameter values without executing the requested function.

## Performance Analysis

**Accuracy:** Function selection is strongly constrained, so an invalid function name cannot be returned as a valid function.

**Speed:** Generation is performed token by token, requiring model inference for each generated token. The small model keeps local execution practical.

**Reliability:** Constraints make function names and typed values more predictable, while parameter extraction still depends on the model's understanding of the user's request.

## Challenges Faced

The main challenges were:

* Understanding tokenization and logits.
* Implementing constrained function-name generation.
* Extracting parameters without executing the function.
* Handling different parameter types.
* Making the model output predictable and structured.

## Testing Strategy

The project uses test prompts covering:

* Addition.
* Greetings.
* String reversal.
* Square roots.
* Regex-based string replacement.

Results are written to `output.json` for inspection.

The project also uses:

* `flake8`
* `mypy`

for code quality and type checking.

## Example Usage

Install dependencies:

```bash
make install
```

Run the project:

```bash
make run
```

Example input:

```text
What is the sum of 2 and 3?
```

Expected structure:

```json
{
    "prompt": "What is the sum of 2 and 3?",
    "name": "fn_add_numbers",
    "parameters": {
        "a": 2.0,
        "b": 3.0
    }
}
```

## Instructions

The project uses `uv` for dependency management.

```bash
make install       # Install dependencies
make run           # Run the project
make debug         # Run with pdb
make lint          # Run flake8 and mypy
make lint-strict   # Run strict mypy
make clean         # Remove caches
```

The input files are located in:

```text
data/input/
├── functions_definition.json
└── function_calling_tests.json
```

The generated result is:

```text
output.json
```

## Resources

Useful references include:

* Python Documentation
* Pydantic Documentation
* NumPy Documentation
* PyTorch Documentation
* Hugging Face Transformers Documentation
* Hugging Face Tokenizers Documentation
* uv Documentation
* 42 Curriculum

## AI Usage

AI tools were used as a learning and development assistant for:

* Understanding LLM concepts such as tokenization and logits.
* Understanding constrained decoding.
* Debugging Python and type-checking errors.
* Discussing implementation approaches.
* Understanding and improving parts of the project.

The project was implemented and tested by the student.

## Project Structure

```text
├── data/input/
│   ├── functions_definition.json
│   └── function_calling_tests.json
├── llm_sdk/
├── main.py
├── loader.py
├── parser.py
├── prompt.py
├── function_name.py
├── params_generate.py
├── Makefile
├── pyproject.toml
└── README.md
```
