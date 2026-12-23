# Find a post

A reader finds an article from the homepage, the menu, a tag, a category or search.

## Sub-features

- `home` lists posts with their summaries.
- `menu` leads to Posts, Archive, Search, Tags and About.
- `terms` lists the posts in a tag or category.
- `search` finds words inside a post.
- `missing` shows the 404 page for an unknown address.

## How to get to it (user POV)

- Open the homepage and use the list or the menu.
- Open `/categories/<name>/`. The menu has no link to categories.

## Driving it with verify.py

Preconditions: the verification post is in the preview.

- **Home.** The post's title and summary are visible.
- **Menu.** Chooses each menu entry. Posts and Archive link to the post, Tags lists "Verification", and About says this is a personal blog.
- **Terms.** The tag and category pages link to the post.
- **Search.** Types a phrase that appears only in the post's code, then chooses the result. The post opens.
- **Missing.** Opens `/no-such-page/`. The status is 404 and the page says so.

## Gotchas

- Look for a post by its link, `post link to <title>`. The Archive page shows straight quotes in a title as curly ones, so its text doesn't match.
- The search box is disabled until its index has loaded.
