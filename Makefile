.PHONY: install test clean lint

PYTHON ?= python

install:
	$(PYTHON) install/install.py

test:
	$(PYTHON) -m pytest tests/ -v

clean:
	rm -rf 软件著作权申请资料/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

lint:
	$(PYTHON) -m flake8 core/scripts/ tests/ --max-line-length=120
