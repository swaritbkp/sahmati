.PHONY: test lint eval rules-table demo web benchmark
test:
	python -m pytest -q --cov=sahmati --cov-fail-under=85
lint:
	python -m ruff check sahmati eval tests benchmark
eval:
	python -m eval.run_eval
rules-table:
	python -m sahmati rules-table > .rules_table.md
demo:
	python -m sahmati check --text eval/seeds/N01_quickkart.md --sector d2c --for founder
	python -m sahmati check --text eval/seeds/N02_padhaipal.md --under-18 yes --for pm
	python -m sahmati batch eval/seeds/clients_demo.csv --out demo/reports

web:
	python -m scripts.build_web

benchmark:
	python -m benchmark.score
