.PHONY: verify lint types complexity dead test generate lean

verify: lint types complexity dead test

lint:
	uv run ruff check src tests
	uv run ruff format --check src tests
	LC_ALL=C grep -rnP '[^\x00-\x7F]' src tests && exit 1 || true

types:
	uv run basedpyright

complexity:
	uv run complexipy src --max-complexity-allowed 10

dead:
	uv run vulture

test:
	uv run pytest

generate:
	uv run untreaty generate --src src-data/unts --out .

lean:
	mkdir -p results
	sh tools/build-all.sh | tee results/build-log.txt
