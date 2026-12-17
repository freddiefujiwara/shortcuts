#!/usr/bin/env python3
"""Generate the iMessage filter condition from its shared definition.

tests/imessage_filter.json is the single source of truth for which
incoming messages "iMessage to Gmail" forwards: the sender contains
``senderContains``, or the body contains any of ``bodyContains`` --
unless the sender appears in the on-device exclude file named by
``senderExcludesFile``. That file lives only on the phone (like the
token file), so excluded numbers never enter this public repository.
The decision itself still runs on the device (non-matching message
bodies never leave the phone); only the definition lives here, so
tests/test_imessage_filter.py can test the same definition.

Usage:
    python3 tests/gen_imessage_filter.py           # rewrite the source
    python3 tests/gen_imessage_filter.py --check   # fail if out of date

The generated region in src/imessage-to-gmail.cherri is delimited by
BEGIN/END GENERATED IMESSAGE FILTER marker comments. Edit the JSON,
then run this script; do not edit the generated line by hand.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFINITION = ROOT / "tests" / "imessage_filter.json"
SOURCE = ROOT / "src" / "imessage-to-gmail.cherri"
BEGIN = "// BEGIN GENERATED IMESSAGE FILTER"
END = "// END GENERATED IMESSAGE FILTER"


def condition(definition: dict) -> list[str]:
    parts = [f'@sender contains "{definition["senderContains"]}"']
    parts += [f'@body contains "{word}"' for word in definition["bodyContains"]]
    return [
        f'@excludeFile = getFile("{definition["senderExcludesFile"]}")',
        '@excludes = "{@excludeFile}"',
        "if @excludes contains @sender {",
        "    stop()",
        "}",
        "if " + " || ".join(parts) + " {",
    ]


def render(source: str, definition: dict) -> str:
    lines = source.splitlines()
    try:
        begin = next(i for i, line in enumerate(lines) if BEGIN in line)
        end = next(i for i, line in enumerate(lines) if END in line)
    except StopIteration:
        raise SystemExit(
            "gen_imessage_filter: GENERATED markers not found in "
            "src/imessage-to-gmail.cherri"
        )
    if end <= begin:
        raise SystemExit("gen_imessage_filter: END marker before BEGIN marker")
    lines[begin + 1 : end] = condition(definition)
    return "\n".join(lines) + "\n"


def main() -> int:
    check = "--check" in sys.argv[1:]
    definition = json.loads(DEFINITION.read_text(encoding="utf-8"))
    current = SOURCE.read_text(encoding="utf-8")
    generated = render(current, definition)
    if check:
        if generated != current:
            print(
                "gen_imessage_filter: src/imessage-to-gmail.cherri is out of "
                "date with tests/imessage_filter.json; run "
                "python3 tests/gen_imessage_filter.py",
                file=sys.stderr,
            )
            return 1
        print("gen_imessage_filter: OK (source matches definition)")
        return 0
    if generated != current:
        SOURCE.write_text(generated, encoding="utf-8")
        print("gen_imessage_filter: updated src/imessage-to-gmail.cherri")
    else:
        print("gen_imessage_filter: already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
