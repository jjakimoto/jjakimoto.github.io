# The only place the Hugo version is set. CI uses these same commands.
HUGO_VERSION := 0.172.1
HTMLTEST_VERSION := v0.17.0

HUGO := uvx --from hugo==$(HUGO_VERSION) hugo

.PHONY: serve build check new-post

serve: ## Preview at http://localhost:1313, including drafts
	$(HUGO) server --buildDrafts --navigateToChanged --renderToMemory

build: ## Production build into public/; fails on warnings
	$(HUGO) --minify --panicOnWarning

check: ## Check internal links and images in a fresh production build
	@out=$$(mktemp -d) && \
	$(HUGO) --panicOnWarning --baseURL / --destination "$$out" && \
	go run github.com/wjdp/htmltest@$(HTMLTEST_VERSION) --conf .htmltest.yml "$$out"

new-post: ## Create a draft: make new-post TITLE="My Title"
	@slug=$$(printf '%s' "$$TITLE" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$$//'); \
	if [ -z "$$slug" ]; then echo 'Usage: make new-post TITLE="My Title"' >&2; exit 1; fi; \
	HUGO_POST_TITLE="$$TITLE" $(HUGO) new content "posts/$$slug/index.md"
