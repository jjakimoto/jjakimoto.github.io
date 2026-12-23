# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.66.0"]
# ///
"""Verify Data Rounder in a real browser.

uv run verify.py                    run every feature
uv run verify.py read find publish  run only the ones named
uv run verify.py doctor             check the author's preview on port 1313
"""

import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import Error as BrowserError
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]
EVIDENCE = REPO / ".verify"
PREVIEW = "http://localhost:1313"
PORT = int(os.environ.get("VERIFY_PORT", 1314))
SITE = f"http://localhost:{PORT}"

TITLE = 'Verification Post: "A+B" & More'
SLUG = "verification-post-a-b-more"
SUMMARY = "A summary only the verification post has."
BODY = r"""
## First Section

Inline math \(\eta > 0\), and a price of $5 that must stay a price of $5.

$$
\begin{aligned}
f(w) &= \frac{1}{2} \sum_{i=1}^{d} \lambda_i w_i^2 \\
     &= \frac{1}{2} \begin{bmatrix} w_1 & w_2 \end{bmatrix} \begin{bmatrix} \lambda_1 & 0 \\ 0 & \lambda_2 \end{bmatrix} \begin{bmatrix} w_1 \\ w_2 \end{bmatrix}
\end{aligned}
$$

```python
def verification(value): return "a line long enough to scroll sideways on a phone and on a desktop as well", value
```

## Second Section

{{< figure src="figure.svg" alt="A blue square" caption="A verification caption" >}}
"""
FIGURE = '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="200"><rect width="600" height="200" fill="#257de0"/></svg>'

results = []


def check(name, passed, detail=""):
    line = f"{'PASS' if passed else 'FAIL'}  {name}" + (f"  [{detail}]" if detail and not passed else "")
    results.append((passed, line))
    print(line, flush=True)


def fetch(url):
    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with direct.open(url, timeout=5) as response:
        return response.read().decode()


def doctor(url):
    """Is this instance up, ours, and built with the pinned Hugo version?"""
    pinned = re.search(r"HUGO_VERSION := (\S+)", (REPO / "Makefile").read_text())[1]
    try:
        home = fetch(url)
    except OSError as error:
        check(f"doctor: {url} is up", False, str(error))
        return False
    healthy = "<title>Data Rounder</title>" in home and f"Hugo {pinned}" in home
    check(f"doctor: {url} is Data Rounder on Hugo {pinned}", healthy)
    return healthy


def make(copy, *args):
    return subprocess.run(["make", *args], cwd=copy, capture_output=True, text=True)


def copy_repo(copy):
    """Copy tracked and new files, so uncommitted work is verified too."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=REPO, capture_output=True, text=True, check=True,
    ).stdout
    for name in filter(None, listed.split("\0")):
        if (REPO / name).is_file():
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / name, copy / name)


def serve(copy):
    """Start the preview and wait until it shows the verification post."""
    log = (EVIDENCE / "server.log").open("w")
    server = subprocess.Popen(
        ["make", "serve", f"PORT={PORT}"], cwd=copy, stdout=log, stderr=log, start_new_session=True
    )
    for _ in range(120):
        if server.poll() is not None:
            break
        try:
            if SUMMARY in fetch(SITE):
                return server
        except OSError:
            pass
        time.sleep(0.5)
    stop(server)
    sys.exit(f"The preview didn't start. Is port {PORT} in use? See {log.name}")


def stop(server):
    if server.poll() is None:
        os.killpg(server.pid, signal.SIGTERM)
        server.wait(timeout=20)


def write_post(copy):
    result = make(copy, "new-post", f"TITLE={TITLE}")
    post = copy / "content/posts" / SLUG / "index.md"
    check("write: make new-post creates the post", post.is_file(), result.stderr[-300:])
    front = post.read_text().split("---")[1]
    check("write: it starts as a draft with the exact title",
          "draft: true" in front and 'title: "Verification Post: \\"A+B\\" & More"' in front, front)
    for old, new in {
        'summary: ""': f'summary: "{SUMMARY}"',
        "categories: []": "categories: [software-engineering]",
        "tags: []": "tags: [Verification]",
        "math: false": "math: true",
    }.items():
        front = front.replace(old, new)
    post.write_text(f"---{front}---\n{BODY}")
    post.with_name("figure.svg").write_text(FIGURE)
    check("write: a missing title is refused", make(copy, "new-post").returncode != 0)
    return post


def open_page(context, url):
    page = context.new_page()
    page.set_default_timeout(10_000)
    problems = []
    page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
    page.on("requestfailed", lambda r: problems.append(f"failed {r.url}"))
    page.on("response", lambda r: problems.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.goto(url, wait_until="networkidle")
    page.evaluate("document.querySelectorAll('img').forEach(i => i.loading = 'eager')")
    page.wait_for_load_state("networkidle")
    broken = page.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src)")
    overflow = page.evaluate("document.documentElement.scrollWidth - innerWidth")
    return page, problems + [f"broken image {src}" for src in broken] + ([f"{overflow}px too wide"] if overflow > 0 else [])


def capture(page, name):
    page.screenshot(path=EVIDENCE / f"{name}.png", full_page=True)
    (EVIDENCE / f"{name}.aria.txt").write_text(page.locator("body").aria_snapshot())


def read_posts(browser, copy):
    posts = sorted(p.parent.name for p in (copy / "content/posts").glob("*/index.md"))
    for width, height in ((390, 844), (1280, 900)):
        for theme in ("light", "dark"):
            context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=theme)
            for slug in posts:
                page, problems = open_page(context, f"{SITE}/posts/{slug}/")
                shown = page.evaluate("document.documentElement.dataset.theme")
                check(f"read: {slug} at {width}px in {theme}", not problems and shown == theme, str(problems or shown))
                capture(page, f"read-{slug}-{width}-{theme}")
                page.close()
            context.close()

    context = browser.new_context(viewport={"width": 1280, "height": 900}, permissions=["clipboard-read", "clipboard-write"])
    page, _ = open_page(context, f"{SITE}/posts/{SLUG}/")
    check("read: math is typeset", page.locator(".katex").count() == 2
          and page.evaluate("[...document.fonts].some(f => f.family.includes('KaTeX') && f.status === 'loaded')"))
    check("read: dollar amounts stay text", "a price of $5 that must stay a price of $5" in page.locator(".post-content").first.inner_text())
    check("read: code is highlighted", page.evaluate(
        "new Set([...document.querySelectorAll('.highlight code span')].map(e => getComputedStyle(e).color)).size") > 2)
    code = page.locator(".highlight").first
    code.hover()
    code.get_by_role("button").click()
    check("read: the copy button copies the code", page.evaluate("navigator.clipboard.readText()").startswith("def verification"))
    check("read: the figure has its caption and alt text",
          page.get_by_alt_text("A blue square").is_visible() and page.get_by_text("A verification caption").is_visible())
    page.locator("details.toc summary").click()
    page.locator("details.toc").get_by_role("link", name="Second Section").click()
    check("read: the table of contents jumps to a section", page.url.endswith("#second-section"))
    cite = page.locator(".cite").inner_text()
    check("read: the citation names the post", f"/posts/{SLUG}/" in cite and "\\&" in cite, cite)
    page.locator("#theme-toggle").click()
    page.reload()
    check("read: the chosen theme survives a reload", page.evaluate("document.documentElement.dataset.theme") == "dark")
    context.close()


def find_posts(browser, _copy):
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page, problems = open_page(context, SITE)
    check("find: the homepage lists the post with its summary",
          not problems and page.get_by_text(TITLE).is_visible() and page.get_by_text(SUMMARY).is_visible(), str(problems))
    capture(page, "find-home")
    menu = page.locator("#menu")
    post_link = page.get_by_role("link", name=f"post link to {TITLE}")
    tag_link = page.locator("main").get_by_role("link", name="Verification")
    disclaimer = page.locator("main").get_by_text("This is a personal blog.")
    for name, expected in (("Posts", post_link), ("Archive", post_link), ("Tags", tag_link), ("About", disclaimer)):
        menu.get_by_role("link", name=name).click()
        check(f"find: {name} in the menu shows what it should", expected.first.is_visible())
        capture(page, f"find-{name.lower()}")
    page.goto(f"{SITE}/tags/verification/")
    check("find: the tag page lists the post", post_link.is_visible())
    page.goto(f"{SITE}/categories/software-engineering/")
    check("find: the category page lists the post", post_link.is_visible())
    page.goto(SITE)
    menu.get_by_role("link", name="Search").click()
    page.locator("#searchInput:enabled").press_sequentially("sideways on a phone")
    result = page.locator("#searchResults a").first
    result.wait_for()
    capture(page, "find-search")
    result.click()
    check("find: search finds text inside the post and opens it", page.url == f"{SITE}/posts/{SLUG}/", page.url)
    missing = page.goto(f"{SITE}/no-such-page/")
    check("find: an unknown address shows the 404 page", missing.status == 404 and page.get_by_text("404").is_visible())
    capture(page, "find-404")
    context.close()


def publish_site(_browser, copy):
    post = copy / "content/posts" / SLUG / "index.md"
    drafts = [p.parent.name for p in (copy / "content/posts").glob("*/index.md") if re.search(r"^draft: true", p.read_text(), re.M)]
    old = [p.name for p in (copy / "archives/articles").iterdir() if p.is_dir()]

    def built():
        return "\n".join(str(p.relative_to(copy)) + p.read_text(errors="ignore")
                         for p in (copy / "public").rglob("*") if p.suffix in {".html", ".xml", ".json"}).lower()

    result = make(copy, "build")
    check("publish: the production build has no warnings", result.returncode == 0, result.stderr[-300:])
    site = built()
    leaked = [slug for slug in drafts if slug in site]
    check(f"publish: none of the {len(drafts)} drafts are published", not leaked, str(leaked))
    leaked = [slug for slug in old if f"/{slug.lower()}/" in site]
    check(f"publish: none of the {len(old)} archived articles are published", not leaked, str(leaked))
    result = make(copy, "check")
    check("publish: internal links and images resolve", result.returncode == 0, result.stdout[-500:])

    draft = post.read_text()
    post.write_text(draft.replace("draft: true", "draft: false"))
    make(copy, "build")
    for name in ("index.html", "index.xml", "index.json", "sitemap.xml"):
        check(f"publish: a finished post appears in {name}", SLUG in (copy / "public" / name).read_text())
    post.write_text(draft.replace("draft: true", "draft: false").replace("math: true", "math: false"))
    check("publish: equations without 'math: true' stop the build", make(copy, "build").returncode != 0)
    post.write_text(draft)


FEATURES = {"read": read_posts, "find": find_posts, "publish": publish_site}


def main():
    names = sys.argv[1:] or list(FEATURES)
    if names == ["doctor"]:
        sys.exit(not doctor(PREVIEW))
    if unknown := set(names) - set(FEATURES):
        sys.exit(f"Unknown feature {', '.join(unknown)}. Choose from: {', '.join(FEATURES)}, doctor")

    EVIDENCE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="verify-data-rounder-") as scratch, sync_playwright() as playwright:
        copy = Path(scratch)
        copy_repo(copy)
        write_post(copy)
        server = serve(copy)
        try:
            if doctor(SITE):
                browser = playwright.chromium.launch(args=["--no-proxy-server"])
                for name in names:
                    try:
                        FEATURES[name](browser, copy)
                    except BrowserError as error:
                        check(f"{name}: every step could be done", False, str(error).splitlines()[0])
                browser.close()
        finally:
            stop(server)

    failed = sum(not passed for passed, _ in results)
    summary = f"{len(results) - failed} passed, {failed} failed"
    (EVIDENCE / "report.txt").write_text("\n".join([*(line for _, line in results), summary, ""]))
    print(f"\n{summary}. Evidence: {EVIDENCE}")
    sys.exit(failed > 0)


if __name__ == "__main__":
    main()
