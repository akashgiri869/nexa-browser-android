#!/bin/bash
# Builds the release APKs (unsigned): arm64-v8a, armeabi-v7a, x86_64 and universal.
# Run inside scripts/night-build.sh on the build server. Signing happens separately (sign.sh, not public).
#   scripts/build.sh <firefox-source-root>
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
src=$1; cd "$src"
export MOZCONFIG=${MOZCONFIG:-$src/mozconfig}
# GeckoView: Mozilla's published release from UPSTREAM. An artifact-mode Fenix build has no buildid.h
# (that comes from a full mach build), so the build date is given here: the time of this build (UTC),
# or NEXA_BUILD_DATE (yyyyMMddHHmmss) to repeat a build. The version codes are made from it, so each
# new build gets higher ones and the in-app updater offers it (a build of the same GeckoView with the
# same date would get the same codes and never be offered).
. "$HERE/UPSTREAM"
export MOZ_BUILD_DATE=${NEXA_BUILD_DATE:-$(date -u +%Y%m%d%H%M%S)}
./mach configure > /dev/null
# Files a full `mach build` would generate and the Gradle build reads from the objdir.
OBJ=$(./mach environment --format=json 2>/dev/null | python3 -I -c "import sys,json; print(json.load(sys.stdin)['topobjdir'])")
./mach python "$HERE/scripts/gen-objdir-files.py" "$src" "$OBJ"
cd mobile/android/fenix
./gradlew --no-daemon --console=plain -PnexaWarningsAllowed -PnexaVersionName=${NEXA_VERSION:-2.0.0} -PnexaGeckoViewVersion=$GECKOVIEW_VERSION :app:assembleRelease -x lint -x lintVitalAnalyzeRelease -x lintVitalReportRelease -x lintVitalRelease
# Nexa names and icons inside the prebuilt GeckoView (about: and error pages); the APKs are signed later.
find "$OBJ/gradle/build/mobile/android/fenix/app/outputs/apk" -name "*.apk" -print0 | xargs -0 -r python3 -I "$HERE/scripts/brand-omni.py"
find "$OBJ/gradle/build/mobile/android/fenix/app/outputs/apk" -name "*.apk" -exec ls -la {} \;
