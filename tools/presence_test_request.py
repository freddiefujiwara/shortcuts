#!/usr/bin/env python3
"""Manually request a dummy reply from a separate, trusted requester."""
import getpass
import json
import re
import sys
import urllib.error
import urllib.request
import warnings
from urllib.parse import urlsplit

UUID = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
ENDPOINT = re.compile(r"https://script[.]google[.]com/macros/s/[A-Za-z0-9_-]+/exec")


class GoogleRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urlsplit(newurl)
        # Apps Script Content Service redirects to a one-time content URL.
        # Never replay the authenticated POST body to a redirected URL.
        if code in (301, 302, 303) and url.scheme == "https" and url.netloc == "script.googleusercontent.com":
            return urllib.request.Request(newurl, method="GET")
        raise ValueError("予期しないリダイレクトです。")


def main():
    if not sys.stdin.isatty():
        return "トークンを非表示で入力できる端末から実行してください。"
    if len(sys.argv) != 2 or sys.argv[1] not in ("request", "result"):
        return "使い方: python3 tools/presence_test_request.py request|result"
    command = sys.argv[1]
    url = input("presence-gas の /exec URL: ").strip()
    if not ENDPOINT.fullmatch(url):
        return "指定できるのは Apps Script の /exec URL だけです。"
    body = {"action": "trip_request" if command == "request" else "trip_result"}
    if command == "result":
        request_id = input("同じ依頼ID: ").strip()
        if not UUID.fullmatch(request_id):
            return "依頼IDの形式が違います。"
        body["requestId"] = request_id
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            token = getpass.getpass("依頼側トークン（端末に表示しません）: ").strip()
        except (EOFError, getpass.GetPassWarning):
            return "トークンを非表示で入力できる端末から実行してください。"
    if len(token) < 32:
        return "依頼側トークンを確認してください。"
    body["token"] = token
    try:
        req = urllib.request.Request(url, json.dumps(body).encode(),
                                     {"Content-Type": "application/json"}, method="POST")
        with urllib.request.build_opener(GoogleRedirect).open(req, timeout=20) as response:
            result = json.loads(response.read(8192))
    except (OSError, ValueError):
        return "presence-gas の応答を確認できません。自動再送はしていません。"
    if not isinstance(result, dict) or "error" in result:
        return "依頼が受理されませんでした。トークンとテスト開始状態を確認してください。"
    if command == "request":
        request_id = result.get("requestId")
        if isinstance(request_id, str) and UUID.fullmatch(request_id):
            print("件名: Presence-Test:", request_id)
            print("約2分以内に返信用ショートカットへ件名だけ渡します。")
            return None
        return "依頼IDが返りませんでした。"
    loc = result.get("location")
    if loc is None:
        return "保存済みの応答はありません（未到着・期限切れ・取得済みのいずれか）。"
    if isinstance(loc, dict) and loc.get("latitude") == 0 and loc.get("longitude") == 0:
        print("ダミー応答を1回受信しました。")
        return None
    return "想定外の応答です。位置情報は表示しません。"


if __name__ == "__main__":
    sys.exit(main())
