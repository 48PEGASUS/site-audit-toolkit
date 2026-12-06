#!/usr/bin/env bash
# Run Lighthouse (mobile) on a list of paths, plus the home page on desktop.
# Usage: ./lighthouse.sh https://example.com paths.txt
# paths.txt: one path per line, without the leading slash (for example: about).
# Needs Node.js and Chrome. Reports go to ./lh/
set -euo pipefail
BASE="${1:?base URL required}"; PATHS="${2:-paths.txt}"
mkdir -p lh
while IFS= read -r p; do
  [ -z "$p" ] && continue
  timeout 200 npx -y lighthouse@12 "$BASE/$p" --quiet --chrome-flags="--headless=new --no-sandbox" \
    --only-categories=performance,accessibility,seo,best-practices --output=json --output-path="lh/${p//\//_}-mobile.json" >/dev/null 2>&1 || true
  echo "done $p"
done < "$PATHS"
timeout 200 npx -y lighthouse@12 "$BASE/" --preset=desktop --quiet --chrome-flags="--headless=new --no-sandbox" \
  --only-categories=performance,accessibility,seo,best-practices --output=json --output-path=lh/home-desktop.json >/dev/null 2>&1 || true
echo "done desktop"
