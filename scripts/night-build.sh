#!/bin/bash
# Runs a build command inside the night window (01:00-06:00 IST = 19:30-00:30 UTC) with a memory cap,
# low CPU/IO priority and a watchdog that stops the BUILD (never other services) when free RAM < 3 GB.
#   scripts/night-build.sh <name> <workdir> <command...>
# Env: MEMMAX (default 7G), MINFREE_MB (default 3072), WINDOW_END_UTC (default 00:30), FORCE_WINDOW=1 to skip the window check.
set -euo pipefail
name=$1; workdir=$2; shift 2
MEMMAX=${MEMMAX:-7G}; MINFREE_MB=${MINFREE_MB:-3072}; END=${WINDOW_END_UTC:-00:30}
now=$(date -u +%H%M)
if [ "${FORCE_WINDOW:-0}" != 1 ] && ! { [ "$now" -ge 1930 ] || [ "$now" -lt "${END/:/}" ]; }; then
  echo "outside the night window (19:30-${END} UTC); refusing" >&2; exit 3; fi
# seconds until window end
endts=$(date -u -d "$(date -u +%F) $END" +%s); [ "$endts" -le "$(date -u +%s)" ] && endts=$(date -u -d "tomorrow $END" +%s)
left=$(( endts - $(date -u +%s) ))
unit="nexa-b2-$name-$(date -u +%m%d%H%M)"
log=/opt/nexa-android/browser2/logs/$unit.log; mkdir -p "$(dirname "$log")"
avail() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
echo "unit=$unit memmax=$MEMMAX minfree=${MINFREE_MB}MB runtime<=${left}s log=$log start_avail=$(avail)MB"
systemd-run --quiet --collect --unit="$unit" -p MemoryMax="$MEMMAX" -p MemorySwapMax=0 -p Nice=19 -p CPUWeight=20 \
  -p IOSchedulingClass=idle -p RuntimeMaxSec="$left" --working-directory="$workdir" \
  -E HOME=/root -E PATH="$PATH" -E JAVA_HOME="${JAVA_HOME:-}" -E ANDROID_HOME=/opt/android-sdk -E ANDROID_SDK_ROOT=/opt/android-sdk \
  -E MOZBUILD_STATE_PATH=/opt/nexa-android/browser2/mozbuild -E GRADLE_USER_HOME=/opt/nexa-android/browser2/gradle-home \
  -p StandardOutput="file:$log" -p StandardError="file:$log" "$@"
peak=0; stopped=0
while systemctl is-active -q "$unit" 2>/dev/null || [ "$(systemctl show -p ActiveState --value "$unit" 2>/dev/null)" = activating ]; do
  a=$(avail); cur=$(( $(systemctl show -p MemoryCurrent --value "$unit" 2>/dev/null || echo 0) / 1048576 )) || cur=0
  [ "$cur" -gt "$peak" ] && peak=$cur
  if [ "$a" -lt "$MINFREE_MB" ]; then echo "free RAM ${a}MB < ${MINFREE_MB}MB: stopping $unit" | tee -a "$log"; systemctl stop "$unit"; stopped=1; break; fi
  sleep 10
done
res=$(systemctl show -p Result --value "$unit" 2>/dev/null || echo gone)
echo "done unit=$unit result=$res stopped_by_watchdog=$stopped peak_build_MB=$peak end_avail=$(avail)MB" | tee -a "$log"
