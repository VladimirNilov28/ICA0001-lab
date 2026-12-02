# ICA0001 lab - local verification entry points.
# Unprivileged checks only. Anything that changes a VM or the hypervisor
# does not belong here; see AGENTS.md (Infrastructure safety).
#
# REQUIRE_TOOLS=1 turns a missing tool (shellcheck, bats) into a failure.
# CI sets it; locally a missing tool is reported as SKIPPED, never as success.

SHELL := bash
.DEFAULT_GOAL := help
.PHONY: help lint test verify docs clean

REQUIRE_TOOLS ?= 0
SH_FILES := $(shell find scripts tests -type f -name '*.sh' 2>/dev/null)
BATS_DIR := tests/unit

help: ## Show available targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

lint: ## bash -n and ShellCheck on scripts/ and tests/ (*.sh)
	@set -e; \
	if [ -z "$(SH_FILES)" ]; then echo "lint: no shell scripts found"; exit 0; fi; \
	for f in $(SH_FILES); do bash -n "$$f" && echo "bash -n OK: $$f"; done; \
	if command -v shellcheck >/dev/null 2>&1; then \
		shellcheck $(SH_FILES) && echo "shellcheck OK"; \
	elif [ "$(REQUIRE_TOOLS)" = "1" ]; then \
		echo "lint: FAIL - shellcheck not installed (REQUIRE_TOOLS=1)" >&2; exit 1; \
	else \
		echo "lint: SKIPPED shellcheck (not installed)"; \
	fi

test: ## Run unprivileged Bats unit tests (tests/unit)
	@set -e; \
	if [ -z "$$(find $(BATS_DIR) -name '*.bats' 2>/dev/null)" ]; then echo "test: no Bats tests found"; exit 0; fi; \
	if command -v bats >/dev/null 2>&1; then \
		bats $(BATS_DIR); \
	elif [ "$(REQUIRE_TOOLS)" = "1" ]; then \
		echo "test: FAIL - bats not installed (REQUIRE_TOOLS=1)" >&2; exit 1; \
	else \
		echo "test: SKIPPED bats (not installed)"; \
	fi
	@echo "test: tests/integration are lab-only and are NOT run by make"

verify: lint test docs ## Run lint, test and docs checks
	@echo "verify: repository checks finished"
	@echo "verify: lab environment verification (TP01-TP06 on the VMs) is NOT IMPLEMENTED yet"

docs: ## Validate required docs, local Markdown links, secret patterns
	@bash scripts/dev/check-docs.sh

clean: ## Remove generated files (build/, .bats-tmp/)
	@rm -rf build .bats-tmp
	@echo "clean: done"
