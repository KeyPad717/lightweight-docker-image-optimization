.PHONY: check-env cli-help

check-env:
	./scripts/check_env.sh

cli-help:
	PYTHONPATH=src python3 -m p13_opt.cli --help
