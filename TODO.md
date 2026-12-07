# TODO

Current focus: **T23 - the page title repeats the site name**, found during the post-merge check. T15-T22 closed on 2026-12-07; PR #2 merged as `7062f1c` and `/music` is live. The register holds `T9/W10`, `T13/W6` and `T10`.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T23 - the page title repeats the site name
Goal: every `<title>` names the brand once.

Found on 2026-12-07 while checking the merged music page: `_base.html` renders
`<title>{{ title }} - Corey Pellizzi</title>`, and every entry in `metadata.json` already ends with the brand, so
all six pages ship a doubled suffix — `Contact - Get In Touch With Corey Pellizzi - Corey Pellizzi`. The home page
is the worst case, because its title starts with the brand as well.

- [x] W1: stop the template appending a second brand — the suffix is added only when the metadata title does not already contain `Corey Pellizzi`, and a test holds every page to exactly one occurrence — `_base.html` composes the title conditionally; six pages now name the brand once, `TestPageTitle` holds the rule with three cases, and `docs/metadata.md` gained a "Title rule" section. 72 tests pass, the export carries the corrected titles

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [D] T13/W6: replace the two three-up card grids (home "Featured Work", `/projects` "Featured Shows") with flat editorial lists — deferred by the owner 2026-12-07; revisit when the home page is next redesigned
- [D] T9/W10: decouple the domain from the Netlify site's generated hostname — deferred: the coupling is documented and the fix is three commands; revisit when the site is renamed again or a second environment is added
- [D] T10/W1-W8: GitHub Actions publish pipeline — retired 2026-12-07, publishing goes through Netlify's build tools instead (T9); nothing was implemented, and the research that made Actions attractive is kept in `docs/deployment.md` § Alternatives considered
