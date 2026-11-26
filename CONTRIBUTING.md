# Contributing

Thanks for helping improve devkit-cli!

## Ground rules

- **No third-party dependencies.** The whole point of this project is that it runs on a stock Python install. Use the standard library.
- Keep business logic in `devkit/core.py`; keep argument parsing and output formatting in `devkit/cli.py`.
- Every new command or behaviour change needs a test.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -e .     # optional, for the `devkit` entry point
```

## Before opening a PR

```bash
python -m unittest discover -s tests -v
python -m compileall -q devkit tests
```

CI runs the same checks on Python 3.10–3.13. Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

## Adding a command

1. Add a pure helper to `devkit/core.py`.
2. Add unit tests in `tests/test_core.py`.
3. Wire an argparse subparser in `devkit/cli.py` and dispatch to the helper.
4. Add an end-to-end test in `tests/test_cli.py`.
5. Document it in the feature table and Usage sections of the README.

Keep errors as raised exceptions in `core.py`; let `cli.main()` turn them into a stderr message and exit code `1`.
