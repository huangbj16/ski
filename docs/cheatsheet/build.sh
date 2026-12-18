#!/bin/sh
# Builds the two 2-page US Letter landscape pocket cheat sheet PDFs (one per Stop configuration)
# using headless Chrome:
#   - ski_cheatsheet_stick_click_stop.pdf (Setup Step 2 = STICK CLK, default)
#   - ski_cheatsheet_front_m5_stop.pdf    (Setup Step 2 = FRONT M5)
set -e
cd "$(dirname "$0")"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"

for variant in stick_click_stop front_m5_stop; do
  src="$PWD/cheatsheet_${variant}.html"
  out="$PWD/ski_cheatsheet_${variant}.pdf"
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$out" "file://$src" >/dev/null 2>&1
  echo "wrote $out"
done
