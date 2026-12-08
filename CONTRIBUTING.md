# Contributing

Thanks for helping! ChatVeil stays small and auditable on purpose, so please keep changes focused.

## Ground rules

- Read the design rules in [SECURITY.md](SECURITY.md). Pull requests that read page content, add network access, new permissions or dependencies will not be merged.
- No build tools, bundlers or npm packages. Plain JavaScript, CSS and HTML only.
- Run `python3 scripts/audit.py` before opening a pull request (CI runs it too).

## Fixing a broken blur

WhatsApp Web changes often. To fix a selector:

1. Open WhatsApp Web, right-click the element that should be blurred → **Inspect**.
2. Find a stable anchor: an `id` (`#main`, `#pane-side`), a `role`, `dir`, `contenteditable`, `title` or `aria-*` attribute. Avoid random-looking class names.
3. Update the matching section in `src/content/privacy.css`, keeping the `html[data-chatveil-…]` gate in front.
4. Reload the extension at `chrome://extensions` and test with **reveal on hover** both on and off.
5. Mention the date you tested in the pull request.

**Never paste screenshots or HTML containing real chats into issues or pull requests.** Blur or replace personal data first.

## Releasing

1. Bump `version` in `manifest.json` and add an entry to `CHANGELOG.md`.
2. `./scripts/package.sh` → upload `dist/chatveil-<version>.zip` to the Chrome Web Store.
3. Tag the commit `v<version>`.
