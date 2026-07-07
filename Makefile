PYTHON := python3
VENV := .venv
BIN := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

.PHONY: setup init status encrypt decrypt clean run

setup:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

init:
	$(BIN) src/tp_lab_crypto.py init

status:
	$(BIN) src/tp_lab_crypto.py status

encrypt:
	$(BIN) src/tp_lab_crypto.py encrypt

decrypt:
	$(BIN) src/tp_lab_crypto.py decrypt

clean:
	$(BIN) src/tp_lab_crypto.py clean

run: status
