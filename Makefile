.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara241 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara241 demo
grafico:
	./bin/ara241 grafico assets/grafico.svg
serve:
	./bin/ara241 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara241 grafico /tmp/grafico-241.svg
	diff assets/grafico.svg /tmp/grafico-241.svg
	./bin/ara241 demo > /dev/null
	./bin/ara241 analisar exemplo/live-exemplo.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
