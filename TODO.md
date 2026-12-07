# TODO

Current focus: **T6 - 16 px icon legibility**, which waits on decision D2 (halo, badge or accept). T1-T5, T7 and T9 are in `DONE.md`; T8 waits on D3.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T6 - 16 px icon legibility

Goal: the mark stays visible on a near-black tab at 16 px (finding F1).

- [C] W1: choose the small-size treatment — question: 1-2 px cream halo behind the silhouette, opaque navy badge, or accept the current frame? Recommended: halo, because it stays invisible on light tabs and keeps the icon transparent
- [ ] W2: implement the choice in `build_favicons()` in `tools/make_favicon.py` — the 16 px frame is distinguishable on `#000`, `#1f2430` and `#fff`
- [ ] W3: rebuild and check — `identify app/static/images/favicon.ico` still lists 16/32/48/64/128, and corners stay transparent for the halo option

Done when: the 16 px entry reads on a dark tab strip and no larger frame changed appearance unintentionally.

## T8 - icon cleanup

Goal: no transparent iOS tile and no unreferenced icon files (findings F11, F13).

- [C] W1: decide the fate of the legacy `favicon.svg` — question: keep it as a brand asset or delete it? Recommended: delete, the history keeps it
- [ ] W2: flatten `apple-touch-icon.png` onto `#002E54` in `build_favicons()` — `identify -verbose` reports no alpha channel for that file only
- [ ] W3: apply W1's decision — nothing under `app/static/images/` is unreferenced, with T7/W2 guarding the wiring

Done when: every file in `app/static/images/` is used by a template or documented as a build deliverable, and the iOS tile has no alpha.

## T11 - AGENTS.md evaluation diagnostics

Goal: the Chat Customizations Evaluations diagnostics on `AGENTS.md` are resolved, with no new sections added.

- [x] W1: resolve the approval-rule contradiction with the closeout sweep — `git --no-pager diff AGENTS.md` shows section 1 naming section 7 as the only exception, and section 7 saying the same
- [x] W2: remove `next` from the approval word list and add a rule for unlisted replies — `grep -n "explicit approval" AGENTS.md` matches both the approval rule and the closeout sweep
- [x] W3: make the verification list cumulative instead of first-match — `grep -n "Run every option that applies" AGENTS.md` matches the verification section

Done when: re-running the analyzer reports no contradiction, ambiguity or coverage-gap diagnostic on `AGENTS.md`. That re-run is the user's step — the agent cannot invoke the extension — so the section stays here until it is confirmed.

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [B] T9/W5: confirm a pull request produces a deploy preview and nothing reaches production — blocked by no pull request existing on the repository; unblocks when a PR is opened against `main`
- [D] T9/W10: decouple the domain from the Netlify site's generated hostname — deferred: the coupling is documented and the fix is three commands; revisit when the site is renamed again or a second environment is added
- [D] T10/W1-W8: GitHub Actions publish pipeline — retired 2026-12-07, publishing goes through Netlify's build tools instead (T9); nothing was implemented, and the research that made Actions attractive is kept in `docs/deployment.md` § Alternatives considered
