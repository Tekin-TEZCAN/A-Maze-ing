.DEFAULT_GOAL = help

.PHONY: help install run debug clean lint test

PYTHON = .venv/bin/python

help:
	@echo "Available commands:"
	@echo "  make install  - Create .venv and install development tools"
	@echo "  make run      - Run the project with config.txt"
	@echo "  make debug    - Run the project with Python debugger"
	@echo "  make clean    - Remove project cache files"
	@echo "  make lint     - Run flake8 and mypy checks"
	@echo "  make test     - Run syntax, flake8 and mypy checks"

install:
	python3 -m venv .venv
	$(PYTHON) -m pip install flake8 mypy

run:
	$(PYTHON) a_maze_ing.py config.txt

debug:
	$(PYTHON) -m pdb a_maze_ing.py config.txt

clean:
	find . -path ./.venv -prune -o -type d -name __pycache__ \
		-prune -exec rm -rf {} +
	find . -path ./.venv -prune -o -type d -name .mypy_cache \
		-prune -exec rm -rf {} +

lint:
	$(PYTHON) -m flake8 . --exclude=.venv,maze_analyzer.py
	$(PYTHON) -m mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \
		--exclude='(.venv|maze_analyzer.py)'

test:
	$(PYTHON) -m py_compile \
		a_maze_ing.py maze_generator.py parser.py terminal_display.py
	$(PYTHON) -m flake8 . --exclude=.venv
	$(PYTHON) -m mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \
		--exclude=.venv 
	$(PYTHON) -m mypy . --strict
