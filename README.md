# shortcuts

This repository keeps my iPhone shortcuts as source code.

## How it works

- The source is text files in the [Cherri](https://cherrilang.org/) language (`src/*.cherri`).
- The Cherri compiler turns a source file into a `.shortcut` file. After signing, the file runs on an iPhone.
- You can sign the files from Linux, with the HubSign service of RoutineHub. You do not need a Mac.

The source files are the master copy. If you want to change a shortcut, you edit the source. You do not edit the shortcut on the iPhone screen.

## How to build

You need Git, Python 3, Go, and the Cherri compiler (Linux / macOS). Install the pinned compiler with the Viber bundle ID fix:

```sh
bash scripts/install-cherri.sh /tmp/cherri-bin
export PATH="/tmp/cherri-bin:$PATH"
```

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

`Camera` opens the iPhone Camera app with one action. Faceboard Widget uses this shortcut because its direct Camera URL did not work. Duet and Settings open directly from Faceboard Widget.

Most shortcuts here are simple menus. You tap the shortcut, choose a name from the list, and that app or web page opens.

| File | Shortcut name | What it does |
|---|---|---|
| `src/pay.cherri` | Pay | A menu of payment apps: Rakuten Pay, PayPay, au Pay, d-Barai, MerPay, majica, and more. It also has apps for money records, like MoneyForward. |
| `src/html-source-copy.cherri` | HTML Source Copy | This one is not a menu. You run it from the share button on a web page in Safari. It copies the HTML code of that page, so you can paste it somewhere else. |
| `src/self-dev.cherri` | Self-Dev | A menu of tools for making and checking my own web sites and apps: GitHub, Termius, ChatGPT, Safari, Google Drive, and my test web page. |
| `src/development.cherri` | Development | The same menu as Self-Dev: GitHub, Termius, ChatGPT, Safari, Google Drive, and my test web page. It is a second copy with a different name and icon. |
| `src/mobility.cherri` | Mobility | A menu for going out: Google Maps, HelloCycling (bike share), Times Car (car share), PASMO, GO (taxi), and LUUP (e-scooter share). |
| `src/sns.cherri` | SNS | A menu of social media apps: X, Instagram, Facebook, Threads, YouTube, LinkedIn, TikTok, WeChat, Xiaohongshu, Rakuten ROOM, Viber, and Slack. |
| `src/photo-and-video.cherri` | Photo&Video | A menu for photos and recordings: Apple Photos, Preview, Google Photos, Voice Memos, and the Picnic camera app. |
| `src/food-and-health.cherri` | Food&health | A menu for food and health: Coke ON, wellcne, Digisma, Rakuten Healthcare, the Aeon online supermarket page, and Yoyakusuri (an app for booking medicine). |
| `src/home-control.cherri` | Home control | A menu for things at home. It reads the ha.ze.gs and tv.ze.gs magic links from `ha-url.txt` and `tv-url.txt` in the Shortcuts folder in iCloud Drive, so the links are not in this repository. It also opens apps like Google Home, SwitchBot, and IKEA Home smart. |
| `src/imessage-to-gmail.cherri` | iMessage to Gmail | Sends a received message to my Gmail through gmail-gas. It reads its token from `imessage-token.txt` in the Shortcuts folder in iCloud Drive, so the token is not in this repository. Senders listed in `imessage-exclude.txt` in the same folder (one full number per line; create the file, possibly empty, before importing) are never forwarded, so excluded numbers stay on the phone too. |

The Scriptable home-screen widget that used to live here moved to
[freddiefujiwara/statusboard](https://github.com/freddiefujiwara/statusboard)
as StatusBoard in December 2026.

## Presence Location Once Owner

`Presence Location Once Owner` は、件名 `Presence-Location: UUID` の
メールで起動する自動化から件名をテキストで受け取り、ポップアップ
なしで現在地を1回取得して presence-gas へ送ります。受付の開始・
停止は /presence 側で行います。

iPhoneの「ファイル」で、非共有の iCloud Drive → Shortcuts フォルダに
`presence-owner-url.txt`（presence-gas 本番の端末用 `/exec` URL、1行）と
`presence-owner-device-token.txt`（端末用トークン、1行）を置きます。
これらの値を共有・コミットしないでください。
