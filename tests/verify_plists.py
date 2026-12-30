#!/usr/bin/env python3
"""Verify the contents of the compiled shortcut plists in src/.

Cherri has no test runner, so this checks the compiled output instead:
every plist must contain at least one action, contain the strings that
identify what the shortcut is supposed to do (bundle IDs, URLs, file
names), and contain no placeholders or magic-link-shaped URLs.

Run by `make build` after all shortcuts are compiled. When adding a
new shortcut, add its plist name and a few identifying strings below.
"""

import plistlib
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"

# Strings that must appear in each compiled plist. Pick things whose
# disappearance would mean the shortcut silently lost a feature.
EXPECTED = {
    "Camera.plist": ["com.apple.camera"],
    "Development.plist": ["com.github.stormbreaker.prod", "dk.simonbs.Scriptable"],
    "Emergency Standby.plist": ["SetSilentModeAction"],
    "Food&health.plist": ["jp.co.medley.clinics"],
    "HTML Source Copy.plist": ["outerHTML"],
    "Home Arrival.plist": ["帰宅"],
    "Home control.plist": ["ha-url.txt", "tv-url.txt"],
    "Leave Check.plist": ["出発チェック"],
    "Mobility.plist": ["jp.hellocycling.HELLOCYCLING"],
    "Pay.plist": ["jp.co.rakuten.pay.shopper", "com.apple.Passbook", "jp.co.rakuten-bank.sapp.rbapp", "jp.co.netbk.netbanking", "com.donki.majica"],
    "Photo&Video.plist": ["com.apple.mobileslideshow", "com.headset.Shokz", "com.niksoftware.snapseedforipad", "com.canva.canvaeditor"],
    "SNS.plist": ["com.burbn.instagram", "jp.co.rakuten.ROOM", "com.tinyspeck.chatlyio", "com.viber"],
    "Self-Dev.plist": [
        "com.google.tasks",
        "https://github.com/freddiefujiwara/shortcuts/releases/tag/latest",
    ],
    "Presence Location Once Owner.plist": [
        "presence-owner-url.txt", "presence-owner-device-token.txt",
        "Presence-Location:", "trip_check", "trip_submit", "capturedAt",
        "is.workflow.actions.getcurrentlocation",
    ],
    "Silent On.plist": ["SetSilentModeAction"],
    "iMessage to Gmail.plist": ["imessage-token.txt", "imessage-exclude.txt"],
}

SINGLE_ACTIONS = {"Camera.plist"}

# Strings that must appear an exact number of times.
EXACT_COUNTS = {
    "iMessage to Gmail.plist": {"imessage_ingest": 1},
    "Presence Location Once Owner.plist": {"trip_check": 1, "trip_submit": 1},
}

# Strings that must not appear (removed features staying removed).
ABSENT = {
    "Photo&Video.plist": ["Picnic"],
}

# Patterns that must never appear in any compiled shortcut: template
# placeholders and magic-link-shaped URLs. Real tokens and magic links
# live in files on the device, never in this public repository.
FORBIDDEN = [
    r"<TOKEN>",
    r"<EXEC_URL>",
    r"<[A-Z][A-Z_]*>",
    r"enter-[0-9a-f]{16,}",
    r"freddiefujiwara\.com/[a-z][a-z-]*/[A-Za-z0-9_-]{16,}",
    r"[?&]token=[A-Za-z0-9_-]{8,}",
]


def main() -> int:
    failures = []
    plists = sorted(SRC.glob("*.plist"))
    if not plists:
        print("verify_plists: no .plist files in src/ (build first)", file=sys.stderr)
        return 1

    seen = set()
    for path in plists:
        seen.add(path.name)
        raw = path.read_bytes()
        try:
            actions = plistlib.loads(raw).get("WFWorkflowActions", [])
        except Exception as exc:  # noqa: BLE001 - report any parse failure
            failures.append(f"{path.name}: cannot parse plist ({exc})")
            continue
        if len(actions) < 1:
            failures.append(f"{path.name}: contains no actions")
        if path.name in SINGLE_ACTIONS and (len(actions) != 1 or actions[0].get("WFWorkflowActionIdentifier") != "is.workflow.actions.openapp"):
            failures.append(f"{path.name}: expected exactly one Open App action")
        if path.name == "SNS.plist":
            viber = [a for a in actions if a.get("WFWorkflowActionParameters", {}).get("WFAppIdentifier") == "com.viber"]
            if viber != [{"WFWorkflowActionIdentifier": "is.workflow.actions.openapp", "WFWorkflowActionParameters": {"WFAppIdentifier": "com.viber", "WFSelectedApp": {"BundleIdentifier": "com.viber"}}}]:
                failures.append("SNS.plist: expected native Viber Open App action")
        text = raw.decode("utf-8", errors="ignore")
        for needle in EXPECTED.get(path.name, []):
            if needle not in text:
                failures.append(f"{path.name}: missing expected string {needle!r}")
        for needle, count in EXACT_COUNTS.get(path.name, {}).items():
            found = text.count(needle)
            if found != count:
                failures.append(
                    f"{path.name}: expected {needle!r} exactly {count} time(s), found {found}"
                )
        for needle in ABSENT.get(path.name, []):
            if needle in text:
                failures.append(f"{path.name}: contains removed string {needle!r}")
        for pattern in FORBIDDEN:
            if re.search(pattern, text):
                failures.append(f"{path.name}: matches forbidden pattern {pattern!r}")

    for name in EXPECTED:
        if name not in seen:
            failures.append(f"{name}: expected plist was not generated")
    for name in sorted(seen - EXPECTED.keys()):
        failures.append(f"{name}: no expectations defined in tests/verify_plists.py")

    if failures:
        print("verify_plists: FAILED", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1
    print(f"verify_plists: OK ({len(plists)} shortcuts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
