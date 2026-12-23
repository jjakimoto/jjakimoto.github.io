# Publish the site

The author sets `draft: false` and publishes. Only finished posts go live.

## Sub-features

- `clean` builds with no warnings and no broken internal links.
- `private` keeps drafts and `archives/articles/` out of the site.
- `public` puts a finished post on the homepage and in RSS, search and the sitemap.
- `guard` stops the build when a post has equations but no `math: true`.

## How to get to it (user POV)

- Run `make build` and `make check`.
- Run `make publish`, or on GitHub open Actions, choose Site, then Run workflow.

## Driving it with verify.py

Preconditions: none. This feature doesn't use the preview.

- **Clean.** Runs `make build` and `make check`. Both succeed.
- **Private.** No page, feed or index in `public/` mentions a draft or an archived article.
- **Public.** Sets the verification post to `draft: false` and builds. The post is in `index.html`, `index.xml`, `index.json` and `sitemap.xml`.
- **Guard.** Removes `math: true` from the post and builds. The build fails.

## Gotchas

- This doesn't run the GitHub workflow. After publishing, open the live site and look.
- Links to other websites aren't checked.
