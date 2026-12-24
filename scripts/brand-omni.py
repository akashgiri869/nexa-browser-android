#!/usr/bin/env python3
"""Nexa branding inside GeckoView's omni.ja, applied to built (not yet signed) APKs, in place.

usage: brand-omni.py APK [APK ...]

GeckoView comes prebuilt from Mozilla's Maven repository, so its brand files cannot be changed in the
source tree. The about: and error pages Gecko shows take the product name from these files:
- localization/<locale>/branding/brand.ftl and chrome/<locale>/locale/branding/brand.properties:
  Firefox / Mozilla Firefox / Mozilla -> Nexa Browser / Nexa Browser / NexaSoft (every locale);
- localization/<locale>/toolkit/branding/brandings.ftl: names of browser features ("Firefox View",
  "Firefox Translations", ...) -> "Nexa ...", Pocket -> Discover. Mozilla's own services (Mozilla VPN,
  Monitor, Relay, Thunderbird, ...) keep their names: they are Mozilla's products, not ours;
- chrome/geckoview/content/branding/{about,favicon32,favicon64}.png -> the Nexa mark;
- defaults/pref/nexa-prefs.js: sign-in compatibility prefs (see NEXA_PREFS).
The user agent is not changed: sites need its "Firefox/<version>" token. Idempotent.
The APK must be signed afterwards (zipalign + apksigner, v2/v3); its old signature is no longer valid.
"""
import io, os, re, shutil, struct, sys, tempfile, zlib, zipfile

BRAND_FTL = ('-brand-short-name = Nexa Browser\n-brand-full-name = Nexa Browser\n'
             '-brand-product-name = Nexa Browser\n-vendor-short-name = NexaSoft\n')
BRAND_PROPS = 'brandShortName=Nexa Browser\nbrandFullName=Nexa Browser\nvendorShortName=NexaSoft\n'
LICENCE = '# This Source Code Form is subject to the terms of the Mozilla Public\n' \
          '# License, v. 2.0. If a copy of the MPL was not distributed with this\n' \
          '# file, You can obtain one at http://mozilla.org/MPL/2.0/.\n\n'
# Firefox *features* only; Mozilla's separate services keep their own names.
FEATURES = re.compile(r'^(-(?:screenshots|translations|firefox-suggest|firefox-home|firefoxview|firefoxlabs|'
                      r'firefox-enterprise)-brand-name = )Firefox ', re.M)


def png(w, h, draw):
    """A w x h RGBA PNG; draw(x, y) gives (r, g, b, a) for a point, 4x4 supersampled."""
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            acc = [0, 0, 0, 0]
            for sy in range(4):
                for sx in range(4):
                    r, g, b, a = draw(x + (sx + .5) / 4, y + (sy + .5) / 4)
                    acc[0] += r * a; acc[1] += g * a; acc[2] += b * a; acc[3] += a
            a = acc[3] / 16
            rows += bytes((round(acc[0] / acc[3]) if acc[3] else 0, round(acc[1] / acc[3]) if acc[3] else 0,
                           round(acc[2] / acc[3]) if acc[3] else 0, round(a)))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows), 9)) + chunk(b'IEND', b''))


def inside(px, py, poly):
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1: c = not c
    return c


def mark(u, v):
    """The Nexa mark in a 64 x 64 box (same shapes as branding/nexa_mark.xml)."""
    if not (0 <= u <= 64 and 0 <= v <= 64): return None
    cx, cy = min(max(u, 14), 50), min(max(v, 14), 50)
    if (u - cx) ** 2 + (v - cy) ** 2 > 14 ** 2: return None          # rounded corners, radius 14
    if 14 <= u <= 21.5 and 14 <= v <= 50: return (255, 255, 255, 255)
    if inside(u, v, [(14, 14), (22.2, 14), (42.5, 41.5), (42.5, 50), (41.8, 50)]): return (255, 255, 255, 255)
    if 42.5 <= u <= 50 and 14 <= v <= 23.6: return (0xF9, 0x73, 0x16, 255)
    if 42.5 <= u <= 50 and 24 <= v <= 50: return (0x3B, 0x82, 0xF6, 255)
    return (0x0B, 0x0F, 0x1A, 255)


def icon(size):
    s = 64 / size
    return png(size, size, lambda x, y: mark(x * s, y * s) or (0, 0, 0, 0))


def about_png(w=258, h=99):
    side = 79; ox, oy = (w - side) / 2, (h - side) / 2; s = 64 / side
    return png(w, h, lambda x, y: mark((x - ox) * s, (y - oy) * s) or (255, 255, 255, 255))


def new_content(name, data):
    if re.fullmatch(r'localization/[^/]+/branding/brand\.ftl', name):
        return (LICENCE + BRAND_FTL).encode()
    if re.fullmatch(r'chrome/[^/]+/locale/branding/brand\.properties', name):
        return (LICENCE + BRAND_PROPS).encode()
    if re.fullmatch(r'localization/[^/]+/toolkit/branding/brandings\.ftl', name):
        t = data.decode('utf-8')
        t = FEATURES.sub(r'\1Nexa ', t)
        t = re.sub(r'^(-pocket-brand-name = )Pocket$', r'\1Discover', t, flags=re.M)
        return t.encode('utf-8')
    if name.endswith('/content/branding/favicon32.png'): return ICONS[32]
    if name.endswith('/content/branding/favicon64.png'): return ICONS[64]
    if name.endswith('/content/branding/about.png'): return ICONS['about']
    if name == NEXA_PREFS_PATH: return NEXA_PREFS.encode()
    return None


# Nexa default prefs, read by Gecko after greprefs.js (like pdf.js's defaults/pref file).
# Sign-in compatibility under Total Cookie Protection, the way desktop Firefox handles OAuth pop-ups:
# - window_open heuristic: when a page opens a pop-up after a tap (signInWithPopup, "Continue with Google"),
#   that pop-up's site gets storage access in the page's iframes, so the sign-in result reaches the page.
# - Firebase Auth's own handler domain (<project>.firebaseapp.com) is exempt from storage partitioning as a
#   third party: its iframe and its pop-up/redirect page must share storage, or sign-in never finishes.
# Protection stays on for everything else.
NEXA_PREFS = (LICENCE.replace('# ', '// ').replace('#', '//') +
    'pref("privacy.restrict3rdpartystorage.heuristic.window_open", true);\n'
    'pref("privacy.restrict3rdpartystorage.skip_list", "*,https://*.firebaseapp.com");\n')
NEXA_PREFS_PATH = 'defaults/pref/nexa-prefs.js'


def rebrand_omni(raw):
    src = zipfile.ZipFile(io.BytesIO(raw)); out = io.BytesIO(); n = 0
    with zipfile.ZipFile(out, 'w') as dst:
        for info in src.infolist():
            data = src.read(info)
            new = new_content(info.filename, data)
            if new is not None and new != data: data = new; n += 1
            zi = zipfile.ZipInfo(info.filename, info.date_time)
            zi.compress_type, zi.external_attr = info.compress_type, info.external_attr
            dst.writestr(zi, data)
        if NEXA_PREFS_PATH in src.namelist():
            pass
        else:
            zi = zipfile.ZipInfo(NEXA_PREFS_PATH, (2010, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            dst.writestr(zi, NEXA_PREFS.encode()); n += 1
    return out.getvalue(), n


def rebrand_apk(path):
    src = zipfile.ZipFile(path)
    omni, n = rebrand_omni(src.read('assets/omni.ja'))
    if n == 0:
        print(f'{path}: omni.ja already Nexa'); return
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix='.apk'); os.close(fd)
    with zipfile.ZipFile(tmp, 'w') as dst:
        for info in src.infolist():
            zi = zipfile.ZipInfo(info.filename, info.date_time)
            zi.compress_type, zi.external_attr = info.compress_type, info.external_attr
            dst.writestr(zi, omni if info.filename == 'assets/omni.ja' else src.read(info))
    src.close(); shutil.move(tmp, path)
    print(f'{path}: {n} branding files in omni.ja changed')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    ICONS = {32: icon(32), 64: icon(64), 'about': about_png()}
    for a in sys.argv[1:]: rebrand_apk(a)
