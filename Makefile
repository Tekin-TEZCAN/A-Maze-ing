.DEFAULT_GOAL = help

.PHONY: help install run debug clean lint lint-strict test build

PYTHON = .venv/bin/python
VENV_STAMP = .venv/.installed

help:
	@echo "Available commands:"
	@echo "  make install  - Create .venv; install mazegen and development tools"
	@echo "  make run      - Run the project with config.txt"
	@echo "  make debug    - Run the project with Python debugger"
	@echo "  make clean    - Remove generated caches and build directories"
	@echo "  make lint     - Run flake8 and mypy checks"
	@echo "  make lint-strict - Run mypy in strict mode"
	@echo "  make test     - Run lint, syntax and unit tests"
	@echo "  make build    - Build the mazegen wheel and sdist into dist/"
	@echo "Every command except help and clean runs install first if needed."

$(VENV_STAMP): pyproject.toml
	python3 -m venv .venv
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
	$(PYTHON) -m mypy . --strict \
		--exclude='(.venv|build|maze_analyzer.py)'

test: lint
	$(PYTHON) -m py_compile \
		a_maze_ing.py maze_generator.py mazegen.py parser.py terminal_ui.py \
		tests/test_*.py
	$(PYTHON) -m unittest discover -s tests -p 'test_*.py' -v
	$(MAKE) lint-strict

build: $(VENV_STAMP)
	$(PYTHON) -m build --outdir dist .
	rm -rf build mazegen.egg-info
