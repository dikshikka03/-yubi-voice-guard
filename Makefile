.PHONY: run test
run:
	python -m voiceguard.cli sample_data/calls.jsonl

test:
	python -m unittest discover -s tests -v
