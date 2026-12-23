---
name: verify-data-rounder
description: Verify the Data Rounder blog (Hugo and PaperMod) in a real browser. Use after changing posts, templates, styles, config, versions or the Makefile, and before publishing.
---

# Verify Data Rounder

Data Rounder is a static blog. Readers use it in a browser. The author uses it through `make`. `verify.py` drives both.

```bash
make verify                                                 # everything, about 10 seconds
uv run .llms/skills/verify-data-rounder/verify.py read find  # only the named features
```

The exit code is 0 only if every check passes. A pass needs the evidence too, so open the screenshots of the pages your change affects.

## Launch

`verify.py` starts and stops its own site. It copies the working tree, uncommitted files included, to a temporary folder. It writes a post there with `make new-post` and runs `make serve PORT=1314`. The site is ready when the homepage shows that post's summary.

Setup needs `uv`, Go and `make`, as in `README.md`, plus a browser, installed once:

```bash
uvx playwright@1.66.0 install chromium
```

Port 1313 belongs to the author's preview. Never stop it or run checks against it. To run two verifications side by side, use two checkouts and set `VERIFY_PORT` in one of them.

## Doctor

```bash
uv run .llms/skills/verify-data-rounder/verify.py doctor
```

This checks that the author's preview on port 1313 is up, is Data Rounder and uses the Hugo version pinned in the `Makefile`. It changes nothing. `verify.py` runs the same check on its own site before driving it.

If the site on port 1314 doesn't start, read `.verify/server.log`.

## Drive

| Feature | Command | Map |
|---|---|---|
| Write a post | runs first every time | [features/write-a-post.md](features/write-a-post.md) |
| Read a post | `verify.py read` | [features/read-a-post.md](features/read-a-post.md) |
| Find a post | `verify.py find` | [features/find-a-post.md](features/find-a-post.md) |
| Publish the site | `verify.py publish` | [features/publish-the-site.md](features/publish-the-site.md) |

When you add a feature that readers or the author will use, add its checks to `verify.py` and its entry to the map.

## Evidence

Everything goes to `.verify/`, which Git ignores. The next run overwrites it.

- `report.txt` lists every check and its result.
- `read-<post>-<width>-<theme>.png` shows each post at 390 and 1280 px, in light and dark.
- `find-<page>.png` shows the homepage, lists, search and 404 page.
- Each `.png` has an `.aria.txt` beside it with the page's text and structure.
- `server.log` is the output of `make serve`.

Drive the page as a reader would: follow links, type in the search box, press the buttons. Don't replace that with a check of the source files. If a check fails, find out why before you change the check.

## Cleanup

`verify.py` stops the server it started and deletes its temporary folder, even when a check fails. The evidence stays. If you interrupt it with `kill -9`, find what holds port 1314 and stop only that process.
