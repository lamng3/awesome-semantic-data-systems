.PHONY: build check

build:
	uv run scripts/build.py

check:
	uv run scripts/build.py --check
