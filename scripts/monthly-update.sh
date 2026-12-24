#!/bin/bash
# Monthly security update. Finds the newest Firefox for Android release tag, applies the Nexa patch set on it,
# pins the matching GeckoView release from maven.mozilla.org, rebrands and builds (unsigned) inside the night
# window, then STOPS. Signing, the emulator upgrade test and publishing are separate steps that run only
# after the owner says yes.
#   monthly-update.sh <firefox-checkout> [--check]      (--check: only report whether an update exists)
set -euo pipefail
FF=$1; MODE=${2:-}; HERE=$(cd "$(dirname "$0")/.." && pwd)
. "$HERE/UPSTREAM"
cd "$FF"
git fetch -q origin '+refs/tags/FIREFOX-ANDROID_*_RELEASE:refs/tags/FIREFOX-ANDROID_*_RELEASE'
# stable releases only (FIREFOX-ANDROID_162_0_2_RELEASE), never betas (FIREFOX-ANDROID_163_0b7_RELEASE);
# compared as versions (162.0 < 162.0.2 < 163.0)
ver() { echo "$1" | sed -E 's/^FIREFOX-ANDROID_//; s/_RELEASE$//; s/_/./g'; }
NEW=$(git tag -l 'FIREFOX-ANDROID_*_RELEASE' | grep -E '^FIREFOX-ANDROID_[0-9]+_[0-9]+(_[0-9]+)*_RELEASE$' \
      | while read t; do echo "$(ver "$t") $t"; done | sort -V -k1,1 | tail -1 | cut -d' ' -f2)
if [ "$(printf '%s\n%s\n' "$(ver "$NEW")" "$(ver "$FIREFOX_TAG")" | sort -V | tail -1)" = "$(ver "$FIREFOX_TAG")" ]; then
  echo "up to date: $FIREFOX_TAG"; exit 0
fi
MAJOR=$(echo "$NEW" | sed -E 's/^FIREFOX-ANDROID_([0-9]+)_.*/\1/')
GV=$(curl -fsS -m 30 https://maven.mozilla.org/maven2/org/mozilla/geckoview/geckoview-omni/maven-metadata.xml \
     | { grep -oE "<version>$MAJOR\.0\.[0-9]{14}</version>" || true; } | sed -E 's#</?version>##g' | sort -V | tail -1)
[ -n "$GV" ] || { echo "no GeckoView $MAJOR.0 release on maven.mozilla.org yet: try again later"; exit 3; }
echo "upstream: $FIREFOX_TAG -> $NEW (GeckoView $GV)"
[ "$MODE" = --check ] && exit 10
# rebrand output is generated, never committed: drop it (ignored files such as mozconfig and the objdir stay)
git reset -q --hard; git clean -fdq
git checkout -q -B nexa-rebase "$NEW"
if ! git -c user.name="Nexa Search" -c user.email="nexa@localhost" am -q --3way "$HERE"/patches/*.patch; then
  git am --abort || true
  echo "the patches do not apply cleanly on $NEW: fix them by hand; nothing was built"; exit 2
fi
sed -i -e "s/^FIREFOX_TAG=.*/FIREFOX_TAG=$NEW/" -e "s/^GECKOVIEW_VERSION=.*/GECKOVIEW_VERSION=$GV/" "$HERE/UPSTREAM"
python3 -I "$HERE/scripts/rebrand.py" "$FF"
MARK=$(mktemp); "$HERE/scripts/night-build.sh" monthly "$FF" "$HERE/scripts/build.sh" "$FF"
APKS=$(find "$FF"/obj-*/gradle/build/mobile/android/fenix/app/outputs/apk/release -name '*.apk' -newer "$MARK" 2>/dev/null | wc -l); rm -f "$MARK"
[ "$APKS" -ge 4 ] || { echo "the build did not produce the APKs (see the night-build log)"; exit 4; }
echo "built on $NEW ($APKS APKs). NOT signed or published: waiting for the owner's yes."
