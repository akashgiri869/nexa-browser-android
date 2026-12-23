#!/usr/bin/env python3
"""latest.json for releases.nexamail.in/nexa-browser/android/: downloadUrl = universal APK (what Nexa
Browser 1.x reads), plus "abis" with each APK (what 2.x reads). Version codes come from the APKs.
usage: make-latest-json.py <version> <staging-dir> <signing-cert-sha256>"""
import datetime, hashlib, json, os, re, subprocess, sys
v, stage, cert = sys.argv[1:4]
base = f'https://releases.nexamail.in/nexa-browser/android/v{v}/'
aapt = '/opt/android-sdk/build-tools/37.0.0/aapt2'
def info(apk):
    out = subprocess.run([aapt, 'dump', 'badging', apk], capture_output=True, text=True, check=True).stdout
    code = int(re.search(r"versionCode='(\d+)'", out).group(1))
    sdk = int(re.search(r"(?:minSdkVersion|sdkVersion):'(\d+)'", out).group(1))
    return code, sdk, hashlib.sha256(open(apk, 'rb').read()).hexdigest(), os.path.getsize(apk)
abis = {}
for abi in ('arm64-v8a', 'armeabi-v7a', 'x86_64', 'universal'):
    name = f'Nexa-Browser-{v}-{abi}.apk'
    code, sdk, sha, size = info(os.path.join(stage, name))
    abis[abi] = {'url': base + name, 'sha256': sha, 'versionCode': code, 'size': size}
u = abis['universal']
print(json.dumps({
    'version': v, 'versionName': v, 'versionCode': u['versionCode'], 'channel': 'stable',
    'releaseDate': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    'packageName': 'com.nexasoft.nexabrowser', 'minSdk': sdk,
    'artifactName': f'Nexa-Browser-{v}-universal.apk', 'downloadUrl': u['url'], 'sha256': u['sha256'],
    'signingCertSha256': cert, 'abis': abis,
    'notes': f'Nexa Browser {v}: built on the Gecko engine (Mozilla Firefox for Android source, MPL 2.0). '
             'Source: https://github.com/akashgiri869/nexa-browser-android',
}, indent=2))
