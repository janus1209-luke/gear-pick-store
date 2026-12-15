# CLAUDE_BRIEF — GearPick storefront

You are continuing work on a **public** static storefront. Read this file, then `index.html`.
Everything here is public: never add personal data, account details, internal notes, or strategy
documents to this repository.

---

## 1. What this project is

A single-page, zero-inventory storefront with two revenue tracks:

- **Track A — affiliate curation.** Physical gear is sold by retailers (Amazon, Coupang, AliExpress,
  outdoor specialty stores). This site only sends buyers. No stock, no shipping, no returns.
- **Track B — own digital products.** Three instant-download kits (finance forecast, AI prompts,
  outdoor planner) with preview → free sample → consent-gated checkout.

Non-negotiable product rule: **only list products that do not create inventory or returns.**
No apparel, footwear, sleeping bags, used goods, pre-orders, or anything sized to a body.

## 2. Current state

| File | State |
|---|---|
| `index.html` | Complete, self-contained. KR/EN, dark/light, 11 affiliate slots as `href="#"`, digital checkout buttons wired to "not connected yet" notices |
| `README.md` | Public project doc |

Working: layout, i18n toggle, theme toggle, preview dialog, consent dialog (checkbox gates the
checkout button), FAQ, JSON-LD.
Not working yet by design: no real affiliate URLs, no checkout URL, no product files, no email
capture, no analytics.

## 3. Your role

You own **content depth and technical polish**. A human owns accounts, prices, publishing and any
outbound posting. Do not create accounts, do not send email, do not post to social platforms.

### Priority queue

**P0 — do not break**
- Keep the page working with JavaScript disabled (both languages in markup; CSS picks one).
- Keep every affiliate link `rel="sponsored nofollow noopener"`.
- Keep the affiliate disclosure section and the required Amazon / Coupang statements verbatim.
- Keep the withdrawal-limit notice in the consent dialog.

**P1 — SEO**
1. Add `Product` + `Offer` JSON-LD per kit (price, currency, availability) once prices are final.
2. Add `BreadcrumbList` only if the page is split into subpages.
3. Write a real `<meta name="description">` per language (currently one English description
   hard-coded; the Korean one is swapped by JS — put a static Korean description in the HTML and
   swap via JS only as an enhancement).
4. Produce `sitemap.xml` and `robots.txt` at the repo root.
5. Target search intent around: `1000Wh power station comparison`, `BLUETTI AC180 vs DELTA 3 Plus`,
   `best power station for car camping`, and Korean equivalents (`1000Wh 파워뱅크 비교`,
   `차박 파워뱅크 추천`). One page per intent only if there is enough unique content — thin
   duplicates hurt.

**P2 — English copy**
1. Tighten the three product verdicts to 40 words max each; keep the "skip it if" line — it reduces
   returns and builds trust.
2. Add a 150-word "How we tested / how we chose" block (methodology, not claims of lab testing).
3. Add a "last updated" date that is rendered statically, not by JS.

**P3 — Digital product templates (code)**
Build the actual deliverables the page promises, as separate files under `products/`:
1. `products/finance-forecast/` — an `.xlsx` generator script (Python, `openpyxl`) that produces
   the 12-month driver-based model: `Assumptions`, `Revenue`, `COGS`, `Opex`, `Cashflow`, `KPI`,
   `Readme` sheets, three scenarios via a single switch cell, no hard-coded numbers in formulas.
2. `products/ai-prompt-kit/` — Markdown source + a build script that emits PDF/Notion-importable
   Markdown for 60 prompts (6 families × 10), each with a variable block and KR/EN pair.
3. `products/outdoor-planner/` — Notion-importable Markdown/CSV with checklists, maintenance log,
   round log, budget tracker.
Each product folder needs a `sample/` with the **free sample** that the page's sample button will
serve, and a `README.md` describing deliverables, formats and licence.

**P4 — Nice to have**
- `og.png` (1200×630) and OG/Twitter image tags.
- `404.html` with the same styling.
- Print stylesheet for the comparison table.
- Lighthouse pass: target 100/100/100/100 (no external requests makes this achievable).

## 4. Conventions

### Language pattern
```html
<span class="lang-en">English text</span><span class="lang-ko">한국어 텍스트</span>
```
CSS: `.lang-ko{display:none}` / `html[data-lang="ko"] .lang-ko{display:revert}` /
`html[data-lang="ko"] .lang-en{display:none}`. Use `revert` (not `block`) so `<span>`, `<div>`,
`<li>` and `<td>` all keep their natural display.

### Affiliate slots
```html
<a href="#" data-affiliate-slot="power-bluetti-ac180" rel="sponsored nofollow noopener" target="_blank">
```
Never rename an existing slot — names are the reporting keys. Add new ones in `kebab-case`
with a category prefix (`camp-`, `mtb-`, `golf-`, `power-`, `digital-`).

### Digital purchase UI
- `data-preview="finance|ai|outdoor|bundle"` opens the contents modal.
- `data-buy="…"` opens the consent dialog.
- Checkout URL lives in one place: the `checkoutBtn` click handler. Keep it that way.
- Kit copy (contents, sample, who it's for, what it isn't) lives in the `KITS` object in the last
  `<script>` block. Edit there, not in the DOM.

### Styling
- CSS custom properties in `:root`, dark overrides via `html[data-theme="dark"]` **and**
  `@media (prefers-color-scheme: dark)` scoped to `html[data-theme="auto"]`.
- Always give `color-mix()` a plain fallback declaration before it.
- No external fonts. System stack only.

### Facts
- Every price needs a nearby "checked <month year>" note.
- Never state a spec you cannot trace to a manufacturer page. If a maker does not publish a figure
  (e.g. UPS switchover on the AC180), write "not specified by maker" rather than guessing.
- US 120V prices and Korean 220V prices must never be mixed in one comparison.

## 5. Definition of done (for any change)

- [ ] HTML parses with no unclosed tags; no duplicate `id`s.
- [ ] Page still reads correctly with JS disabled.
- [ ] Both languages present for every new string.
- [ ] No personal data, no secrets, no internal documents introduced.
- [ ] `data-affiliate-slot` names unchanged; disclosure intact.
- [ ] Committed to `main` with a message that says what changed and why.

## 6. Commit style

```
copy: tighten power station verdicts
seo: add Product JSON-LD for the three kits
product: add finance forecast xlsx generator
fix: restore Korean description without JS
```
