# Build all shortcuts in src/ into signed .shortcut files.
# Requires: cherri (https://cherrilang.org/) on PATH.
# On non-macOS, signing is done via RoutineHub HubSign (--hubsign).
# Output .shortcut files are written next to each source file.
# --debug also writes a .plist next to each source. After building,
# tests/verify_plists.py checks those plists for the expected contents
# (bundle IDs, URLs, file names) and for placeholders or magic links
# that must never enter this public repository. Before building, the
# iMessage filter definition (tests/imessage_filter.json) is checked
# against the generated condition in src/imessage-to-gmail.cherri and
# its classification rule is unit-tested.
#
# HubSign occasionally times out or returns a transient error, and
# signing all shortcuts on every build makes one flaky response fail
# the whole build. Signed outputs are therefore cached in
# $(CACHE_DIR), keyed by the Cherri version and the source content:
# unchanged shortcuts reuse the cached signed file and only changed
# ones go through HubSign. CI persists $(CACHE_DIR) with
# actions/cache. Signing itself is retried up to 5 times with
# doubling waits (5s, 10s, 20s, 40s).
#
# `make verify` compiles every shortcut unsigned and runs the same
# checks without signing. Pull requests run `make verify` so a flaky
# HubSign response cannot fail a PR; signing happens only in
# `make build`, which runs on main after merge.

SOURCES := $(wildcard src/*.cherri)
CACHE_DIR := .signed-cache

.PHONY: verify
verify:
	@rm -f src/*_processed.cherri src/*_unsigned.shortcut
	@python3 tests/gen_imessage_filter.py --check
	@python3 tests/test_imessage_filter.py
	@for f in $(SOURCES); do \
		echo "== $$f"; \
		rm -f src/*_unsigned.shortcut; \
		cherri "$$f" --skip-sign --debug >/dev/null || exit 1; \
		rm -f src/*_unsigned.shortcut; \
	done
	@python3 tests/verify_plists.py

.PHONY: build
build:
	@rm -f src/*_processed.cherri src/*_unsigned.shortcut
	@python3 tests/gen_imessage_filter.py --check
	@python3 tests/test_imessage_filter.py
	@mkdir -p $(CACHE_DIR)
	@for f in $(SOURCES); do \
		echo "== $$f"; \
		hash=$$( (cherri --version; cat "$$f") | sha256sum | cut -d' ' -f1 ); \
		cached="$(CACHE_DIR)/$$hash.shortcut"; \
		rm -f src/*_unsigned.shortcut; \
		cherri "$$f" --skip-sign --debug >/dev/null || exit 1; \
		unsigned=$$(ls src/*_unsigned.shortcut); \
		signed=$${unsigned%_unsigned.shortcut}.shortcut; \
		if [ -f "$$cached" ] && [ "$$(head -c 4 "$$cached")" = "AEA1" ]; then \
			echo "cache hit: $$f"; \
			cp "$$cached" "$$signed"; \
		else \
			ok=0; delay=5; \
			for i in 1 2 3 4 5; do \
				if cherri "$$f" --hubsign --debug; then ok=1; break; fi; \
				echo "retry $$i: $$f"; \
				sleep $$delay; delay=$$((delay * 2)); \
			done; \
			[ $$ok = 1 ] || exit 1; \
			cp "$$signed" "$$cached"; \
		fi; \
		rm -f "$$unsigned"; \
	done
	@python3 tests/verify_plists.py
