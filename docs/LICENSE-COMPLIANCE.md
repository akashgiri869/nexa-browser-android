# MPL 2.0: what we publish and keep

Fenix, android-components and GeckoView are under the Mozilla Public License 2.0 (file-level copyleft).

We publish, for every released APK (tag `v<version>` in this repository):
1. The full source of every MPL-covered file we modified or added, i.e. the whole patch series in
   `patches/` plus the upstream tag it applies to (`UPSTREAM`). Applying the series to that tag gives
   exactly the source the APK was built from.
2. The build scripts in `scripts/` needed to reproduce the build.
3. For GeckoView (unmodified binary from maven.mozilla.org): the upstream tag above is its
   corresponding source; the app's About screen links to it.
4. A notice in the app (About > Source code) linking to this repository, and `about:license`
   with all upstream licence texts unchanged.

We keep: every MPL file header, `LICENSE`, the third-party licence list in `about:license`.
We remove: Mozilla and Firefox names, logos and wordmarks from the product (trademarks are not
licensed by the MPL, section 2.3). The "Firefox/<version>" token stays in the User-Agent string
for web compatibility; that is not use of the trademark as a product name.
Our own new files (Nexa branding images) are ours; new code files carry the MPL 2.0 header.
