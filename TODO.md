# TODO

Current focus: **T25 - decouple the domain from the Netlify hostname** (the old `T9/W10`), which starts with the origin-hostname decision. T15-T24 are closed; `T13/W6` stays in the register.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T25 - decouple the domain from the Netlify hostname
Goal: nothing in the deployment path names `owlmovement.netlify.app` any more, so renaming or re-importing the
Netlify site costs one DNS record instead of silently 404-ing the domain.

Carries register item `T9/W10`. What the coupling is today, measured 2026-12-07:

| Where | Value | Fails how |
| --- | --- | --- |
| Worker `ORIGIN_URL` (`00-docs` `zones.json`) | `https://owlmovement.netlify.app` | rename → the whole domain returns "Site not found", the Netlify URL keeps working |
| `www` CNAME | `owlmovement.netlify.app` (proxied) | rename → `www` breaks on its own |
| apex CNAME | `apex-loadbalancer.netlify.com` | Netlify's stable apex target, not site-specific |

`zones.json` already contains the pattern for the sibling site: `allucanget.biz` proxies to
`https://origin.allucanget.biz`, an origin host inside its own zone. This task copies it.

- [x] W1: confirm the origin hostname — recommended `origin.coreypellizzi.com`; question for the owner: approve that name, or prefer `site.`/`src.` instead? The record must not be proxied, or the Worker's subrequest re-enters this zone — the owner chose `origin.coreypellizzi.com` on 2026-12-07
- [x] W2: create the DNS record — CNAME `origin` -> `owlmovement.netlify.app`, proxy off; `dig +short origin.coreypellizzi.com` returns `owlmovement.netlify.app` — created through the Cloudflare API, id `1204cc461cd0fdff90a3133ec8f408b9`, proxy off; `dig` resolves to `owlmovement.netlify.app` and its IPs
- [B] W3: add the hostname to the Netlify site's domains — `https://origin.coreypellizzi.com/` answers 200 with `x-nf-request-id`, not Netlify's "Not found" page — blocked by no Netlify API token in this environment (`.env` holds only `NETLIFY_SITE_ID`, and the CLI has no stored login); unblocks when `NETLIFY_AUTH_TOKEN` is in `.env`, or the domain is added in the dashboard. The host currently answers 404 from Netlify, as expected for an unregistered hostname
- [B] W4: repoint the `www` record at it — `www.coreypellizzi.com` still answers 200 and no DNS record names `owlmovement.netlify.app` — W4 is blocked by W3 — pointing `www` at a host that answers 404 would take the site down
- [B] W5: repoint the Worker in `00-docs` — `zones.json` origin becomes `https://origin.coreypellizzi.com`, `scripts/generate-config.py` rewrites `wrangler.coreypellizzi.toml`, `--check` passes and `wrangler deploy` ships it — W5 is blocked by W3 — flipping `ORIGIN_URL` first would 404 the whole domain
- [B] W6: fix the stale row in `00-docs` `VENDOR.md` — it still lists `cheerful-bombolone-0947f9.netlify.app`, the site deleted on 2026-12-07 — W6 is blocked by W5, whose result it documents
- [B] W7: verify the decoupling end to end — `grep -r owlmovement.netlify.app` finds nothing in `zones.json` or the generated config, and `coreypellizzi.com`, `www.` and `origin.` each serve `/music` with 200 — W7 is blocked by W4 and W5
- [B] W8: update `docs/deployment.md` § Custom domain — the Worker addresses the site by an origin host this zone owns, and a Netlify rename is now one DNS edit instead of a silent outage — W8 is blocked by W7, whose outcome it describes

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [D] T13/W6: replace the two three-up card grids (home "Featured Work", `/projects` "Featured Shows") with flat editorial lists — deferred by the owner 2026-12-07; revisit when the home page is next redesigned
