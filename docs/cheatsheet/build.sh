#!/bin/sh
# Builds ski_cheatsheet.pdf (2 pages, US Letter landscape) from cheatsheet.html using headless Chrome.
# Page 1 = on the mountain, page 2 = setup / sounds / learning mode / checklist.
set -e
cd "$(dirname "$0")"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$PWD/ski_cheatsheet.pdf" "file://$PWD/cheatsheet.html" >/dev/null 2>&1
echo "wrote $PWD/ski_cheatsheet.pdf"
