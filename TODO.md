# TODO

Current focus: **T5 - source artwork location**. T1-T4 and T9 are in `DONE.md`.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T5 - source artwork location

Goal: the 1.09 MB original stays in the repository but out of the published static directory (finding F9).

- [ ] W1: `git mv app/static/images/owlmovement.png assets/source/owlmovement-original.png` — `grep -rn "owlmovement.png" app/ build/` finds nothing
- [ ] W2: point `SRC` in `tools/make_favicon.py` at the new path — the pipeline rebuilds the committed icons unchanged
- [ ] W3: record the deploy size change — `du -sh build/static/images` before and after, roughly 1.1 MB smaller

Done when: the static export carries no source artwork and the icons still regenerate from the moved file.

## T6 - 16 px icon legibility

Goal: the mark stays visible on a near-black tab at 16 px (finding F1).

- [C] W1: choose the small-size treatment — question: 1-2 px cream halo behind the silhouette, opaque navy badge, or accept the current frame? Recommended: halo, because it stays invisible on light tabs and keeps the icon transparent
- [ ] W2: implement the choice in `build_favicons()` in `tools/make_favicon.py` — the 16 px frame is distinguishable on `#000`, `#1f2430` and `#fff`
- [ ] W3: rebuild and check — `identify app/static/images/favicon.ico` still lists 16/32/48/64/128, and corners stay transparent for the halo option

Done when: the 16 px entry reads on a dark tab strip and no larger frame changed appearance unintentionally.

## T7 - favicon regression tests

Goal: a template edit cannot silently drop the icon links (finding F12).

- [B] W1: add a `TestIcons` class asserting the three `<link>` tags on all five routes — blocked by T1, the suite cannot start; unblocks when T1/W3 is `[x]`
- [B] W2: assert the referenced files exist on disk and `favicon.ico` begins with `\x00\x00\x01\x00` — blocked by T1; unblocks when T1/W3 is `[x]`

Done when: removing a `<link>` line or an icon file turns the suite red.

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
