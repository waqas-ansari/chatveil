# ChatVeil – Privacy Blur for WhatsApp Web

A free, open-source Chrome extension that blurs your WhatsApp Web chats so people around you (or on your screen share) can't read them.

**It reads nothing, stores nothing about your chats, and sends nothing anywhere.**

> ChatVeil is an independent project. It is not affiliated with, endorsed by or connected to WhatsApp or Meta.

## Features

| Blur | Default |
|---|---|
| Messages in the open chat | on |
| Last-message previews in the chat list | on |
| Contact & group names | off |
| Profile photos | on |
| Media (photos, videos, stickers, link previews) | on |
| The text you are typing | off |
| Whole page when you switch to another window | on |

- **Reveal on hover:** point at a message or chat to read it; move away and it blurs again.
- **Adjustable blur strength** (2–20 px).
- **Panic shield** – `Alt+Shift+S` instantly hides the whole page until you press it again.
- **Quick toggle** – `Alt+Shift+P` turns all blurring on/off.
- Blurred content is also hidden when **printing**.
- Light and dark mode, keyboard accessible, respects *reduced motion*.

Shortcuts can be changed at `chrome://extensions/shortcuts`.

## How privacy is guaranteed

ChatVeil is built so that it *cannot* see your chats, and you can check this yourself:

1. **No page reading.** The content script ([`src/content/content.js`](src/content/content.js), ~60 lines) only sets a few `data-chatveil-*` attributes on the page's `<html>` tag. All blurring is done by a plain CSS file ([`src/content/privacy.css`](src/content/privacy.css)). The script never queries, observes or reads any WhatsApp element, text or image.
2. **No network.** There is no `fetch`, XHR, WebSocket, analytics, telemetry, remote fonts, CDN or update server. The extension pages run under a CSP of `default-src 'none'; connect-src 'none'`, so the browser itself blocks any network request from them.
3. **Minimal permissions.** Only `storage` (to remember your on/off switches) and access to `https://web.whatsapp.com/*`. No `tabs`, `history`, `cookies`, `scripting`, `webRequest` or "all sites" access.
4. **Local-only settings.** Preferences are kept in `chrome.storage.local`, never `storage.sync`, so they are not uploaded to your Google account.
5. **No dependencies, no build step.** What's in this repository is exactly what runs. No minified code, no third-party libraries.
6. **Automated audit.** [`scripts/audit.py`](scripts/audit.py) runs in CI on every change and fails if any code adds network access, DOM reading, dynamic code, extra permissions, or remote resources.

See [PRIVACY.md](PRIVACY.md) for the full privacy policy.

### What ChatVeil does *not* protect against

Blurring is a visual shield against shoulder-surfing and accidental screen sharing. It does **not** encrypt anything, and it can't stop someone who has access to your unlocked computer from turning it off. Desktop notifications are controlled by WhatsApp and Chrome, not by ChatVeil: turn off message previews in WhatsApp → Settings → Notifications if you need that too.

## Install

### From source (developer mode)

1. Download or clone this repository.
2. Open `chrome://extensions` and switch on **Developer mode** (top right).
3. Click **Load unpacked** and pick the project folder (the one containing `manifest.json`).
4. Open or reload [web.whatsapp.com](https://web.whatsapp.com) and click the ChatVeil icon in the toolbar.

Works in Chrome 111+ and other Chromium browsers (Edge, Brave, Opera, Vivaldi).

## Development

Requirements: Python 3 (standard library only) and `zip`.

```sh
python3 scripts/audit.py       # privacy audit
python3 scripts/make_icons.py  # regenerate icons
./scripts/package.sh           # audit + build dist/chatveil-<version>.zip for the Web Store
./scripts/render_store_assets.sh  # render store/ promo images (needs Google Chrome)
```

```
manifest.json
src/
  shared/settings.js          settings schema, defaults, validation
  content/content.js          sets data-* flags on <html>; nothing else
  content/privacy.css         ALL WhatsApp selectors live here
  background/service-worker.js keyboard shortcuts
  popup/                      toolbar popup UI
scripts/                      audit, icons, packaging, store images
store/                        Chrome Web Store promo images and their HTML sources (not shipped)
```

### When WhatsApp changes its layout

WhatsApp Web updates its markup regularly, which can make a blur stop working. Every page selector is in [`src/content/privacy.css`](src/content/privacy.css), grouped by feature. Inspect the element in DevTools, update the selector (prefer stable anchors like `#main`, `#pane-side`, `role=`, `dir=` over generated class names) and open a pull request.

## Contributing

Contributions are welcome – see [CONTRIBUTING.md](CONTRIBUTING.md). Security issues: see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
