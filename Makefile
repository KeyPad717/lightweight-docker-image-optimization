.PHONY: check-env cli-help test

check-env:
	./scripts/check_env.sh

cli-help:
	PYTHONPATH=src python3 -m p13_opt.cli --help

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v
