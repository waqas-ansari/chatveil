# Privacy Policy

_Last updated: 8 December 2026_

ChatVeil is a browser extension that visually blurs parts of WhatsApp Web. This policy applies to every version of ChatVeil published from this repository.

## Data we collect

**None.** ChatVeil does not collect, read, store, transmit, sell or share any personal or sensitive data, including:

- message contents, contact names, phone numbers, photos or media
- browsing history, website content or activity
- authentication information, location or device identifiers
- usage statistics, analytics or crash reports

## What is stored on your device

Only your ChatVeil preferences (which blur options are on, blur strength, and whether the panic shield is active). They are saved with `chrome.storage.local` on your computer, are not synced to your Google account, and are removed when you uninstall the extension.

## Network access

ChatVeil makes no network requests of any kind. Its pages are locked down by a Content Security Policy that blocks all connections (`connect-src 'none'`).

## Permissions

| Permission | Why |
|---|---|
| `storage` | Remember your preferences on this device. |
| Access to `https://web.whatsapp.com/*` | Apply the blur stylesheet on WhatsApp Web. The script only sets on/off flags on the page and never reads it. |

## Third parties

ChatVeil contains no third-party code, libraries, trackers or advertising.

## Changes

Any change to this policy will be published in this repository with its commit history.

## Contact

Open an issue on the project's repository.

---

ChatVeil's use of information complies with the [Chrome Web Store User Data Policy](https://developer.chrome.com/docs/webstore/program-policies/user-data-faq), including the Limited Use requirements — trivially, because it uses no user data.
