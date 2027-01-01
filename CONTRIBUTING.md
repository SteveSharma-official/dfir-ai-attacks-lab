# Contributing

1. Keep data synthetic. Do not send evidence from a real case, even if you have removed the names.
2. Use reserved names and addresses only: `.example` domains, 192.0.2.0/24, 198.51.100.0/24 and 203.0.113.0/24.
3. Change exhibits through `shared/generators/` or the lab's `generate.py`, then run `python shared/generators/build_all.py`. Never edit them by hand. Agree case facts with [docs/case-facts.md](docs/case-facts.md).
4. Keep the sequence: start, answer, safe break, repair. Add it to `tests/test_labs.py`.
5. Give every detection rule at least one event that should match and one that should not.
6. Run `python -m pytest -q` before you open a pull request.
7. Do not claim validation that you have not run. Use the words in [docs/validation-status.md](docs/validation-status.md).
8. Australian English. No em dashes.
