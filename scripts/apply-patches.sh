#!/bin/bash
# Applies patches/ to a clean checkout of the tag in UPSTREAM, then the generated rebrand.
#   scripts/apply-patches.sh <firefox-source-root>
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); src=$1; . "$here/UPSTREAM"
cd "$src"
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "source tree is not clean" >&2; exit 1; }
git checkout -q --detach "$FIREFOX_TAG"
git -c user.name="Nexa Build" -c user.email="build@localhost" am -q --3way "$here"/patches/*.patch
python3 -I "$here/scripts/rebrand.py" "$src"
echo "applied $(ls "$here"/patches/*.patch | wc -l) patches on $FIREFOX_TAG, rebranded"
