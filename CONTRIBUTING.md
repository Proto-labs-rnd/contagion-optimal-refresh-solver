# Contributing

## Development
- Use Python 3.10+
- Install editable: `pip install -e .`
- Run tests: `python3 -m pytest -q`

## Guidelines
- Keep the solver deterministic on the default fixture.
- Add tests for every new heuristic or graph feature.
- Prefer small, typed functions in `core.py` and keep CLI logic in `cli.py`.

## Release checklist
- bump version in `pyproject.toml`
- add changelog entry
- verify `--help` and `pytest`
