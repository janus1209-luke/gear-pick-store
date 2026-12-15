# GearPick — Zero-Stock Storefront

A single-file static storefront: a zero-stock global curation catalogue. Five categories — tech & gear,
home & living, outdoor & sports, digital & AI kits — all built the same way: the products people search
for, the numbers that decide the purchase, and a plain "skip it if". No inventory, no shipping, no returns.

**Live:** https://janus1209-luke.github.io/gear-pick-store/
**Stack:** one `index.html` — no build step, no framework, no external CDN, no analytics.
**License:** content and code © the repository owner. Product names and trademarks belong to their owners.

---

## The rule this store is built on: zero inventory, zero returns

| Track | What it is | Who owns the risk |
|---|---|---|
| **A — Affiliate curation** | Physical gear (power stations, shelters, MTB parts, rangefinders) is sold by the retailer. This site only sends the buyer. | The retailer owns stock, shipping, warranty and returns. This repo holds no inventory and receives no returns. |
| **B — Digital kits** | Our own templates and prompts, delivered as instant downloads. | Unlimited copies, no shipping. Returns are prevented by a full contents preview, a free sample, and a withdrawal-limit notice shown before payment. |

Consequences that shape every page here:

- We never list apparel, footwear, sleeping bags, used goods or pre-orders — the categories that generate returns.
- The price the buyer pays is identical with or without an affiliate link. Commission comes from the retailer's margin.
- Digital products show **contents + free sample + withdrawal limit** before the buy button. Legally required in Korea (E-Commerce Act Art. 17(2)5 and Art. 17(6)); good practice everywhere.

---

## Repository layout

```
/
├── index.html        The entire storefront: markup, CSS, JS, JSON-LD
├── README.md         This file
├── CLAUDE_BRIEF.md   Handoff brief for continuing SEO, copy and template work
└── deploy.sh         Publishes main → gh-pages (see Deploy below)
```

`index.html` contains:

| Section | Anchor | Notes |
|---|---|---|
| Hero + category shortlists | — | KR/EN, dark/light, sticky header |
| Operating principle | `#principle` | Track A / Track B, what we refuse to list |
| Category doors | `#categories` | Tech & gear / Home & living / Outdoor & sports / Digital & AI kits |
| Tech & gear | `#tech` | Charger, ANC headphones, portable SSD — 3 slots, checks per slot |
| Home & living | `#home` | Robot vacuum, air purifier, espresso — 3 slots, consumable cost first |
| Power station comparison | `#compare` | BLUETTI AC180 / EcoFlow DELTA 3 Plus / Anker SOLIX C1000 Gen 2 (Outdoor & sports 03) |
| Camping shelters | `#camping` | Fit checklist + 3 affiliate slots (04) |
| MTB brakes & computers | `#mtb` | Compatibility checklists + 2 slots (05) |
| Golf rangefinders | `#golf` | 3 tier slots (06) |
| Digital kits | `#digital` | 3 kits + bundle, preview modal, consent-gated checkout (07) |
| Affiliate disclosure | `#disclosure` | Amazon Associates / Coupang Partners / AliExpress statements (08) |
| FAQ | `#faq` | Mirrored in FAQPage JSON-LD |

### Affiliate slots

Every outbound commercial link is a placeholder carrying a stable name:

```html
<a href="#" data-affiliate-slot="power-bluetti-ac180" rel="sponsored nofollow noopener" target="_blank">
```

Until a real URL is set, clicking shows a "not connected yet" notice instead of navigating.
To go live, replace `href="#"` with the tracked URL and keep the slot name unchanged.

| Slot | Product type |
|---|---|
| `tech-usbc-charger-140w` | 140W USB-C PD charger |
| `tech-anc-headphones` | Noise-cancelling headphones |
| `tech-portable-ssd-2tb` | 2TB portable SSD |
| `home-robot-vacuum` | Robot vacuum |
| `home-air-purifier` | Air purifier |
| `home-espresso-machine` | Espresso machine |
| `power-bluetti-ac180` | BLUETTI AC180 |
| `power-ecoflow-delta3plus` | EcoFlow DELTA 3 Plus |
| `power-anker-solix-c1000-g2` | Anker SOLIX C1000 Gen 2 |
| `camp-shelter-ultralight-2p` | 2P backpacking shelter |
| `camp-shelter-carcamp-34p` | 3–4P car-camp tent |
| `camp-tarp-allseason` | All-season tarp |
| `mtb-brakes-4piston` | Hydraulic disc brakes |
| `mtb-computer-gps` | GPS bike computer |
| `golf-rangefinder-entry` | Entry rangefinder |
| `golf-rangefinder-mid` | Mid rangefinder |
| `golf-rangefinder-premium` | Premium rangefinder |

Digital products use `data-buy="finance|ai|outdoor|bundle"` and `data-preview="…"` instead, so
checkout links are wired in one place: the `CHECKOUT` map beside the `#checkoutBtn` handler.
The finance kit is live at https://janusphere2.gumroad.com/l/finance-fcst-kit; a kit with no entry
in the map keeps the "not connected yet" notice.

---

## Local preview

No server needed — open the file:

```bash
open index.html            # macOS
```

A local server is closer to production (query strings, `?lang=ko`):

```bash
python3 -m http.server 8000
# http://localhost:8000/
```

## Editing conventions

1. **No external requests.** No CDN fonts, no analytics, no third-party JS. Everything inline.
2. **Bilingual by markup, not by JavaScript.** Every translatable string exists twice in the HTML:
   `<span class="lang-en">…</span><span class="lang-ko">…</span>`. CSS shows one based on
   `<html data-lang>`. This keeps both languages in the served HTML for crawlers and keeps the
   page readable with JS disabled.
3. **Facts carry a date.** Any price or spec shown must sit next to a "checked <month year>" note.
4. **Affiliate links** always carry `rel="sponsored nofollow noopener"` and `target="_blank"`.
5. **Disclosure is never removed.** The Amazon Associates statement and the Coupang Partners
   sentence are required by those programs' terms.

## Deploy

GitHub Pages is live: **https://janus1209-luke.github.io/gear-pick-store/** (status `built`).

Pages currently serves the **`gh-pages`** branch, because that is how the site was first enabled.
`main` is the source of truth, so publish a change with:

```bash
./deploy.sh          # pushes main → gh-pages (force, same tree)
```

To drop the extra branch later: GitHub → Settings → Pages → Source → *Deploy from a branch* →
`main` / `/`, then delete `gh-pages` and `deploy.sh`.

Check the live state:

```bash
gh api /repos/janus1209-luke/gear-pick-store/pages --jq '.status, .source.branch'
curl -sI https://janus1209-luke.github.io/gear-pick-store/ | head -1
```

If a custom domain is added later, update `canonical`, the three `hreflang` links, `og:url` and
the `@id`/`url` fields in the JSON-LD block at the bottom of `index.html`.

## Data accuracy

Specs were compiled from manufacturer pages (BLUETTI, EcoFlow, Anker) in December 2026.
Prices are US list prices for 120V models and move with promotions. Korean 220V units are sold at
different prices through different channels — never compare a US price with a KR price.
