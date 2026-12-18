run:
	python3 src/main.py -i input.txt

test:
	python3 -m pytest tests/

.PHONY: run test