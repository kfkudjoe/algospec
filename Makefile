.PHONY: smoke test install

smoke:
	./scripts/smoke.sh

test:
	./scripts/smoke.sh

install:
	python3 -m venv .venv
	.venv/bin/pip install -e ".[dev]"
