# Write a post

The author creates a draft with one command, edits it, and sees it in the preview.

## Sub-features

- `create` makes a draft with the exact title.
- `refuse` rejects a missing title.
- `preview` shows the draft at a fixed address.

## How to get to it (user POV)

- Run `make new-post TITLE="My Title"`.
- Run `make serve` and open <http://localhost:1313>.

## Driving it with verify.py

Preconditions: port 1314 is free.

- **Create.** Runs `make new-post` with a title that contains quotes, `+` and `&`. `content/posts/verification-post-a-b-more/index.md` exists, has `draft: true` and keeps the exact title.
- **Refuse.** Runs `make new-post` with no title. It exits with an error.
- **Preview.** Runs `make serve PORT=1314`. The homepage shows the draft's summary.

## Gotchas

- `make serve` stops with an error if its port is taken. It never moves to another port.
- `make serve` keeps its pages in memory, so drafts never reach `public/`.
