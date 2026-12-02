# Keemti Jewels: "In the Press" redesign (preview)

A preview of a new design for https://keemtijewels.com/pages/in-the-press.

The page is a copy of the live page with only the press section replaced, so the header, navigation, footer, fonts and colours come straight from the live theme.

- `index.html`: the built page
- `clippings/`: 21 newspaper clippings from Twain Communications' launch coverage
- `build.py`: rebuilds `index.html` from `data/press.html` (live page snapshot) and `data/coverage.json`

The Instagram feed block is hidden on this preview because it only loads on keemtijewels.com. The preview is set to `noindex`.

## Publisher curation
Online and national links are vetted with DataForSEO (`data/publisher_scores.json`): kept when domain rank is 45+ and spam score is 20 or below, with editorial overrides (Dailyhunt dropped as an aggregator, republicnewstoday.com dropped as a lookalike, MissMalini, Luxebook and the client's existing trade titles kept). Copies of the same syndicated release are folded into one card under "Also in". The kept list is `data/curated.json`.

Listicles and sponsored placements (gifting guides, "promotion" URLs, one-brand-of-many mentions) are left out; only pieces where Keemti is the subject or its founder is quoted are kept. Publisher logos for the added cards are in `logos/`.

## Preview loading screen
A short branded loading screen covers the page until the Adobe Fonts and page assets have loaded (4 s at most). It is preview-only:
- It is injected into `<head>` by `build.py`, outside the press section, so copying the section markup does not bring it along.
- It checks the hostname and does nothing on keemtijewels.com, *.myshopify.com, *.shopifypreview.com or inside the Shopify theme editor.
