#!/usr/bin/env python3
"""Privacy audit: fails if the extension could read page data or talk to a network.

Run locally or in CI:  python3 scripts/audit.py
This is a guard-rail, not a proof — reviewers should still read every change.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
errors = []

# ---- 1. Manifest: minimal permissions, locked-down CSP --------------------
manifest = json.loads((ROOT / "manifest.json").read_text())

ALLOWED_PERMISSIONS = {"storage"}
perms = set(manifest.get("permissions", []))
if perms - ALLOWED_PERMISSIONS:
    errors.append(f"manifest: unexpected permissions {sorted(perms - ALLOWED_PERMISSIONS)}")
for key in ("host_permissions", "optional_permissions", "optional_host_permissions",
            "externally_connectable", "web_accessible_resources", "oauth2", "key", "update_url"):
    if key in manifest:
        errors.append(f"manifest: '{key}' is not allowed")

for cs in manifest.get("content_scripts", []):
    if cs.get("matches") != ["https://web.whatsapp.com/*"]:
        errors.append(f"manifest: content script matches {cs.get('matches')} (only web.whatsapp.com allowed)")
    if cs.get("all_frames"):
        errors.append("manifest: content script must not run in all frames")

csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
for directive in ("default-src 'none'", "connect-src 'none'", "script-src 'self'"):
    if directive not in csp:
        errors.append(f"manifest: CSP must contain \"{directive}\"")

# ---- 2. Source: no network, no page reading, no dynamic code --------------
FORBIDDEN_EVERYWHERE = {
    r"\bfetch\s*\(": "network request (fetch)",
    r"\bXMLHttpRequest\b": "network request (XMLHttpRequest)",
    r"\bWebSocket\b": "network socket",
    r"\bEventSource\b": "network stream",
    r"\bsendBeacon\b": "network beacon",
    r"\bRTCPeerConnection\b": "WebRTC",
    r"\beval\s*\(": "dynamic code (eval)",
    r"\bnew\s+Function\b": "dynamic code (Function)",
    r"\bimport\s*\(": "dynamic import",
    r"\binnerHTML\b|\bouterHTML\b|\binsertAdjacentHTML\b": "HTML injection",
    r"storage\.sync\b": "cloud-synced storage (use storage.local)",
    r"chrome\.(tabs|scripting|cookies|history|webRequest|declarativeNetRequest|downloads|identity)\b":
        "privileged API",
    r"https?://": "hard-coded URL",
}

# The content script runs inside WhatsApp: it may only write to <html>.
FORBIDDEN_IN_CONTENT = {
    r"\bquerySelector(All)?\b": "reads page DOM",
    r"\bgetElement(s)?By": "reads page DOM",
    r"\bMutationObserver\b": "observes page DOM",
    r"\b(textContent|innerText|outerText|nodeValue)\b": "reads page text",
    r"\b(childNodes|children|firstChild|lastChild|parentNode|parentElement)\b": "walks page DOM",
    r"\bdocument\.(body|forms|images|links|title|cookie)\b": "reads page content",
    r"\b(localStorage|sessionStorage|indexedDB)\b": "reads WhatsApp's storage",
    r"\bgetSelection\b|\bclipboard\b": "reads selection/clipboard",
    r"\bpostMessage\b|\bsendMessage\b|\bconnect\s*\(": "sends data out of the page",
    r"\baddEventListener\s*\(\s*[\"'](key|input|paste|copy|message|submit|click|mouse)": "listens to user input",
}


def strip_comments(code: str) -> str:
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    return re.sub(r"(^|[^:])//.*", r"\1", code)


for path in sorted(SRC.rglob("*.js")):
    rel = path.relative_to(ROOT)
    code = strip_comments(path.read_text())
    rules = dict(FORBIDDEN_EVERYWHERE)
    if "content" in path.parts or "shared" in path.parts:  # both run inside WhatsApp
        rules.update(FORBIDDEN_IN_CONTENT)
    for pattern, why in rules.items():
        for m in re.finditer(pattern, code):
            line = code[: m.start()].count("\n") + 1
            errors.append(f"{rel}:{line}: {why} -> '{m.group(0)}'")

for path in sorted(SRC.rglob("*.css")):
    css = path.read_text()
    if re.search(r"url\s*\(|@import", css):
        errors.append(f"{path.relative_to(ROOT)}: CSS must not load external resources")

for path in sorted(SRC.rglob("*.html")):
    html = path.read_text()
    if re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html) or re.search(r"\son\w+\s*=", html):
        errors.append(f"{path.relative_to(ROOT)}: inline scripts/handlers are not allowed")
    if re.search(r"(src|href)\s*=\s*[\"']https?:", html):
        errors.append(f"{path.relative_to(ROOT)}: remote resources are not allowed")

# ---- Report ----------------------------------------------------------------
if errors:
    print("Privacy audit FAILED:\n  " + "\n  ".join(errors))
    sys.exit(1)
print("Privacy audit passed: no network access, no page reading, minimal permissions.")
