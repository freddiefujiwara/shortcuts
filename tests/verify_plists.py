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
    "Development.plist": ["io.tailscale.ipn.ios", "com.github.stormbreaker.prod", "dk.simonbs.Scriptable"],
    "Emergency Standby.plist": ["SetSilentModeAction"],
    "Food&health.plist": ["jp.co.medley.clinics"],
    "HTML Source Copy.plist": ["outerHTML"],
    "Home Arrival.plist": ["帰宅"],
    "Home control.plist": ["ha-url.txt", "tv-url.txt"],
    "Leave Check.plist": ["出発チェック"],
    "Mobility.plist": ["jp.hellocycling.HELLOCYCLING"],
    "Pay.plist": ["jp.co.rakuten.pay.shopper", "com.donki.majica"],
    "Photo&Video.plist": ["com.apple.mobileslideshow", "com.headset.Shokz", "com.niksoftware.snapseedforipad", "com.canva.canvaeditor"],
    "SNS.plist": ["com.burbn.instagram", "jp.co.rakuten.ROOM", "com.tinyspeck.chatlyio"],
    "Self-Dev.plist": [
        "com.google.tasks",
        "https://github.com/freddiefujiwara/shortcuts/releases/tag/latest",
    ],
    "Presence Test Control.plist": [
        "presence-test-url.txt", "presence-test-device-token.txt",
        "trip_start", "trip_stop", "Presence Test Reply",
    ],
    "Presence Test Reply.plist": [
        "presence-test-url.txt", "presence-test-device-token.txt",
        "Presence-Test:", "trip_check", "trip_submit", "capturedAt",
    ],
    "Presence Location Once Owner.plist": [
        "presence-owner-url.txt", "presence-owner-device-token.txt",
        "Presence-Location:", "trip_check", "trip_submit", "capturedAt",
        "is.workflow.actions.getcurrentlocation",
        "Presence起動エラー", "依頼が有効ではないため止めました",
    ],
    "Presence Owner Start v2.plist": [
        "presence-owner-url.txt", "presence-owner-device-token.txt",
        "trip_start",
    ],
    "Silent On.plist": ["SetSilentModeAction"],
    "iMessage to Gmail.plist": ["imessage-token.txt", "imessage-exclude.txt"],
}

# Strings that must appear an exact number of times.
EXACT_COUNTS = {
    "iMessage to Gmail.plist": {"imessage_ingest": 1},
    "Presence Test Reply.plist": {"trip_check": 1, "trip_submit": 1},
    "Presence Location Once Owner.plist": {"trip_check": 2, "trip_submit": 1},
    "Presence Owner Start v2.plist": {"trip_start": 1},
}

# Strings that must not appear (removed features staying removed).
ABSENT = {
    "Photo&Video.plist": ["Picnic"],
    "Presence Test Reply.plist": ["trip_start", "trip_stop", "is.workflow.actions.location", "is.workflow.actions.sendemail"],
    "Presence Location Once Owner.plist": ["trip_start", "trip_stop", "is.workflow.actions.sendemail"],
    "Presence Owner Start v2.plist": [
        "trip_check", "trip_submit",
        "is.workflow.actions.getcurrentlocation",
        "is.workflow.actions.properties.locations",
    ],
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


def verify_trip_reply(actions, failures):
    """Inspect the generated Shortcut, not merely the Cherri source."""
    params = lambda a: a.get("WFWorkflowActionParameters", {})
    ident = lambda a: a["WFWorkflowActionIdentifier"]
    request_indices = [i for i, a in enumerate(actions) if ident(a).endswith(".downloadurl")]
    if len(request_indices) != 2:
        failures.append("Presence Test Reply: expected only check and submit HTTP actions")
        return
    first, second = request_indices
    http = [params(actions[i]) for i in request_indices]
    def fields(p):
        return {f["WFKey"]["Value"]["string"]: f for f in p["WFJSONValues"]["Value"]["WFDictionaryFieldValueItems"]}
    check, submit = map(fields, http)
    if any(p.get("WFHTTPMethod") != "POST" or p.get("WFHTTPBodyType") != "JSON" for p in http):
        failures.append("Presence Test Reply: expected JSON POST for both requests")
    if [d["action"]["WFValue"]["Value"]["string"] for d in (check, submit)] != ["trip_check", "trip_submit"]:
        failures.append("Presence Test Reply: check must come before submit")
    if any(submit[k].get("WFItemType") != 3 or submit[k]["WFValue"]["Value"]["string"] != "0" for k in ("latitude", "longitude")):
        failures.append("Presence Test Reply: only fixed numeric test coordinates are allowed")
    guard = [params(a) for a in actions[first + 1:second]
             if ident(a).endswith(".conditional") and params(a).get("WFControlFlowMode") == 0]
    if not guard or guard[0].get("WFCondition") != 5 or guard[0].get("WFNumberValue") != 1 or not any(
        ident(a).endswith(".exit") for a in actions[first + 1:second]
    ):
        failures.append("Presence Test Reply: missing pending guard before submit")
    patterns = [params(a)["WFMatchTextPattern"] for a in actions[:first] if ident(a).endswith(".text.match")]
    subject = "Presence-Test: 01234567-89ab-cdef-0123-456789abcdef"
    url = "https://script.google.com/macros/s/EXAMPLE/exec"
    if len(patterns) != 2 or not re.fullmatch(patterns[0], subject) or not re.fullmatch(patterns[1], url) or any(
        re.fullmatch(patterns[0], bad) for bad in (subject + "\n", "Re: " + subject, subject + " extra")
    ) or any(re.fullmatch(patterns[1], bad) for bad in (url + "?token=x", url.replace("google.com", "example.com"), url + "\n")):
        failures.append("Presence Test Reply: invalid subject or trusted-endpoint validation")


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
        if path.name == "Presence Test Reply.plist":
            try:
                verify_trip_reply(actions, failures)
            except (KeyError, TypeError, IndexError, re.error):
                failures.append(f"{path.name}: unexpected action structure")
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
