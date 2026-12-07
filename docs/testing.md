# Testing

The suite lives in `tests/` and drives the Flask app through its test client. `pytest.ini` sets
`testpaths = tests`, so a bare `python3 -m pytest` at the repository root needs no arguments.

## Running the suite

```sh
python3 -m pip install -r requirements.txt pytest
python3 -m pytest                 # 36 tests
python3 -m pytest -q              # one line per failure
python3 -m pytest tests/test_app.py::TestRoutes::test_contact_route_rejects_post
python3 -m pytest -k metadata     # anything whose name matches
```

No plugin is needed. `tests/conftest.py` builds the app with `create_app()`, applies `TestingConfig`, and
injects the fixtures. It also puts the repository root on `sys.path` before importing the application modules,
which is why the import of `app` and `config` sits below that line.

## Fixtures

| Fixture | What it gives a test |
| --- | --- |
| `app` | the Flask application, configured for testing |
| `client` | `app.test_client()`, used by every test in `test_app.py` |
| `runner` | a CLI runner; nothing uses it yet |

## What is covered

36 tests in nine classes:

| Class | Tests | Asserts |
| --- | --- | --- |
| `TestRoutes` | 8 | every page returns 200; the 404 page; `PUT /contact` and `POST /contact` return 405 |
| `TestMetadata` | 7 | title, description, canonical, Open Graph and Twitter card tags per page |
| `TestImageEmbedding` | 3 | images referenced by the templates exist under `app/static/images/` |
| `TestPageContent` | 6 | featured projects, portfolio items, project detail, featured section ordered before the full list, bio text, contact links |
| `TestNavigation` | 3 | every page carries the navigation and the expected links |
| `TestHTML` | 4 | document shell: doctype, `html`/`head`/`body`/`title` present, stylesheet and script linked |
| `TestIcons` | 2 | every page links `favicon.ico`, `favicon-256.png` and `apple-touch-icon.png`; the files exist and the `.ico` starts with its 4-byte header |
| `TestLogo` | 1 | every page renders the owl mark and the visible name, and no page references the retired `logo.svg` |
| `TestResponseHeaders` | 2 | content type and status headers on the served pages |

## The contact page has no form

A visitor reaches Corey through the links on `/contact`, which come from `contact_links` in `content.json`.
The route accepts `GET` only, so a `POST` answers `405` and no code path accepts a message it cannot deliver.
Three tests hold that contract:

- `TestRoutes::test_contact_route_get` — the page renders.
- `TestRoutes::test_contact_route_rejects_post` — `POST` is refused with 405.
- `TestPageContent::test_contact_lists_social_links` — reads `contact_links` from `content.json` and asserts every
  URL appears in the page, each with `target="_blank"`, and that the page contains no `<form>` element.

If a form is ever added, those three tests are the place to change the contract, together with `README.md` and
this document.

## What is not covered

- `app/static/js/main.js`: the portfolio filter and the smooth scrolling are checked by hand in a browser.
- The static export: `generate_static.py` has no test. Run it and look at `build/`; `docs/static_site.md`
  describes what should appear.
- `content.json` and `metadata.json` are read by the app but not validated against a schema, so a missing key
  surfaces as a rendered blank rather than a failure.
- External URLs: the social links are rendered, never fetched.

## Reading a failure

- `500` from a route: the template asked for a key that `content.json` or `metadata.json` does not have.
  `app/__init__.py` loads both at import time, and a missing file fails the whole session rather than one test.
- `405` on `POST /contact`: expected, see above.
- `ModuleNotFoundError: No module named 'app'`: run pytest from the repository root, or check that
  `tests/conftest.py` still inserts the root on `sys.path` before importing.
- A test that passes locally but not in CI usually means a missing file under `app/static/images/`; the image
  tests read the filesystem, not the Flask static route.

## Adding a test

Put it in the class that matches what it checks, or add a class when the subject is new. Use the `client`
fixture rather than building an app inside the test, and assert on the rendered response, not on internal
helpers. A page-level assertion is cheap and catches template regressions that unit tests miss.
