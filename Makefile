.PHONY: all install run debug clean lint lint-strict

all: install

install:
	pip install -r requirements.txt

run:
	python -m fly_in.main

debug:
	python -m pdb -m fly_in.main

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .mypy_cache .pytest_cache .pycache

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict
