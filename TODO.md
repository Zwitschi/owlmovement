# TODO

Current focus: **nothing open**. Every task is in `DONE.md`; the register holds `T9/W5` (needs a pull request) and `T9/W10` (deferred).
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [B] T9/W5: confirm a pull request produces a deploy preview and nothing reaches production — blocked by no pull request existing on the repository; unblocks when a PR is opened against `main`
- [D] T9/W10: decouple the domain from the Netlify site's generated hostname — deferred: the coupling is documented and the fix is three commands; revisit when the site is renamed again or a second environment is added
- [D] T10/W1-W8: GitHub Actions publish pipeline — retired 2026-12-07, publishing goes through Netlify's build tools instead (T9); nothing was implemented, and the research that made Actions attractive is kept in `docs/deployment.md` § Alternatives considered
