# Documentation

This folder contains focused guides for the Owlmovement website:

- [`content.md`](content.md) records the source site's discovered pages, media, and content, along with notes about how that material was brought into the project. Its implementation examples include historical references; the current content source is the root [`content.json`](../content.json).
- [`metadata.md`](metadata.md) explains the site's page metadata and SEO tags. Metadata is currently stored in the root [`metadata.json`](../metadata.json) and rendered by the Flask templates.
- [`static_site.md`](static_site.md) describes generating and serving the static site with the root [`generate_static.py`](../generate_static.py).
- [`deployment.md`](deployment.md) records how the exported site is published: Netlify's own build pipeline, the `netlify.toml` settings it needs, how a deploy is verified and rolled back, and why a GitHub Actions pipeline was dropped. Marked as planned until `netlify.toml` carries the build command.
- [`testing.md`](testing.md) describes the automated tests in [`tests/`](../tests/) and how to run them.

## Internal task management

The project also keeps task tracking in the repository root:

- [`TODO.md`](../TODO.md) tracks planned work and follow-ups.
- [`DONE.md`](../DONE.md) keeps a record of completed work.
- [`AGENTS.md`](../AGENTS.md) holds the working rules for AI agents, including the task and work item conventions the trackers follow.

These files are for project task management, not user-facing website documentation.
