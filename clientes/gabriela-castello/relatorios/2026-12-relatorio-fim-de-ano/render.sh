#!/usr/bin/env bash
# Gera o PNG 1920x1080 de cada tela .html desta pasta em prints/
cd "$(dirname "$0")"
mkdir -p prints
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
for f in ${1:-[0-9]*.html}; do
  out="prints/${f%.html}.png"
  win="$(cygpath -w "$PWD/$out")"
  url="file:///$(cygpath -m "$PWD/$f")"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --window-size=1920,1080 --virtual-time-budget=6000 --screenshot="$win" "$url" >/dev/null 2>&1
  echo "ok $out"
done
