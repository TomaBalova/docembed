.PHONY: help test ingest

help:
	@echo "Available targets:"
	@echo "  make test   - run the test suite"
	@echo "  make ingest - run ingestion pipeline (not implemented yet)"

test:
	pytest

ingest:
	@echo "TODO: ingestion pipeline (download -> parse -> chunk -> dedupe)"
	@exit 1