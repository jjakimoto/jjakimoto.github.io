# Data Rounder

The source of <https://jjakimoto.github.io/>, a blog about AI and machine learning, software engineering, and quantitative finance. It is built with [Hugo](https://gohugo.io/) and [PaperMod](https://github.com/adityatelange/hugo-PaperMod), and GitHub Actions publishes it.

## Setup

Install [uv](https://docs.astral.sh/uv/), [Go](https://go.dev/) and `make`. On macOS:

```bash
brew install uv go
```

You don't need to install Hugo: the first command you run downloads the version pinned in the `Makefile`. Go downloads the theme version pinned in `go.mod`.

`make verify` also needs a browser, installed once with `uvx playwright@1.66.0 install chromium`.

## Commands

| Command | What it does |
|---|---|
| `make serve` | Preview at <http://localhost:1313>, including drafts |
| `make build` | Production build into `public/`; fails on warnings |
| `make check` | Check internal links and images, without drafts |
| `make verify` | Test the site in a real browser; evidence goes to `.verify/` |
| `make new-post TITLE="My Title"` | Create a draft in `content/posts/my-title/` |

## From idea to published post

1. Run `make new-post TITLE="My Title"`, then `make serve`.
2. Write in `content/posts/my-title/index.md`. Fill in `summary`, `categories` and `tags`, and delete the headings you don't need.
3. Put figures, and any script that makes them, in the same folder.
4. Review it at <http://localhost:1313>. The port never changes.
5. When it's ready, set `draft: false`, run `make verify`, and push to `master`. A push doesn't publish.
6. To publish, open **Actions → Site → Run workflow** on GitHub.

Before the first publish, open **Settings → Pages** on GitHub and set **Source** to **GitHub Actions**. You only do this once.

## Writing

**Math.** Set `math: true` in the front matter. Write inline math as `\( x^2 \)` and display math as `$$ x^2 $$`. A single `$` is an ordinary dollar sign. Invalid LaTeX stops the build.

**Figures.** Always describe the figure in `alt`:

```text
{{< figure src="loss.svg" alt="What the figure shows" caption="What to take from it" >}}
```

**Scripts.** List a script's dependencies [inside the script](https://docs.astral.sh/uv/guides/scripts/#declaring-script-dependencies), so `uv run plot.py` works on its own. See `content/posts/understanding-gradient-descent/plot.py`.

## Updating versions

- **Hugo:** change `HUGO_VERSION` in the `Makefile`. Math pages use a copy of the KaTeX 0.18.4 stylesheet in `static/katex/`; if the new Hugo version embeds a different KaTeX, replace that folder too.
- **PaperMod:** run `uvx --from hugo==<HUGO_VERSION> hugo mod get github.com/adityatelange/hugo-PaperMod@<commit>`.

Run `make verify` and look at the site after either change.

## Old articles

`archives/articles/` keeps the articles from the 2016–2018 version of this blog. They aren't part of the site.
