# GearPick — Zero-Stock Storefront

A single-file static storefront: a zero-stock global curation catalogue. Five doors — tech & gear,
home & living, beauty & health, outdoor & sports, digital & AI kits — all built the same way: the
sixteen products people search for, the numbers that decide the purchase, the price with the date we
checked it, and a plain "skip it if". No inventory, no shipping, no returns.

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
| Hero + category shortlists | — | KR/EN, dark/light, sticky header, 16 picks |
| Operating principle | `#principle` | Track A / Track B, the three revenue engines, what we refuse to list |
| Category doors | `#categories` | Tech / Home / Beauty & health / Outdoor & sports / Digital |
| Tech & gear | `#tech` | ANKER A1903, SONY WH-1000XM6, Samsung T9 2TB — 3 picks (01) |
| Home & living | `#home` | Qrevo L Pro, LG AS186HWWA, Philips HD9880, De'Longhi EC685, Dyson PH2 — 5 picks (02) |
| Beauty & health | `#beauty` | Dyson Airwrap i.d., Medicube Booster Pro, InBody H40NWi — 3 picks (03) |
| Power station comparison | `#compare` | BLUETTI AC180 / EcoFlow DELTA 3 Plus / Anker SOLIX C1000 Gen 2 (US 120V), plus the Korean 220V DELTA 3 Plus and a purchase checklist (04) |
| Camping | `#camping` | Fit checklist + Snow Peak Landlock, Helinox Chair One, 2 slots under review |
| MTB | `#mtb` | Garmin Edge 540 + brake fit checklist + 1 slot under review |
| Golf | `#golf` | Bushnell Tour V6 Non-Slope + tier guide + 2 slots under review |
| Digital kits | `#digital` | 3 kits + bundle, preview modal, free-sample links, consent-gated checkout (05) |
| Affiliate disclosure | `#disclosure` | Amazon Associates / Coupang Partners / AliExpress statements (06) |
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
| `tech-usbc-charger-140w` | ANKER 150W Prime A1903 |
| `tech-anc-headphones` | SONY WH-1000XM6 |
| `tech-portable-ssd-2tb` | Samsung Portable SSD T9 2TB |
| `home-robot-vacuum` | Roborock Qrevo L Pro |
| `home-air-purifier` | LG PuriCare 360 AS186HWWA |
| `home-airfryer` | Philips 7000 XXL HD9880/90 |
| `home-espresso-machine` | De'Longhi Dedica EC685 |
| `home-humidifier` | Dyson Purifier Humidify+Cool PH2 |
| `beauty-airwrap` | Dyson Airwrap i.d. HS08 |
| `beauty-medicube` | Medicube AGE-R Booster Pro |
| `health-inbody` | InBody Dial H40NWi |
| `power-bluetti-ac180` | BLUETTI AC180 (link held — no stock) |
| `power-ecoflow-delta3plus` | EcoFlow DELTA 3 Plus (US 120V) |
| `power-ecoflow-delta3plus-kr` | EcoFlow DELTA 3 Plus (Korean 220V) |
| `power-anker-solix-c1000-g2` | Anker SOLIX C1000 Gen 2 |
| `camp-shelter-ultralight-2p` | 2P backpacking shelter (under review) |
| `camp-shelter-carcamp-34p` | Snow Peak Landlock TP-671IV |
| `camp-chair-helinox` | Helinox Chair One |
| `camp-tarp-allseason` | All-season tarp (under review) |
| `mtb-brakes-4piston` | Hydraulic disc brakes (under review) |
| `mtb-computer-gps` | Garmin Edge 540 |
| `golf-rangefinder-entry` | Entry rangefinder (under review) |
| `golf-rangefinder-mid` | Bushnell Tour V6 Non-Slope |
| `golf-rangefinder-premium` | Premium rangefinder (under review) |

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

Korean prices are the lowest listing we found on Danawa or Enuri on the date shown on each card,
together with the seller count behind that price; the 1kWh power-station table uses US list prices
for 120V models so three models can be compared on one basis, and the Korean 220V unit is priced
separately underneath it. Never compare a US price with a KR price, and never show a price without
the date it was checked. Specs come from manufacturer pages; anything a maker does not publish is
written as "not specified by maker" rather than guessed.

## Free samples

`samples/` holds the free sample PDFs served by the preview and consent dialogs, and by the
`SAMPLES` map in `index.html`: `Finance_FCST_Sample.pdf` (4 pages — model structure, base-case first
three months, one-page plan example, purchase address), `AI_Prompt_Kit_Sample.pdf` (9 pages), and
`Outdoor_Planner_Sample.pdf` (5 pages). Every sample ends on a purchase page: the Gumroad address of
that kit and the store's `/digital/` page, both as clickable links whose full URL is also printed so
a paper copy keeps them. Those addresses live at the top of each sample builder
(`GUMROAD`/`BUNDLE`/`STORE`), so change them there and rebuild rather than editing a PDF by hand.
Paid product files are **never** committed — `products/` is in `.gitignore`.
