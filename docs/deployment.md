# Deployment — Netlify builds and publishes the static site

How the site reaches production: Netlify clones the repository, runs the Flask export, and publishes the
result. No GitHub Actions workflow, no deploy token, no CI secrets.

**Status: deployed.** The first production build from `main` succeeded on 2026-12-07 and the site is live at
`https://owlmovement.netlify.app`. The build log confirmed the interpreter, the dependency install and the
publish directory (`T9/W3`, `T9/W4`, `T9/W6`). Still open: a deploy preview has not been exercised yet
(`T9/W5`), and the canonical domain in `metadata.json` does not serve this site yet (`T9/W9`). Netlify's
documentation was read on 2026-12-07.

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

## Verified first build (2026-12-07)

What the log actually showed, so the next person does not have to re-derive it:

| Line | Meaning |
| --- | --- |
| `build-image version: … (noble-new-builds)` | Ubuntu Noble build image |
| `mise python@3.13.18` then `Python version set to 3.13` | tool versions are installed with `mise`, not `pyenv`; `PYTHON_VERSION` is honoured |
| `Installing pip dependencies from requirements.txt` | Netlify runs its own pip install before the command, from the file, with no extra configuration |
| `build.command from netlify.toml` → `$ python -m pip install … && python generate_static.py` | the file's command wins; the explicit install reports `Requirement already satisfied` and costs well under a second |
| `Created build directory structure at: /opt/build/repo/build` | the export ran from the repo root, not from a subdirectory |
| `Generated 5 static HTML pages` … `Total files: 30` … `Total size: 8.83 MB` | the full export |
| `Secrets scanning complete. 54 file(s) scanned. No secrets detected` | Netlify scans code and output; `.env` is absent, as intended |
| `Starting to deploy site from 'build'` | `publish` resolved correctly |
| `13 new file(s) to upload` | uploads are deduplicated by hash, so only the new HTML and the recently changed assets were transferred; the 3 MB gif and 2.2 MB png were already on the CDN |
| `Site is live` — build 1.2 s, whole request 14.9 s | timings to compare against if builds slow down later |

Two consequences:

- The `python -m pip install` prefix in `netlify.toml` duplicates a step Netlify already performs. It stays
  because it costs under a second and removes one dependency on language detection.
- Deploys are atomic: the previous deploy published the repository root, and none of those files survive,
  because only the publish directory's contents are uploaded.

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
curl -s https://<site>/ | grep -c 'rel="icon"'        # 2: favicon.ico and favicon-256.png
```

Then check the Netlify UI: the deploy marked *Published* is the build that ran `generate_static.py`, not an
older repo-root deploy.

## Cache invalidation (T21)

Cloudflare sits in front of Netlify through the Worker that proxies `coreypellizzi.com`, so two caches stack:
Netlify's own CDN and Cloudflare's edge.

Measured on the live site (2026-12-07):

| Path | `cache-control` from Netlify | `cf-cache-status` | Meaning |
| --- | --- | --- | --- |
| `/` and every page | `public, max-age=0, must-revalidate` | `DYNAMIC` | not cached at the edge; a deploy is visible at once |
| `/static/*` | `public, max-age=14400, must-revalidate` | `MISS` / `REVALIDATED` | cached for up to four hours |

So pages are never stale, but a deploy that rewrites `style.css` or a background image can sit behind an
edge copy for the rest of those four hours.

`plugins/purge-edge-cache/` is a local Netlify build plugin that calls the Cloudflare purge API in `onSuccess`,
which fires once the deploy is published. That order matters: a purge during the build would be refilled by
traffic from the old origin before the new files land.

Set these in Netlify (Site configuration → Environment variables):

| Variable | Source |
| --- | --- |
| `CLOUDFLARE_ZONE_ID` | the zone listing call in `.env.example`; `coreypellizzi.com` is `985e733a02ecbe808f44240b9d267dc2` |
| `CLOUDFLARE_PURGE_TOKEN` | a Cloudflare API token limited to `Zone → Cache Purge → Purge` on that zone |

Without them the plugin logs "Edge cache untouched" and the deploy continues, so forks and local builds work.

Manual purge, for the times a deploy predates the plugin or something needs dropping by hand:

```sh
python3 tools/purge_cache.py                          # everything in the zone
python3 tools/purge_cache.py --list https://coreypellizzi.com/static/css/style.css
```

Both the plugin and the tool read `.env` when the variables are not exported.

Verifying it worked: purge, then request a cached asset and read the header back.

```sh
python3 tools/purge_cache.py
curl -sI https://coreypellizzi.com/static/css/style.css | grep -i cf-cache-status   # MISS, then REVALIDATED
```

## Checks on a pull request

Two separate things run when a pull request opens.

**Netlify** builds a deploy preview and reports three inspectors — *Header rules*, *Redirect rules* and *Pages
changed*. They confirm the preview built and note what the deploy changes; they do not run any code.

**GitHub Actions** (`.github/workflows/tests.yml`) runs the gate:

```sh
python -m pytest -q          # the 74 tests in tests/
python generate_static.py    # the export must still build
```

on Python 3.13, the version `netlify.toml` gives the build image, installing `requirements.txt` and
`requirements-dev.txt` and nothing else. No secrets are involved, so the workflow also runs on pull requests from
forks. It repeats on every push to `main` so the default branch cannot drift green-by-accident.

Adding a page means adding it to the list the last step checks (`index bio portfolio projects contact music`),
otherwise its missing file is caught only by hand.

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

## Custom domain: coreypellizzi.com

The domain does not point straight at Netlify. Cloudflare owns the zone, proxies it, and a Worker sits in front
of it, so a request travels:

```
browser → Cloudflare edge (proxied zone, WAF, HSTS preload)
        → Worker matomo-ai-tracker-coreypellizzi   routes: coreypellizzi.com/*, www.coreypellizzi.com/*
             · rewrites the origin host to $ORIGIN_URL, keeps the public host in x-forwarded-host
             · posts an async Matomo hit for allowlisted AI crawlers; fail-open, never delays the response
        → https://origin.coreypellizzi.com         CNAME → owlmovement.netlify.app, DNS only
        → the Netlify production deploy
```

Zone rules that matter: a 301 redirect rule sends `www` to the apex, and a cache rule keeps
`/.well-known/acme-challenge/*` out of the cache. Cloudflare uses SSL mode Full (strict); the origin certificate
is Netlify's, issued for the alias `origin.coreypellizzi.com` that the site holds alongside the apex.

**The origin is a host this zone owns.** Until 2026-12-07 the Worker addressed the site by its generated
`*.netlify.app` name, so renaming or re-importing the Netlify site silently 404-ed the domain while the Netlify URL
kept working — that is exactly what happened when `cheerful-bombolone-0947f9.netlify.app` was deleted. The
indirection is now a record we control:

| Record | Type | Points at | Proxy |
| --- | --- | --- | --- |
| `origin.coreypellizzi.com` | CNAME | `owlmovement.netlify.app` | **off** |
| `www.coreypellizzi.com` | CNAME | `origin.coreypellizzi.com` | on |
| `coreypellizzi.com` | CNAME | `apex-loadbalancer.netlify.com` | on |

`origin.coreypellizzi.com` is an **alias on the Netlify site**, so Netlify serves it and holds its certificate. The
record must stay unproxied: a proxied one would send the Worker's subrequest back into this zone and around again.

So the `.netlify.app` name appears in exactly one place — that CNAME — and `zones.json` names
`https://origin.coreypellizzi.com` instead. If the Netlify site is renamed, one DNS record moves:

```sh
# Cloudflare dashboard → DNS → origin → point it at the new <site>.netlify.app target
curl -sI https://origin.coreypellizzi.com/ | head -1     # must answer 200 before anything else
```

Nothing in the Worker or in this repository needs to change. The `00-docs` repository holds `ORIGIN_URL`, and it
now names the alias; changing it for other reasons still goes through `python3 scripts/generate-config.py` and
`npx wrangler deploy --config wrangler.coreypellizzi.toml`.

Diagnosis, when the custom domain breaks: curl the origin host first. `https://origin.coreypellizzi.com/` answering
200 while the domain does not points at the Worker; a Netlify 404 carrying `x-nf-request-id` means Netlify answered
but does not know the hostname, so the alias is missing on the site.

Because the Worker rewrites the host, Netlify never sees `coreypellizzi.com`: the domain is not a Netlify custom
domain, so Netlify-side domain features (its own `www` redirect, domain analytics) do not apply. Canonical and
`og:url` values come from `metadata.json` and match the host that serves them. The apex record still CNAMEs to
`apex-loadbalancer.netlify.com`, a remnant of the earlier Netlify DNS setup; it is unused while the Worker is in
front and would only serve as a fallback if the Worker were paused.

`owlmovement.netlify.app` still serves the same deploy directly, which is how a deploy can be checked without
touching DNS or the Worker.

## Rollback

Netlify UI → *Deploys* → pick the last good deploy → *Publish deploy*. Two clicks, no rebuild, no token.
The CLI has no rollback command (checked against the 27.23.0 command list: `api`, `build`, `deploy`, `env`,
`functions`, `link`, `logs`, `open`, `serve`, `sites`, `status`, `watch`).

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'flask'` | the install step did not run before the export | the command installs explicitly, so read the pip output above it in the log; if pip hits the network, re-run the build |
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
