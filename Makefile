# Build all shortcuts in src/ into signed .shortcut files.
# Requires: cherri (https://cherrilang.org/) on PATH.
# On non-macOS, signing is done via RoutineHub HubSign (--hubsign).
# Output .shortcut files are written next to each source file.
# --debug also writes a .plist next to each source, used by CI to
# verify that the compiled shortcut actually contains actions.
# HubSign occasionally returns a transient error, so each shortcut
# is retried up to 5 times before giving up.

SOURCES := $(wildcard src/*.cherri)

.PHONY: build
build:
	@for f in $(SOURCES); do \
		echo "== $$f"; \
		ok=0; \
		for i in 1 2 3 4 5; do \
			if cherri "$$f" --hubsign --debug; then ok=1; break; fi; \
			echo "retry $$i: $$f"; \
			sleep 5; \
		done; \
		[ $$ok = 1 ] || exit 1; \
	done
