VENV := .venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
FLAKE8 := $(VENV)/bin/flake8
MYPY := $(VENV)/bin/mypy
PYINSTALLER := $(VENV)/bin/pyinstaller
CONFIG := config.json

.PHONY: install run debug build clean lint lint-strict

install:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

run:
	$(PYTHON) pac-man.py $(CONFIG)

debug:
	$(PYTHON) -m pdb pac-man.py $(CONFIG)

build:
	$(PYINSTALLER) --noconfirm pacman.spec
	cd dist && zip -r pacman-linux.zip pacman

clean:
	rm -rf build dist .mypy_cache
	find . -type d -name __pycache__ -exec rm -rf {} +

lint:
	$(FLAKE8) .
	$(MYPY) . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	$(FLAKE8) .
	$(MYPY) . --strict