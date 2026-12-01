#!/bin/sh
# Rebuild assets/banner-day.webp and assets/banner-dusk.webp from banner.html.
# Needs Google Chrome and cwebp (brew install webp). Run from anywhere: sh banner/build.sh
set -eu
here=$(cd "$(dirname "$0")" && pwd)
chrome=${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}
tmp=$(mktemp -d)
for theme in day dusk; do
  "$chrome" --headless=new --disable-gpu --hide-scrollbars \
    --default-background-color=00000000 --window-size=1536,680 \
    --virtual-time-budget=3000 --screenshot="$tmp/$theme.png" \
    "file://$here/banner.html?theme=$theme" >/dev/null 2>&1
  cwebp -quiet -q 86 -alpha_q 100 "$tmp/$theme.png" -o "$here/../assets/banner-$theme.webp"
  cp "$tmp/$theme.png" "$here/../assets/.banner-$theme.preview.png"
done
rm -rf "$tmp"
