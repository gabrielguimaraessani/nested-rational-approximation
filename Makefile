PYTHON ?= python
.PHONY: all test check paper
all test check paper:
	$(PYTHON) -B reproduce.py $@
