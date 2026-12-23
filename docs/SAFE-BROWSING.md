# Dangerous sites

Nexa Browser 2.x does **not** use Google Safe Browsing (its free API is for non-commercial use,
and forks need their own key). Protection comes from:
- Nexa's own dangerous-site list (the same list as Nexa Browser 1.1, from search.nexamail.in), checked
  before each top-level navigation, with a warning page;
- Gecko's other protections: HTTPS-only mode option, certificate checks with CRLite revocation,
  the add-on blocklist, Enhanced Tracking Protection (Disconnect lists).

## For later: Google Web Risk (paid, commercial)
Prices from https://cloud.google.com/web-risk/pricing (checked 2026-12-23, USD, per month):
- Update API, `threatLists.computeDiff` (download the local hash lists): free at every volume.
- Update API, `hashes.search` (confirm a local match): $50 per 1,000 calls (1–100,000 calls).
- Lookup API, `uris.search`: first 100,000 calls free, then $0.50 per 1,000 calls (to 10 million).
A local-list design (computeDiff, plus hashes.search only on a hit) keeps calls low.
Using it needs a Google Cloud account with billing: a decision for the owner.
