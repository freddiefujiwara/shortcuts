#!/usr/bin/env python3
"""Test the iMessage filter definition in tests/imessage_filter.json.

The shortcut itself decides on the device, so this mirrors that one
rule -- forward when the sender contains ``senderContains`` or the
body contains any of ``bodyContains``, unless the sender appears in
the on-device exclude file -- and checks it against dummy
messages. Fixtures are invented; never paste a real message here.
"""

import json
import sys
from pathlib import Path

DEFINITION = Path(__file__).resolve().parent / "imessage_filter.json"


def classify(definition: dict, sender: str, body: str, excludes: str = "") -> bool:
    if sender and sender in excludes:
        return False
    if definition["senderContains"] in sender:
        return True
    return any(word in body for word in definition["bodyContains"])


# (sender, body, forwarded?)
CASES = [
    # Authentication and account notices are forwarded.
    ("0120000000", "認証コードは000000です", True),
    ("0120000000", "Your verification code is 000000", True),
    ("0120000000", "ログインがありました。心当たりがない場合はご確認ください", True),
    # Delivery and reservation notices are forwarded.
    ("0120000000", "荷物を発送しました。配達予定をご案内します", True),
    ("0120000000", "ご予約が完了しました", True),
    # A URL in the body is forwarded.
    ("09000000000", "写真を置きました http://example.com/photo", True),
    # An international-format sender is forwarded whatever the body.
    ("+810000000000", "hello", True),
    # Ordinary personal messages stay on the device.
    ("09000000000", "明日、駅前で会いましょう", False),
    ("09000000000", "了解です。ありがとう", False),
    ("friend@example.com", "週末は家でゆっくりします", False),
]

# (sender, body, exclude-file contents, forwarded?)
# The excluded number is invented; the real one lives only on the phone.
EXCLUDE_CASES = [
    # An excluded sender is never forwarded, whatever the body.
    ("+10000000000", "認証コードは000000です", "+10000000000\n", False),
    ("+10000000000", "hello", "+10000000000\n", False),
    # Other international senders are still forwarded.
    ("+810000000000", "hello", "+10000000000\n", True),
    # An empty exclude file excludes nobody.
    ("+810000000000", "hello", "", True),
]


def main() -> int:
    definition = json.loads(DEFINITION.read_text(encoding="utf-8"))
    failures = []
    for sender, body, expected in CASES:
        got = classify(definition, sender, body)
        if got != expected:
            failures.append(
                f"sender={sender!r} body={body!r}: expected {expected}, got {got}"
            )
    for sender, body, excludes, expected in EXCLUDE_CASES:
        got = classify(definition, sender, body, excludes)
        if got != expected:
            failures.append(
                f"sender={sender!r} body={body!r} excludes={excludes!r}: "
                f"expected {expected}, got {got}"
            )
    if failures:
        print("test_imessage_filter: FAILED", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1
    print(f"test_imessage_filter: OK ({len(CASES) + len(EXCLUDE_CASES)} cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
