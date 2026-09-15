export UV_CACHE_DIR=/goinfre/faeljedd/.uv-cache
export HF_HOME=/goinfre/faeljedd/.hf
export UV_PROJECT_ENVIRONMENT=/goinfre/faeljedd/venvs/

install:
	-pip install uv
	uv sync

run:
	uv run python -m src

debug:
	uv run python -m pdb -m src

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +

lint:
	uv run flake8 src
	uv run mypy src --warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	uv run flake8 src
	uv run mypy src --strict