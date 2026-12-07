# Deployment — Netlify builds and publishes the static site

How the site reaches production: Netlify clones the repository, runs the Flask export, and publishes the
result. No GitHub Actions workflow, no deploy token, no CI secrets.

**Status: first deploy in progress.** The site is being connected to the `main` branch of the GitHub repo;
`netlify.toml` already carries the build command, publish directory and Python version, so the first build
should export and publish `build/`. What remains is the first build log check and the live asset check
(`T9/W3`-`T9/W6`). Netlify's documentation was read on 2026-12-07.

## Connecting the repository: what goes in each field

From the Netlify import screen (*Add new project → Import an existing project → GitHub → owlmovement*):

| Field | Value | Why |
| --- | --- | --- |
| Git repository | `owlmovement` | the only source |
| Branch to deploy | `main` | production branch, confirmed `T9/W1` |
| Base directory | leave empty | the export runs from the repo root and `netlify.toml` sits there |
| Build command | `python -m pip install -r requirements.txt && python generate_static.py` | explicit install avoids depending on Netlify's language detection; the export writes `build/` |
| Publish directory | `build` | relative to the base directory; **no leading slash**, and only files inside it are deployed |
| Functions directory | leave empty | there are no functions; pointing it at `build/` would make Netlify scan the exported site for code files to deploy |
| Environment variables | none needed | `PYTHON_VERSION` lives in `netlify.toml`, so it is versioned with the code |

Two things to know about that screen:

- The form is only the initial default. Netlify reads `netlify.toml` on every build and **file settings win**
  on any conflict, so keep the two in agreement instead of maintaining them separately.
- The values are relative to the base directory. A publish directory written as `/build/` is not the
  documented form and resolves differently from `build`; the file uses the plain relative path.

## What runs today

| Piece | State |
| --- | --- |
| `netlify.toml` | carries `command`, `publish = "build"` and `PYTHON_VERSION = "3.13"` |
| Netlify project | import screen open; production branch `main` (`T9/W1`) |
| `generate_static.py` | produces the whole site into `build/`; works locally, never runs in a build |
| `requirements.txt` | `Flask==3.1.1`, runtime only, everything the export needs |
| `.github/workflows/` | does not exist, and does not need to |

Before the file was fixed, a push triggered a build with no command that published the repository as-is.
With the file in place the build exports the site; the open question is only whether the build log confirms
the interpreter and the dependency install.

## Target pipeline

```text
push to main ──► Netlify build (Linux image, Python 3.13)
                    │  install step: python -m pip install -r requirements.txt
                    │  command: python generate_static.py
                    ▼
                 publish directory: build/  ──► production deploy
pull request  ──► same build ──► deploy preview URL, production untouched
```

Netlify owns the build and the deploy; the repository owns the configuration. The result is the same
`build/` tree you get locally, produced by the same script.

## Why Netlify's build instead of GitHub Actions

| | Netlify builds (chosen) | Actions builds, Netlify stores |
| --- | --- | --- |
| What has to exist | a connected repo and a `netlify.toml` | a workflow plus a Netlify token in repository secrets |
| Credential in CI | none | account-wide personal access token |
| Language version | `PYTHON_VERSION` in `netlify.toml` | `setup-python` in the workflow |
| Deploy previews per PR | automatic | needs a draft-deploy step |
| Where to read a failure | Netlify build log | Actions job log |
| Cost model | Netlify build minutes | GitHub Actions minutes |
| Extra failure mode | build image drift | action version drift, token expiry, third-party action supply chain |

The trade is explicit: fewer moving parts and no token, in exchange for the build environment being
Netlify's image rather than an environment this repository pins end to end. `PYTHON_VERSION` shrinks that
gap to the interpreter version.

## The target `netlify.toml`

Replaces the current contents (`T9/W2`):

```toml
"$schema" = "https://open-api.netlify.com/netlify.schema.json"

[build]
  command = "python -m pip install -r requirements.txt && python generate_static.py"
  publish = "build"

[build.environment]
  PYTHON_VERSION = "3.13"
```

Details that matter:

- File-based settings beat the Netlify UI on any conflict. Set build settings here, not in two places.
- `command` runs in Bash. It runs from the base directory, which is the repo root by default, and `publish`
  is relative to that.
- Netlify installs `requirements.txt` with `pip` itself when it detects Python dependencies. The command
  repeats the install explicitly, so the build does not depend on that detection firing (`T9/W3`).
- `PYTHON_VERSION` takes `x.y` and the build image can install any official CPython release. `3.13` is
  pinned because it is certain to be available; the local interpreter is 3.15 and the export uses nothing
  version-specific, so parity is not needed. Bumping to `3.15` is a one-line change plus one rebuild
  (`T9/W4`).
- `runtime.txt` containing only `x.y` with **no trailing newline** is the alternative to the env var. The
  env var in `netlify.toml` is preferred: it is versioned with the config and has no newline trap.
- The same `[build]` block can hold `ignore`, a Bash command that decides whether a build is needed. Useful
  later to skip builds for docs-only commits; not needed yet.
- Nothing secret belongs in this file. If the build ever needs a value, set it in the Netlify UI with the
  build scope, not in the repository.

## One-time setup

1. **Connect the repository.** Netlify → *Add new site* → *Import an existing project* → GitHub → this
   repo. Production branch `main`.
2. **Let the file drive the build.** Leave the dashboard build command and publish directory empty so
   `netlify.toml` decides. The dashboard will display the file's values after the first build.
3. **Set no environment variables.** The export needs none. `SECRET_KEY` only matters if the Flask app is
   ever hosted instead of exported.
4. **Run the first build.** Either push to `main` or use *Deploys → Trigger deploy → Deploy site*.
5. **Read the log before trusting the site** (`T9/W3`, `T9/W4`, `T9/W6`):

   ```text
   Python version: 3.13.x
   pip install -r requirements.txt      # Flask 3.1.1
   python generate_static.py            # 5 pages, static assets copied
   Deploying to production
   ```

6. **Confirm deploy previews.** Open a pull request; Netlify comments a preview URL. Production stays on the
   last `main` deploy.

## What the export does that the build depends on

`generate_static.py` deletes `build/`, writes five HTML pages, copies `app/static/{css,js,images}`, and
emits `robots.txt` and `sitemap.xml`. Two consequences for a hosted build:

- Icons are **committed**, not regenerated: `tools/make_favicon.py` needs `vtracer` and ImageMagick, which
  the build image does not provide out of the box. The build only copies the files. Keep them committed, and
  do not add the icon pipeline to `command`.
- `build/` is gitignored. Nothing about the deploy depends on locally generated output, so a clean clone
  builds the same site.

## Verifying a deploy

After the first successful build, run these and record the result in `DONE.md` when the task closes:

```sh
curl -sI https://<site>/static/css/style.css          # 200, text/css
curl -sI https://<site>/static/images/favicon.ico     # 200, image/vnd.microsoft.icon
curl -sI https://<site>/static/images/apple-touch-icon.png
curl -s https://<site>/ | grep -c 'rel="icon"'        # 1
```

Then check the Netlify UI: the deploy marked *Published* is the build that ran `generate_static.py`, not an
older repo-root deploy.

## Deploy previews and contexts

- Pull requests from this repository get a deploy preview on a `deploy-preview-<n>` subdomain. Forks do not
  get a Netlify build by default, because builds would run untrusted code with the site's build settings.
- `[context.deploy-preview]` and `[context.branch-deploy]` blocks can override `[build]` per context, for
  example a shorter command or a noindex header. Not needed today.
- Branch deploys for non-`main` branches are opt-in in the site settings.

## Local equivalent

The published output is reproducible without Netlify:

```sh
python3 generate_static.py
python3 -m http.server 8000 --directory build/
```

A manual deploy is optional and only useful to test something the build cannot:

```sh
netlify deploy --dir=build      # draft deploy, separate URL
netlify deploy --prod --dir=build
```

Those two commands need a Netlify token and site ID. They are not part of the normal workflow, and the
names are documented in [`.env.example`](../.env.example).

## Rollback

Netlify UI → *Deploys* → pick the last good deploy → *Publish deploy*. Two clicks, no rebuild, no token.
The CLI has no rollback command (checked against the 27.23.0 command list: `api`, `build`, `deploy`, `env`,
`functions`, `link`, `logs`, `open`, `serve`, `sites`, `status`, `watch`).

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'flask'` | the install step did not run before the export | the command installs explicitly; if it still fails, read the pip output in the log (`T9/W3`) |
| Build uses a different Python than 3.13 | `PYTHON_VERSION` missing, misspelled, or overridden in the dashboard | the file wins on conflict; read the log's version line |
| `Deploy directory 'build' does not exist` | the command failed, or `publish` does not match the script's output directory | check the command's exit status; the script writes to `build/` |
| Site shows templates or 404s on `/static/...` | the deploy published the repo root instead of `build/` | check the dashboard still shows the file's values, then redeploy |
| Icons 404 although they exist locally | the icon files never got committed | `git status app/static/images/`; the build copies only what is in the repo |
| Build succeeds but the site is unchanged | deploy stayed a draft | check *Published deploy* in the UI |
| Build skipped on a push that changed nothing relevant | Netlify's default ignore behaviour | expected; add an `ignore` rule only if it skips too much |
| Deploy preview missing on a PR | PR came from a fork, or branch deploys are disabled | expected for forks; enable branch deploys for same-repo branches if wanted |

## Costs and limits

- Builds consume Netlify build minutes according to the site's plan; Actions minutes are not involved.
- A build clones the repo, installs one pinned package, and runs a script that writes five files, so it
  takes well under a minute of compute.
- Deploy previews consume build minutes too. If that becomes an issue, add an `ignore` command so doc-only
  changes skip the build.

## Alternatives considered (research 2026-12-07)

Kept because the decision can reverse, and because the versions were checked at the time:

| Option | Version checked | Why not chosen |
| --- | --- | --- |
| GitHub Actions + pinned Netlify CLI | `netlify-cli` 27.23.0, needs Node >= 22.13.0 | account-wide token in CI, second build system, version drift in the workflow |
| `nwtgck/actions-netlify` | v4.0.0, `node24` | third-party action executes with the deploy token; PR comments are the only extra |
| `netlify/actions/cli` | `@master`, no releases | official but SHA-pinned only, Docker startup cost |
| `South-Paw/action-netlify-deploy` | archived 2022 | unmaintained |
| Netlify git build + build hook | — | the chosen path plus an HTTP trigger; only worth adding for on-demand rebuilds |
| Manual `netlify deploy` from a laptop | CLI 27.23.0 | no audit trail, depends on one machine |

With Actions the pipeline needed `actions/checkout` v7.0.1, `setup-python` v7.1.0, `upload-artifact` v7.0.2
and `download-artifact` v8.0.2. All of that is unnecessary now, because Netlify checks out the repo itself.

## Optional hardening (deferred, `T9/W8`)

A `[[headers]]` block for `/static/images/*` with `cache-control = "public, max-age=31536000, immutable"`
would cut repeat requests. The paths are unhashed, so a long cache means a renamed icon stays stale for up
to a year. Deferred until the asset naming question is settled.

A test-only GitHub workflow was also considered and dropped for now: tests are red (`T1`, `T3`), and
publishing no longer needs Actions. Add one when the suite is green and a gate is wanted before deploy.
