# TODO

Current focus: **T14 - remove the dead contact-form styles**. T13 is in `DONE.md` with W6 deferred; the register also holds `T9/W5` and `T9/W10`.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T14 - remove the dead contact-form styles
Goal: `style.css` stops carrying rules for a form the site no longer has.

- [ ] W1: delete `.contact-form`, `.form-group`, its `label`/`input`/`textarea` rules and the focus states — `grep -n "form-group\|contact-form" app/static/css/style.css` returns nothing and `python3 generate_static.py` still renders all five pages

Done when: the stylesheet has no rule for an element no template renders.

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [D] T13/W6: replace the two three-up card grids (home "Featured Work", `/projects` "Featured Shows") with flat editorial lists — deferred by the owner 2026-12-07; revisit when the home page is next redesigned
- [B] T9/W5: confirm a pull request produces a deploy preview and nothing reaches production — blocked by no pull request existing on the repository; unblocks when a PR is opened against `main`
- [D] T9/W10: decouple the domain from the Netlify site's generated hostname — deferred: the coupling is documented and the fix is three commands; revisit when the site is renamed again or a second environment is added
- [D] T10/W1-W8: GitHub Actions publish pipeline — retired 2026-12-07, publishing goes through Netlify's build tools instead (T9); nothing was implemented, and the research that made Actions attractive is kept in `docs/deployment.md` § Alternatives considered
