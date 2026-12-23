# What Nexa Browser 2.x sends, and to whom

Removed or switched off (patches 0001 and 0010):

| Firefox component | State in Nexa Browser |
|---|---|
| Glean telemetry, daily usage ping, marketing telemetry | off, cannot be turned on; upload URL points to 127.0.0.1 |
| Crash reporting: Sentry and Mozilla Socorro upload | removed from the build (Sentry SDK and lib-crash-sentry gone); the crash reporter is off, crashes stay on the phone |
| Adjust install attribution | removed from the build (SDK, its services, preinstall receiver and permission gone) |
| Settings > Data collection | hidden, and not listed in settings search: there is nothing to collect |
| Nimbus experiments | no server; no experiments are downloaded |
| Pocket / Merino stories, sponsored stories, Contile sponsored shortcuts | replaced by Nexa Discover; sponsored off |
| Firefox Suggest, sponsored suggestions | off |
| Mozilla accounts and Sync | hidden; replaced by Sign in with Nexa |
| Firebase push | removed |
| Mozilla image CDN for stories | not used; images load from the publisher |
| Google Lens | replaced by Nexa Lens (search.nexamail.in/api/lens) |

Kept, because they protect the person (Mozilla servers, no personal data sent):

- **Remote Settings** (firefox.settings.services.mozilla.com): security data such as CRLite certificate
  revocation, the add-on blocklist, tracking-protection lists, and Firefox's built-in search configuration.
- **Add-ons** (addons.mozilla.org): only when the person opens the add-ons screen or installs one.

Nexa services (search.nexamail.in, releases.nexamail.in):

- Search and suggestions (what you type into the address bar, when suggestions are on).
- Dangerous-site list: the browser downloads hash prefixes; for a site whose hash prefix matches, it asks
  with the prefix only (never the address). See SAFE-BROWSING.md.
- Discover stories (language only), Nexa Lens (the image, when you use Lens).
- Sign in with Nexa and sync (only when signed in); passwords are end-to-end encrypted with your passphrase.
- Update check: latest.json every 12 hours.

Still in the code but inert: Google Play install-referrer and advertising-ID libraries are used only by
Firefox's telemetry and marketing metrics, which are forced off (they cannot be turned on in Settings).
