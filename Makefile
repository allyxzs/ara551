.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara551 demo

grafico:
	./bin/ara551 grafico assets/grafico.svg

serve:
	./bin/ara551 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara551 demo > /dev/null
	./bin/ara551 analisar exemplo/restaurante.json > /dev/null
	./bin/ara551 grafico /tmp/grafico-551.svg
	diff assets/grafico.svg /tmp/grafico-551.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
