# Data Rounder: instructions for coding agents

This is a personal blog whose purpose is learning by teaching. Setup, commands and the publishing steps are in `README.md`; read it first.

## Layout

- `content/posts/<slug>/`: one folder per post, with `index.md`, its figures and the scripts that make them
- `content/categories/`: the three categories; use their folder names in `categories`
- `archetypes/posts.md`: the template behind `make new-post`
- `layouts/`, `assets/css/extended/`: overrides of the PaperMod theme
- `static/katex/`: math stylesheet and fonts
- `.llms/skills/verify-data-rounder/`: browser tests, and a map of what each one covers
- `archives/articles/`: old articles, not published; leave them alone

## Publishing

- The repo is public. Running the `Site` workflow by hand publishes the site; a push doesn't.
- Never push, run that workflow, or change `draft: true` without the author's explicit approval.

## Writing

- Never invent citations, results or numbers. Results come from a script in the post's folder that you have run.
- Separate established facts from guesses, and state assumptions and limits.
- Help with research, code and review, but keep the author's reasoning and meaning. Don't write their opinions for them.
- Never include confidential or employer information, credentials, internal links or a work email. This applies to commit metadata too.

## Code

- Prefer built-in Hugo and PaperMod features. Override the theme in `layouts/` or `assets/`; never edit it.
- Don't add tools or dependencies until a real post needs them.
- Before you say a change is done, run `make verify` and look at its screenshots. `.llms/skills/verify-data-rounder/SKILL.md` explains it.
