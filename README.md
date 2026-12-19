# shortcuts

This repository keeps my iPhone shortcuts as source code.

## How it works

- The source is text files in the [Cherri](https://cherrilang.org/) language (`src/*.cherri`).
- The Cherri compiler turns a source file into a `.shortcut` file. After signing, the file runs on an iPhone.
- You can sign the files from Linux, with the HubSign service of RoutineHub. You do not need a Mac.

The source files are the master copy. If you want to change a shortcut, you edit the source. You do not edit the shortcut on the iPhone screen.

## How to build

You need the Cherri compiler (Linux / macOS).

```sh
make build
```

This builds and signs each `.cherri` file in `src/`, and writes a `.shortcut` file in the same folder.
Send the `.shortcut` file to your iPhone and open it. The shortcut is then added to your iPhone.

```sh
make verify
```

This compiles each file without signing and checks the results.
Pull requests run `make verify` only, because the signing service is
sometimes slow or fails for a short time. Signing runs in
`make build` on main, after a pull request is merged.

## How I use this repository

- Changes go into main through pull requests.
- After a merge, I build again and add the new files to my iPhone again.
- I do not write secret information (tokens, device IDs, and so on) in the source files.

## What each shortcut does

Most shortcuts here are simple menus. You tap the shortcut, choose a name from the list, and that app or web page opens.

| File | Shortcut name | What it does |
|---|---|---|
| `src/pay.cherri` | Pay | A menu of payment apps: Rakuten Pay, PayPay, au Pay, d-Barai, MerPay, majica, and more. It also has apps for money records, like MoneyForward. |
| `src/html-source-copy.cherri` | HTML Source Copy | This one is not a menu. You run it from the share button on a web page in Safari. It copies the HTML code of that page, so you can paste it somewhere else. |
| `src/self-dev.cherri` | Self-Dev | A menu of tools for making and checking my own web sites and apps: GitHub, Termius, ChatGPT, Safari, Google Drive, and my test web page. |
| `src/development.cherri` | Development | The same menu as Self-Dev: GitHub, Termius, ChatGPT, Safari, Google Drive, and my test web page. It is a second copy with a different name and icon. |
| `src/mobility.cherri` | Mobility | A menu for going out: Google Maps, HelloCycling (bike share), Times Car (car share), PASMO, GO (taxi), and LUUP (e-scooter share). |
| `src/sns.cherri` | SNS | A menu of social media apps: X, Instagram, Facebook, Threads, YouTube, LinkedIn, TikTok, and Discord. It also opens my Reader web page. |
| `src/photo-and-video.cherri` | Photo&Video | A menu for photos and recordings: Apple Photos, Preview, Google Photos, Voice Memos, and the Picnic camera app. |
| `src/food-and-health.cherri` | Food&health | A menu for food and health: Coke ON, wellcne, Digisma, Rakuten Healthcare, the Aeon online supermarket page, and Yoyakusuri (an app for booking medicine). |
| `src/home-control.cherri` | Home control | A menu for things at home. It reads the ha.ze.gs and tv.ze.gs magic links from `ha-url.txt` and `tv-url.txt` in the Shortcuts folder in iCloud Drive, so the links are not in this repository. It also opens apps like Google Home, SwitchBot, and IKEA Home smart. |
| `src/imessage-to-gmail.cherri` | iMessage to Gmail | Sends a received message to my Gmail through gmail-gas. It reads its token from `imessage-token.txt` in the Shortcuts folder in iCloud Drive, so the token is not in this repository. Senders listed in `imessage-exclude.txt` in the same folder (one full number per line; create the file, possibly empty, before importing) are never forwarded, so excluded numbers stay on the phone too. |

The Scriptable home-screen widget that used to live here moved to
[freddiefujiwara/statusboard](https://github.com/freddiefujiwara/statusboard)
as StatusBoard in December 2026.

## Presence のダミー位置テスト

`Presence Test Control` は手動で開始・停止し、`Presence Test Reply` は
有効な依頼に対して固定の架空座標 `0, 0` だけを返します。iPhone の位置情報は取得しません。
返信用が開始や停止を行うことはありません。

1. 2つのショートカットを取り込みます。未署名のPRビルドは取り込まず、署名済みの配布物を使います。
2. iPhoneの「ファイル」で、非共有の iCloud Drive → Shortcuts フォルダに
   `presence-test-url.txt`（確認済みのテスト用 Apps Script `/exec` URL、1行）と
   `presence-test-device-token.txt`（同じ環境の iPhone 用トークン、1行）を置きます。
   依頼側用のトークンは依頼側の信頼済み端末だけに置き、これらの値を共有・コミットしないでください。
3. ほかの移動テストをしていないことを確認してから、iPhoneで Control →「テストを開始（15分）」を選びます。
   依頼側の端末で `python3 tools/presence_test_request.py request` を実行します。トークンは非表示で入力します。
   表示された `Presence-Test: UUID` の件名を、2分以内に Control →「件名で手動返信テスト」へ渡します。
4. 依頼側で `python3 tools/presence_test_request.py result` を実行し、同じ依頼IDでダミー応答が一度だけ
   返ることを確認します。再取得で応答がないことを確認したら、iPhoneの Control で停止します。
   すでに使用中の移動セッションで開始・停止すると、そのセッションの保留や結果が消えるため、専用のテスト環境を使います。
5. 手動で通った後、実機でメールの受信を試す場合は、[Appleのメール受信トリガー](https://support.apple.com/guide/shortcuts/communication-triggers-apdd711f9dff/ios)
   を使い、本人が選んだ送信元・受信先・件名 `Presence-Test:` を絞ります。件名を**テキスト**として
   Reply に渡せる場合だけ設定します。件名が取得できないときは手動テストまでとし、キャッシュ・クリップボード・直近の依頼で代用しません。
   ロック中・通話中に動くかはiPhoneで確認します。このリポジトリは自動化を有効にしません。
