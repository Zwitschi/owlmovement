# TODO

Current focus: **T26 - run the test suite on every pull request**, whose branch is pushed and waits on its pull request. T15-T25 are closed; the register below holds `T13/W6`.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T26 - run the test suite on every pull request
Goal: a pull request that breaks a test or the static export cannot be merged unnoticed.

Today the only checks GitHub sees are Netlify's three inspectors (header rules, redirect rules, pages changed); the
74 pytest cases run only when someone runs them by hand.

- [x] W1: add `.github/workflows/tests.yml` — pull requests and pushes to `main` run `python -m pytest -q` and then `python generate_static.py` on Python 3.13, the version `netlify.toml` pins — pull requests, pushes to `main` and a manual dispatch; pip cache keyed on both requirements files; a final step asserts every page reached `build/`; no secrets, `permissions: contents: read`, so fork pull requests work too
- [x] W2: close the dependency gap the workflow exposes — the suite imports Pillow, which neither requirements file declares — `Pillow>=11` added to `requirements-dev.txt` with the reason; `tools/make_card_images.py` needed it too and had been relying on the system package
- [x] W3: prove the steps in a clean environment — a fresh venv installing only the two requirements files runs the suite and the export green — a new venv with just those files: Flask 3.1.1, pytest 9.2.0, Pillow 13.0.0, vtracer 1.0.0; `pytest -q` reports 74 passed and the export writes all six pages
- [ ] W4: push the branch and open the pull request — the workflow shows up as a check on that same pull request

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [D] T13/W6: replace the two three-up card grids (home "Featured Work", `/projects` "Featured Shows") with flat editorial lists — deferred by the owner 2026-12-07; revisit when the home page is next redesigned
