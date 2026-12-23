# What Nexa Browser 2.x sends, and to whom

Removed or switched off (patch 0001 and later):

| Firefox component | State in Nexa Browser |
|---|---|
| Glean telemetry, daily usage ping, marketing telemetry | off, cannot be turned on; upload URL points to 127.0.0.1 |
| Crash reporting / Sentry upload | off (no token, CRASH_REPORTING=false) |
| Adjust install attribution | off (no token) |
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
