#!/usr/bin/env python3
"""Nexa Browser rebrand, applied to a Firefox for Android tree after patches/ (idempotent).
usage: rebrand.py <firefox-source-root>
- package com.nexasoft.nexabrowser for the release build type;
- app name, launcher icons, logos, wordmarks and fox illustrations -> Nexa artwork (branding/);
- "Firefox" / "Mozilla" in user-visible strings of every locale -> "Nexa" / "NexaSoft"
  (licence names and web addresses are left as they are);
- the About text."""
import glob, os, re, shutil, sys
root = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__))
brand = os.path.join(here, '..', 'branding')
fenix = os.path.join(root, 'mobile/android/fenix/app')
ac = os.path.join(root, 'mobile/android/android-components/components')
changed = {'files': 0, 'strings': 0, 'drawables': 0}

def sub_file(path, pairs, must=True):
    s = open(path, encoding='utf-8').read(); o = s
    for a, b in pairs:
        if a not in s and b in s: continue          # already applied
        if must and a not in s: sys.exit(f'{path}: not found: {a[:70]}')
        s = s.replace(a, b)
    if s != o: open(path, 'w', encoding='utf-8').write(s); changed['files'] += 1

# 1. package name and app name
sub_file(f'{fenix}/build.gradle', [('applicationId "org.mozilla"', 'applicationId "com.nexasoft"'),
                                   ('applicationIdSuffix ".firefox"\n', 'applicationIdSuffix ".nexabrowser"\n'),
                                   # internal links (nexabrowser://settings), so a Firefox on the same phone never answers ours
                                   ('applicationIdSuffix ".nexabrowser"\n            def deepLinkSchemeValue = "fenix"',
                                    'applicationIdSuffix ".nexabrowser"\n            def deepLinkSchemeValue = "nexabrowser"')])
sub_file(f'{fenix}/src/release/res/xml/shortcuts.xml', [('android:targetPackage="org.mozilla.firefox"', 'android:targetPackage="com.nexasoft.nexabrowser"')])
for p in glob.glob(f'{fenix}/src/*/res/values/static_strings.xml'):
    s = open(p, encoding='utf-8').read()
    s2 = re.sub(r'(<string name="app_name"[^>]*>)[^<]*(</string>)', r'\1Nexa Browser\2', s)
    s2 = re.sub(r'(<string name="firefox"[^>]*>)[^<]*(</string>)', r'\1Nexa\2', s2)
    if s2 != s: open(p, 'w', encoding='utf-8').write(s2); changed['files'] += 1
sub_file(f'{fenix}/src/release/res/values/colors.xml',
         [('<color name="ic_launcher_background">@color/photonInk80</color>', '<color name="ic_launcher_background">#0B0F1A</color>')])

# 2. artwork: every launcher foreground/monochrome, every logo/wordmark/fox/firefox/mozilla drawable
def put(src_name, dst_dir, dst_base):
    for old in glob.glob(os.path.join(dst_dir, dst_base + '.*')): os.remove(old)
    shutil.copyfile(os.path.join(brand, src_name), os.path.join(dst_dir, dst_base + '.xml')); changed['drawables'] += 1
res_dirs = glob.glob(f'{fenix}/src/*/res') + glob.glob(f'{ac}/**/src/main/res', recursive=True)
# names that artwork pass 2 (further down) gives their own Nexa artwork
ART_NAMES = re.compile(r'^(ic_splash_logo|ic_status_logo|mozac_ic_logo_firefox_24|mozac_lib_crash_notification|illustration_fox.*|'
                       r'firefox_as_default_banner_illustration|firefox_pictorgram.*)$')
NAMED = re.compile(r'(firefox|(^|_)fox(_|$)|mozilla|wordmark|fenix_logo|fenix_search_widget|logo_firefox)', re.I)
for res in res_dirs:
    for d in glob.glob(os.path.join(res, 'drawable*')) + glob.glob(os.path.join(res, 'mipmap*')):
        for f in sorted(os.listdir(d)):
            base, ext = os.path.splitext(f)
            if ext not in ('.xml', '.webp', '.png'): continue
            if os.path.basename(d).startswith('mipmap'):
                if ext in ('.webp', '.png') and base.startswith('ic_launcher'):
                    os.remove(os.path.join(d, f)); changed['drawables'] += 1   # minSdk 26: adaptive icons only
                continue
            if base.startswith('ic_launcher') and 'foreground' in base:
                put('ic_launcher_foreground.xml', d, base)
            elif base == 'ic_launcher_monochrome':
                put('ic_launcher_monochrome.xml', d, base)
            elif base in ('ic_wordmark_text_normal', 'ic_wordmark_text_private', 'ic_logo_wordmark_normal', 'ic_logo_wordmark_private'):
                if os.path.basename(d) == 'drawable-night' and ext == '.xml' and '<inset' in open(os.path.join(d, f)).read():
                    continue   # upstream's night alias to the private variant
                put(base + '.xml', d, base)
            elif NAMED.search(base) and ext in ('.xml', '.webp', '.png') and not ART_NAMES.match(base):
                p = os.path.join(d, f)
                if ext == '.xml' and re.search(r'<(animated-vector|selector|layer-list|inset|level-list|animation-list)', open(p, encoding='utf-8').read()):
                    continue   # containers point at other drawables, which are replaced themselves
                put('nexa_mark.xml', d, base)
# the launcher icons (all mipmap-anydpi variants) must exist as adaptive icons
anyd = f'{fenix}/src/main/res/mipmap-anydpi'
for n in ('ic_launcher', 'ic_launcher_round'):
    p = os.path.join(anyd, n + '.xml')
    if not os.path.exists(p):
        open(p, 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <background android:drawable="@color/ic_launcher_background"/>\n    <foreground android:drawable="@drawable/ic_launcher_foreground"/>\n'
            '    <monochrome android:drawable="@drawable/ic_launcher_monochrome"/>\n</adaptive-icon>\n'); changed['files'] += 1

# 2b. colours: Mozilla's violet accent -> Nexa blue (#3B82F6 family), in the Kotlin and XML palettes
NEXA_BLUE = {'0': 'EFF6FF', '05': 'EFF6FF', '10': 'DBEAFE', '20': 'BFDBFE', '30': '93C5FD', '40': '60A5FA',
             '50': '3B82F6', '60': '2563EB', '70': '1D4ED8', '80': '1E40AF', '90': '1E3A8A'}
cols = os.path.join(ac, 'ui/colors/src/main')
for p in glob.glob(f'{cols}/java/**/*Colors.kt', recursive=True):
    s0 = open(p, encoding='utf-8').read()
    s1 = re.sub(r'(val Violet(\d+)(?:A\d+)? = Color\(0x)([0-9A-Fa-f]{2})[0-9A-Fa-f]{6}\)', lambda m: f"{m.group(1)}{m.group(3)}{NEXA_BLUE.get(m.group(2), '3B82F6')})", s0)
    if s1 != s0: open(p, 'w', encoding='utf-8').write(s1); changed['files'] += 1
for p in glob.glob(f'{cols}/res/values/*colors.xml'):
    s0 = open(p, encoding='utf-8').read()
    # keeps each colour's alpha byte (photonViolet50A32 stays 32% transparent)
    s1 = re.sub(r'(<color name="(?:nova|photon)Violet(\d+)(?:A\d+)?">#)([0-9A-Fa-f]{2})[0-9A-Fa-f]{6}(</color>)', lambda m: f"{m.group(1)}{m.group(3)}{NEXA_BLUE.get(m.group(2), '3B82F6')}{m.group(4)}", s0, flags=re.I)
    if s1 != s0: open(p, 'w', encoding='utf-8').write(s1); changed['files'] += 1

# 3. strings in every locale
KEEP = re.compile(r'(https?://\S+|[\w.-]+\.(?:org|com|net)\b[\w/.-]*|Mozilla Public License|Mozilla Foundation)')
def rebrand_text(t):
    parts = KEEP.split(t); out = []
    for i, part in enumerate(parts):
        if i % 2 == 1: out.append(part); continue
        part = re.sub(r'Mozilla (accounts?|account)', lambda m: 'Nexa ' + m.group(1), part)
        part = re.sub(r'Firefox (Browser|Focus|Nightly|Beta|for Android)', 'Nexa Browser', part)
        # the add-on blocklist is Mozilla's: say "the add-on policies", never claim them as ours
        part = re.sub(r"Mozilla[’']s policies", 'the add-on policies', part)
        part = part.replace('Google Lens', 'Nexa Lens')
        part = part.replace('Firefox', 'Nexa').replace('Mozilla', 'NexaSoft').replace('Pocket', 'Discover')
        out.append(part)
    return ''.join(out)
STR = re.compile(r'(<string\b[^>]*>)(.*?)(</string>)|(<item\b[^>]*>)(.*?)(</item>)', re.S)
for p in glob.glob(f'{fenix}/src/main/res/values*/*strings.xml') + glob.glob(f'{ac}/**/res/values*/*strings.xml', recursive=True):
    s = open(p, encoding='utf-8').read()
    def fix(m):
        o, body, c = (m.group(1), m.group(2), m.group(3)) if m.group(1) else (m.group(4), m.group(5), m.group(6))
        nb = rebrand_text(body)
        if nb != body: changed['strings'] += 1
        return o + nb + c
    s2 = STR.sub(fix, s)
    if s2 != s: open(p, 'w', encoding='utf-8').write(s2); changed['files'] += 1
# About: who makes it and where its source is (every locale gets the English text until translated)
for p in glob.glob(f'{fenix}/src/main/res/values*/strings.xml'):
    s = open(p, encoding='utf-8').read()
    s2 = re.sub(r'(<string name="about_content"[^>]*>)[^<]*(</string>)',
                r'\1%1$s is made by NexaSoft from open-source code under the Mozilla Public License 2.0. Source code: github.com/akashgiri869/nexa-browser-android\2', s)
    if s2 != s: open(p, 'w', encoding='utf-8').write(s2); changed['files'] += 1
# Onboarding background: Mozilla's pink/purple wave becomes Nexa's blues (light) and navy (night)
ONBOARDING = {
    'drawable': {'EEAEFC': 'BFDBFE', 'F5D4F5': 'DBEAFE', 'FAECF1': 'EFF6FF', 'FCEEDE': 'F1F5F9', 'FCF5F0': 'F8FAFC'},
    'drawable-night': {'210340': '0B0F1A', '29074C': '0F172A', '3E126D': '1E3A8A', '541D8F': '1D4ED8'},
}
for d, cmap in ONBOARDING.items():
    p = f'{fenix}/src/main/res/{d}/nova_onboarding_background.xml'
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8').read()
    s2 = re.sub(r'#(FF)?([0-9A-Fa-f]{6})\b', lambda m: '#' + (m.group(1) or '') + cmap.get(m.group(2).upper(), m.group(2)), s)
    if s2 != s: open(p, 'w', encoding='utf-8').write(s2); changed['files'] += 1
# Artwork, pass 2 (2026-12-24 audit): splash, status-bar/notification icons and every fox ("Kit") or Firefox
# illustration become Nexa artwork. All density variants (webp/png/xml, -night too) of a name are removed first.
RES_DIRS = [f'{fenix}/src/main/res', f'{fenix}/src/release/res', f'{fenix}/longfox/src/main/res'] + \
    glob.glob(f'{ac}/*/*/src/main/res')
ART = [
    (re.compile(r'^ic_splash_logo$'), 'nexa_splash.xml'),
    (re.compile(r'^(ic_status_logo|mozac_ic_logo_firefox_24|mozac_lib_crash_notification)$'), 'nexa_status.xml'),
    (re.compile(r'^(kit_.+|ic_kit_.+|mozac_ic_kit_tab_groups.*|nova_onboarding_(?!background$).+|ic_onboarding_.+|'
                r'fenix_error_\d+|illustration_fox.*|firefox_as_default_banner_illustration|firefox_pictorgram.*)$'), 'nexa_illustration.xml'),
]
art_done = 0
for res in RES_DIRS:
    for f in glob.glob(f'{res}/drawable*/*'):
        name = os.path.basename(f).split('.')[0]
        for rx, art in ART:
            if rx.match(name):
                dst = f'{res}/drawable/{name}.xml'
                want = open(f'{brand}/{art}', encoding='utf-8').read()
                if f == dst and open(f, encoding='utf-8').read() == want: break
                if f != dst: os.remove(f)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                open(dst, 'w', encoding='utf-8').write(want); art_done += 1
                break
changed['drawables'] += art_done
# Splash background: Nexa navy in light and dark mode (white N, orange and blue bars on top)
for d in ('values', 'values-night'):
    sub_file(f'{fenix}/src/main/res/{d}/colors.xml',
             [(m, '<color name="fx_mobile_splashscreen_background">#0B0F1A</color>')
              for m in re.findall(r'<color name="fx_mobile_splashscreen_background">#[0-9A-Fa-f]+</color>',
                                  open(f'{fenix}/src/main/res/{d}/colors.xml', encoding='utf-8').read())], must=False)
print('rebrand:', changed)
