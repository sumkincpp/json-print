SHELL := poetry run bash

hello:
	@echo "Welcome to the Makefile!"
	@echo "To prevent accidental execution of this Makefile, a default target is not defined."
	@echo "Please check Makefile and select a target to run."

run:
	jp -vvv --paths="roas[*]" small3.json

test:
	pytest

mypy:
	mypy src