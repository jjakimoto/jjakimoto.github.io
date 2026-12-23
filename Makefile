# The only place the Hugo version is set. CI uses these same commands.
HUGO_VERSION := 0.172.1
HTMLTEST_VERSION := v0.17.0

PORT := 1313

HUGO := uvx --from hugo==$(HUGO_VERSION) hugo

.PHONY: serve build check verify new-post publish

serve: ## Preview at http://localhost:$(PORT), including drafts
	$(HUGO) server --port $(PORT) --buildDrafts --navigateToChanged --renderToMemory

build: ## Production build into public/; fails on warnings
	$(HUGO) --minify --panicOnWarning

check: ## Check internal links and images in a fresh production build
	@out=$$(mktemp -d) && \
	$(HUGO) --panicOnWarning --baseURL / --destination "$$out" && \
	go run github.com/wjdp/htmltest@$(HTMLTEST_VERSION) --conf .htmltest.yml "$$out"

verify: ## Test the site in a real browser; evidence goes to .verify/
	uv run .llms/skills/verify-data-rounder/verify.py

new-post: ## Create a draft: make new-post TITLE="My Title"
	@slug=$$(printf '%s' "$$TITLE" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$$//'); \
	if [ -z "$$slug" ]; then echo 'Usage: make new-post TITLE="My Title"' >&2; exit 1; fi; \
	HUGO_POST_TITLE="$$TITLE" $(HUGO) new content "posts/$$slug/index.md"

publish: ## Put everything committed on master live
	git commit --allow-empty --only -m "Publish the site"
	git push origin master
