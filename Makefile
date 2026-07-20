.PHONY: install run debug clean lint lint-strict help

# Color output
BLUE := \033[0;34m
GREEN := \033[0;32m
RESET := \033[0m

help:
	@echo "$(BLUE)A-Maze-ing - Available targets:$(RESET)"
	@echo "  make install       - Install project dependencies"
	@echo "  make run           - Run the maze generator"
	@echo "  make debug         - Run with debugger (pdb)"
	@echo "  make clean         - Remove temporary files and caches"
	@echo "  make lint          - Run flake8 and mypy checks"
	@echo "  make lint-strict   - Run strict mypy checks"

install:
	@echo "$(BLUE)Installing dependencies...$(RESET)"
	pip install -r requirements.txt

run:
	@echo "$(BLUE)Running A-Maze-ing...$(RESET)"
	python3 a_maze_ing.py config.txt

debug:
	@echo "$(BLUE)Running in debug mode...$(RESET)"
	python3 -m pdb a_maze_ing.py config.txt

clean:
	@echo "$(BLUE)Cleaning up...$(RESET)"
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".coverage" -delete
	@echo "$(GREEN)Cleanup complete$(RESET)"

lint:
	@echo "$(BLUE)Running flake8...$(RESET)"
	flake8 . --exclude=.venv
	@echo "$(BLUE)Running mypy...$(RESET)"
	mypy . \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	@echo "$(BLUE)Running strict linting...$(RESET)"
	flake8 . --exclude=.venv
	mypy . --strict
