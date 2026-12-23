#!/bin/bash
# Builds the release APKs (unsigned): arm64-v8a, armeabi-v7a, x86_64 and universal.
# Run inside scripts/night-build.sh on the build server. Signing happens separately (sign.sh, not public).
#   scripts/build.sh <firefox-source-root>
set -euo pipefail
src=$1; cd "$src"
export MOZCONFIG=${MOZCONFIG:-$src/mozconfig}
# Build ID (yyyyMMddHHmmss): an artifact-mode Fenix build has no buildid.h (that comes from a full mach build).
export MOZ_BUILD_DATE=${MOZ_BUILD_DATE:-$(date -u +%Y%m%d%H%M%S)}
./mach configure > /dev/null
cd mobile/android/fenix
./gradlew --no-daemon --console=plain -PnexaWarningsAllowed -PnexaVersionName=${NEXA_VERSION:-2.0.0} :app:assembleRelease -x lint
find app/build/outputs/apk -name '*.apk' -exec ls -la {} \;
