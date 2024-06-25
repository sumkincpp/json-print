SHELL := poetry run bash

RPKI_JSON_URL := https://console.rpki-client.org/rpki.json

hello:
	@echo "Welcome to the Makefile!"
	@echo "To prevent accidental execution of this Makefile, a default target is not defined."
	@echo "Please check Makefile and select a target to run."

run:
	jp --paths="roas[*]" --paths="metadata.talfiles" small3.json

run2:
	jp -vv --paths="roas[*]" --paths="metadata.talfiles" small3.json

test:
	pytest

mypy:
	mypy src

work:
	mkdir -p work

work/rpki.json: work
	curl -s $(RPKI_JSON_URL) > work/rpki.json

rpki:
	time jp --paths="roas[*]" --paths="aspas[*]providers" work/rpki.json > /dev/null

rpki2:
	time jp  work/rpki.json > /dev/null