# Read a post

A reader opens an article on a phone or desktop, in light or dark mode.

## Sub-features

- `layout` fits the screen, with every image loaded and no browser errors.
- `math` is typeset, and dollar amounts stay text.
- `code` is highlighted and can be copied.
- `figure` has a caption and alt text.
- `contents` jumps to a section.
- `cite` gives a BibTeX entry.
- `theme` follows the system and remembers the reader's choice.

## How to get to it (user POV)

- Open `/posts/<slug>/`, or choose a post in any list.

## Driving it with verify.py

Preconditions: the verification post is in the preview.

- **Layout.** Opens every post, real ones included, at 390 and 1280 px in light and dark. No page scrolls sideways, no request fails and no image is broken.
- **Math.** The post's two equations are typeset with the KaTeX fonts, and `$5` is still `$5`.
- **Code.** Presses the copy button. The clipboard holds the code.
- **Figure.** The caption is visible and the image is found by its alt text.
- **Contents.** Opens "Table of Contents" and chooses "Second Section". The address ends in `#second-section`.
- **Cite.** The entry has the post's address, and `&` is written as `\&`.
- **Theme.** Presses the theme button and reloads. The page is still dark.

## Gotchas

- Equations need `math: true`. Without it the build stops, and so does the preview.
- Wide equations and long code scroll inside their own box. Only the page itself must not scroll sideways.
- The citation shows `localhost` in the preview and the real address in the published site.
