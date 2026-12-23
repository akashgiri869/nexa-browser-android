#!/bin/bash
# Monthly security update: find the newest Firefox for Android release tag, rebase the Nexa patch set
# onto it, build in the night window, and STOP. Nothing is signed for publishing or published until
# the owner answers yes (touch the file printed at the end, then run the private publish step).
#   monthly-update.sh <firefox-checkout>
set -euo pipefail
FF=$1; HERE=$(cd "$(dirname "$0")/.." && pwd)
. "$HERE/UPSTREAM"
cd "$FF"
git fetch -q --tags origin
NEW=$(git tag -l 'FIREFOX-ANDROID_*_RELEASE' | sort -V | tail -1)
if [ "$NEW" = "$FIREFOX_TAG" ]; then echo "up to date: $FIREFOX_TAG"; exit 0; fi
echo "upstream: $FIREFOX_TAG -> $NEW"
git checkout -q -B nexa-rebase "$NEW"
if ! git am -q --3way "$HERE"/patches/*.patch; then
  git am --abort || true
  echo "patches do not apply cleanly on $NEW: fix by hand, nothing was built"; exit 2
fi
python3 -I "$HERE/scripts/rebrand.py" "$FF"
"$HERE/scripts/night-build.sh" monthly "$FF" "$HERE/scripts/build.sh"
sed -i "s/^FIREFOX_TAG=.*/FIREFOX_TAG=$NEW/" "$HERE/UPSTREAM"
echo "built on $NEW. Waiting for the owner's yes before signing/publishing:"
echo "  touch $HERE/../APPROVED-$NEW   (then run the private sign-and-stage + publish step)"
