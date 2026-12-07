#!/usr/bin/env bash
# Verify a built lesson page: link counts, anchor sanity, size, then visual pass.
# Usage: verify.sh <page.html>
set -euo pipefail
PAGE="$1"
echo "== 1. href uniqueness check (each notebook/GitHub link exactly once) =="
rg -o 'href="https?://[^"]+"' "$PAGE" | sort | uniq -c | sort -rn
echo "== 2. duplicate id check (TOC anchors must be unique) =="
if grep -o 'id="[^"]*"' "$PAGE" | sort | uniq -d | grep . ; then
  echo "   !! duplicate ids found above"; exit 1
else
  echo "   none"
fi
echo "== 3. size =="
wc -c "$PAGE"
echo "== 4. visual pass (do this with your agent's screenshot capability, e.g.): =="
echo "   npx -y playwright screenshot --full-page --viewport-size=1440,900 \"file://$PWD/$PAGE\" /tmp/page.png"
echo "   Inspect: hero, SVG diagram label containment, tables, cards."
echo "   Full-page captures truncate around 20000px — render below-the-line"
echo "   sections in isolation (same <head> CSS) and inspect those too."
