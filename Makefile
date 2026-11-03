.DEFAULT_GOAL = help

.PHONY: help install run debug clean lint lint-strict build


PY ?= $(shell command -v python3.11 2>/dev/null || echo python3)
PYTHON = .venv/bin/python
VENV_STAMP = .venv/.installed

help:
	@echo "Available commands:"
	@echo "  make install  - Create .venv; install mazegen and development tools"
	@echo "  make run      - Run the project with config.txt"
	@echo "  make debug    - Run the project with Python debugger"
	@echo "  make clean    - Remove caches, build directories and maze.txt"
	@echo "  make lint     - Run flake8 and mypy checks"
	@echo "  make lint-strict - Run flake8 and mypy in strict mode"
	@echo "  make build    - Build the mazegen wheel and sdist into dist/"
	@echo "Every command except help and clean runs install first if needed."

$(VENV_STAMP): pyproject.toml
	$(PY) -m venv .venv
	$(PYTHON) -m pip install --editable . build flake8 mypy
	touch $(VENV_STAMP)

install: $(VENV_STAMP)

run: $(VENV_STAMP)
	$(PYTHON) a_maze_ing.py config.txt

debug: $(VENV_STAMP)
	$(PYTHON) -m pdb a_maze_ing.py config.txt

clean:
	find . -path ./.venv -prune -o -type d -name __pycache__ \
		-prune -exec rm -rf {} +
	find . -path ./.venv -prune -o -type d -name .mypy_cache \
		-prune -exec rm -rf {} +
	find . -path ./.venv -prune -o -type d -name .pytest_cache \
		-prune -exec rm -rf {} +
	find . -path ./.venv -prune -o -type d -name .ruff_cache \
		-prune -exec rm -rf {} +
	rm -rf build dist mazegen.egg-info
	rm -f maze.txt

lint: $(VENV_STAMP)
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \
		--exclude='(.venv|build|maze_analyzer.py)'

lint-strict: $(VENV_STAMP)
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --strict \
		--exclude='(.venv|build|maze_analyzer.py)'

build: $(VENV_STAMP)
	$(PYTHON) -m build --outdir dist .
	rm -rf build mazegen.egg-info
