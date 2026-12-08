# Security Policy

## Supported versions

Only the latest released version receives fixes.

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Use GitHub's private
[security advisory](../../security/advisories/new) form for this repository instead.

Include what you found, how to reproduce it and the impact. You should get a reply within 7 days.

Things we treat as security bugs:

- any way ChatVeil could read, store or transmit chat content or other user data
- any network request made by the extension
- content that is meant to be blurred but leaks (e.g. through a selector gap on a current WhatsApp Web release)
- permission or CSP regressions

## Design rules every change must follow

1. The content script must never read the page – it may only write `data-chatveil-*` attributes and CSS variables on `<html>`.
2. No network APIs, remote resources, analytics or third-party code.
3. No new permissions without a public discussion in an issue first.
4. No `eval`, `innerHTML`, inline scripts or minified/obfuscated code.
5. `python3 scripts/audit.py` must pass.
