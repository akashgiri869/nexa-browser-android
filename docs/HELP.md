# Nexa Browser help

Nexa Browser for Android is made by NexaSoft from Firefox's open-source code (Mozilla Public License 2.0).
The "Learn more" and "Help" links in the app open this page. Downloads and release notes:
[browser.nexamail.in/apps](https://browser.nexamail.in/apps/). Questions about Nexa Search:
[search.nexamail.in/help](https://search.nexamail.in/help).

## Search

Nexa Search is the browser's only built-in search engine. To use another one, open **Settings > Search >
Default search engine > Add search engine** and enter its search address with `%s` where the words go.
Search suggestions come from Nexa Search only, while suggestions are on (Settings > Search). The browser
shows no trending searches.

## Sign in with Nexa and sync

**Settings > Sign in with Nexa** syncs bookmarks, history, open tabs and passwords with your Nexa account.
Passwords are end-to-end encrypted with a passphrase that only you know. NexaSoft cannot read them, and it
cannot recover the passphrase. The browser has no Mozilla account or Firefox Sync.

## Private browsing

Private tabs keep no history, cookies or form data after you close them. They do not hide you from the
sites you visit, your network or your internet provider.

## Tracking protection

Enhanced Tracking Protection blocks trackers, cross-site cookies, cryptominers and fingerprinters. Choose
Standard or Strict, or set your own rules, in **Settings > Enhanced Tracking Protection**. To turn it off
for one site, tap the shield in the address bar. Total Cookie Protection keeps every site's cookies
separate. SmartBlock puts stand-ins in place of some blocked scripts so that pages still work.

## Dangerous sites

The browser warns before it opens a known dangerous site. It downloads a list of short hash prefixes from
Nexa Search. When a site's prefix matches, it sends only that prefix (never the address) to check. See
[SAFE-BROWSING.md](SAFE-BROWSING.md).

### Signing in with Google or Firebase

Total Cookie Protection gives each site's embedded parts their own storage. Some sign-in flows need a
small exception, as in desktop Firefox, so that the sign-in pop-up can hand its result back to the page:
- when a page opens a sign-in pop-up after you tap a button, that pop-up's site may use its own storage
  inside the page;
- Firebase sign-in pages (`<project>.firebaseapp.com`) keep their usual storage when they are embedded,
  because Firebase's helper frame and sign-in page must share it.

Protection stays on for everything else.

## HTTPS-Only mode

When HTTPS-Only mode is on, the browser always uses an encrypted connection and asks before it opens a
site that has none. Find it in **Settings > Privacy and security > HTTPS-Only mode**.

## DNS over HTTPS

DNS over HTTPS encrypts the lookup of site names. You can pick a provider, or keep your network's own
setting, in **Settings > Privacy and security > DNS over HTTPS**.

## Default browser

To open links from other apps in Nexa Browser, go to **Settings > Set as default browser**, or open
Android's **Settings > Apps > Default apps > Browser app** and choose Nexa Browser.

## Send tabs to your devices

When you are signed in with Nexa, **Settings > Sign in with Nexa** lists the tabs open on your other
devices under "Tabs on your other devices". Tap one to open it.

## Translations

Page translation runs on the phone. The language models are downloaded once and kept on the phone, and
the page's text is never sent anywhere to be translated.

## Add-ons

You can install add-ons from addons.mozilla.org in **Settings > Add-ons**. Each add-on asks for its
permissions before it is installed. You can change optional permissions later in the add-on's settings.
See [ADD-ONS.md](ADD-ONS.md).

## Data collection and crash reports

Nexa Browser collects no usage data and has no telemetry, studies, experiments or marketing data. The
crash reporter is removed, so crashes stay on the phone. See [PRIVACY.md](PRIVACY.md).

## Updates

The browser checks [releases.nexamail.in](https://releases.nexamail.in/nexa-browser/android/channel/v2.json)
every 12 hours and tells you when a new version is ready to download.

## Your rights and the licence

Nexa Browser is free and open-source software under the Mozilla Public License 2.0. You can read, change
and share its source code at
[github.com/akashgiri869/nexa-browser-android](https://github.com/akashgiri869/nexa-browser-android). The
licence and notices are in [LICENSE-COMPLIANCE.md](LICENSE-COMPLIANCE.md). "Firefox" and "Mozilla" are
trademarks of the Mozilla Foundation. Nexa Browser is not a Mozilla product.
