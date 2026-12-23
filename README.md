# Nexa Browser for Android (2.x)

Nexa Browser 2.x is a modified version of Mozilla's Firefox for Android (Fenix) on GeckoView.
It is **not** made, endorsed or supported by Mozilla. "Firefox" and "Mozilla" are trademarks of
the Mozilla Foundation; this project does not use them for its product.

- Upstream: https://github.com/mozilla-firefox/firefox (`mobile/android/fenix`), release tags
  `FIREFOX-ANDROID_<version>_RELEASE`.
- Engine: the unmodified release GeckoView from https://maven.mozilla.org (we never compile Gecko).
- Licence: Mozilla Public License 2.0 (see `LICENSE`, and `about:license` in the app).

## What is here

| Path | What |
|---|---|
| `UPSTREAM` | the exact upstream tag and GeckoView version this release is built from |
| `patches/` | our changes, as a numbered patch series applied on top of the upstream tag |
| `branding/` | Nexa name, logo and colours (our own work) |
| `scripts/` | fetch, apply, build (night window with memory guard), monthly update |
| `docs/` | privacy, remaining network services, licence compliance, Safe Browsing |

The signing key, passwords and server secrets are never in this repository.

## Build

```sh
scripts/fetch-upstream.sh        # checks out the tag in UPSTREAM
scripts/apply-patches.sh         # applies patches/*.patch
scripts/build.sh                 # assembleRelease, unsigned APKs per ABI and universal
```
