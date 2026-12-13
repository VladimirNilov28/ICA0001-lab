# Convenience wrappers only; everything real is pytest or a script.
SHELL := bash
.DEFAULT_GOAL := help
.PHONY: help test lint report clean

help: ## Show targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

test: ## Local tests (never touches a VM). Remote checks: see README
	python3 -m pytest

lint: ## ShellCheck on scripts/ (needs shellcheck installed; course scripts are kept as provided)
	shellcheck -S error $$(find scripts -name '*.sh')

report: ## Assemble the lab notes into build/report.md
	@bash scripts/build-report.sh

clean: ## Remove generated files (build/, caches); results/ is kept
	rm -rf build .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
