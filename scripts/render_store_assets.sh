#!/usr/bin/env bash
# Render Chrome Web Store promo images from store/*.html with headless Chrome.
# Output: store/promo-tile-440x280.png, store/marquee-1400x560.png
set -euo pipefail
cd "$(dirname "$0")/../store"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
profile=$(mktemp -d)
trap 'rm -rf "$profile"' EXIT
render() { # html width height out
  "$CHROME" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --user-data-dir="$profile" --window-size="$2,$3" --screenshot="$PWD/$4" "file://$PWD/$1" >/dev/null 2>&1
  echo "wrote store/$4"
}
render promo-tile.html 440 280 promo-tile-440x280.png
render marquee.html 1400 560 marquee-1400x560.png
