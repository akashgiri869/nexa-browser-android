"""Generate the crash-annotation sources and the web-compatibility add-on files an artifact-mode Fenix build needs (normally made by a full
`mach build`): toolkit/crashreporter/annotations/validated.yaml and lib-crash's CrashReport.kt in the objdir.
usage: ./mach python <this file> <topsrcdir> <topobjdir>"""
import os, sys
src, obj = sys.argv[1:3]
ann = os.path.join(src, 'toolkit/crashreporter/annotations')
sys.path.insert(0, ann)
import load, generate  # noqa: E402  (Mozilla's own generator scripts)
yml = os.path.join(obj, 'toolkit/crashreporter/annotations/validated.yaml')
os.makedirs(os.path.dirname(yml), exist_ok=True)
with open(yml, 'w') as f:
    load.main(f)
kt = os.path.join(obj, 'mobile/android/android-components/components/lib/crash/src/main/java/mozilla/components/lib/crash/service/CrashReport.kt')
os.makedirs(os.path.dirname(kt), exist_ok=True)
with open(kt, 'w') as f:
    generate.main(f, yml)
print('generated', kt)

# Web-compatibility add-on: run.js and injections/generated/* (mobile/android/moz.build,
# GenerateWebCompatAddonFiles), read by feature-webcompat from <objdir>/mobile/android/webcompat_addon_generated_files.
wc = os.path.join(src, 'browser/extensions/webcompat')
sys.path.insert(0, wc)
ns = {}
exec(open(os.path.join(wc, 'preprocessed_intervention_files.mozbuild')).read(), ns)
import codegen  # noqa: E402  (Mozilla's own generator script)
out = os.path.join(obj, 'mobile/android/webcompat_addon_generated_files/run.js')
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, 'w') as f:
    codegen.generate_run_js_and_files(f, os.path.join(wc, 'run.js'), os.path.join(wc, 'data/interventions'),
                                      os.path.join(wc, 'codegen.py'), *ns['preprocessed_intervention_files'])
print('generated', out, len(ns['preprocessed_intervention_files']), 'intervention files')
