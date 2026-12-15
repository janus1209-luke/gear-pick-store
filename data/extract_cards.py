#!/usr/bin/env python3
"""Extract the existing real-product cards from index.html into data/from-index.json.

Only reads; no page is generated here. Run before build_catalog.py.
"""
import json, re, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")

SECTION_CAT = {
    "tech": "tech",
    "home": "home",
    "beauty": "beauty",
    "compare": "outdoor",
    "camping": "outdoor",
    "mtb": "outdoor",
    "golf": "outdoor",
    "digital": "digital",
}

def ko(block: str) -> str:
    """Return the Korean variant of a bilingual fragment, tags stripped."""
    m = re.findall(r'<span class="lang-ko">(.*?)</span>', block, re.S)
    text = " ".join(m) if m else re.sub(r"<[^>]+>", " ", block)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return re.sub(r"\s+", " ", text).strip()

def en(block: str) -> str:
    m = re.findall(r'<span class="lang-en">(.*?)</span>', block, re.S)
    text = " ".join(m) if m else re.sub(r"<[^>]+>", " ", block)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return re.sub(r"\s+", " ", text).strip()

out = []
for sec in re.finditer(r'<section class="section" id="([a-z\-]+)">(.*?)</section>', src, re.S):
    sid, body = sec.group(1), sec.group(2)
    cat = SECTION_CAT.get(sid)
    if not cat or cat == "digital":
        continue
    for card in re.findall(r'<article class="card">(.*?)</article>', body, re.S):
        title_m = re.search(r"<h3>(.*?)</h3>", card, re.S)
        if not title_m:
            continue
        title = html.unescape(re.sub(r"<[^>]+>", "", title_m.group(1))).strip()
        badge = re.search(r'<span class="badge">(.*?)</span>', card, re.S)
        price_m = re.search(r'<span class="price">(.*?)</span></div>', card, re.S)
        price_txt = html.unescape(re.sub(r"<[^>]+>", " ", price_m.group(1))).strip() if price_m else ""
        verdict = re.search(r'<p class="verdict">(.*?)</p>', card, re.S)
        good = re.findall(r'<ul class="pc good">(.*?)</ul>', card, re.S)
        bad = re.findall(r'<ul class="pc bad">(.*?)</ul>', card, re.S)
        skip = re.search(r'<div class="skip-box">(.*?)</div>', card, re.S)
        srcl = re.search(r'<p class="card-src">(.*?)</p>', card, re.S)
        src_href = re.search(r'href="([^"]+)"', srcl.group(1)) if srcl else None
        aff = re.search(r'<a class="btn[^"]*" href="(https://link\.coupang\.com/a/[^"]+)"([^>]*)>', card)
        slot = cup = None
        if aff:
            slot_m = re.search(r'data-affiliate-slot="([^"]+)"', aff.group(2))
            cup_m = re.search(r'data-coupang-price="([^"]+)"', aff.group(2))
            slot = slot_m.group(1) if slot_m else None
            cup = int(cup_m.group(1)) if cup_m else None
        out.append({
            "section": sid,
            "category": cat,
            "title": title,
            "badge_ko": ko(badge.group(1)) if badge else "",
            "price_note_ko": ko(price_m.group(1)) if price_m else "",
            "verdict_ko": ko(verdict.group(1)) if verdict else "",
            "verdict_en": en(verdict.group(1)) if verdict else "",
            "good_ko": [ko(li) for li in re.findall(r"<li>(.*?)</li>", good[0], re.S)] if good else [],
            "good_en": [en(li) for li in re.findall(r"<li>(.*?)</li>", good[0], re.S)] if good else [],
            "bad_ko": [ko(li) for li in re.findall(r"<li>(.*?)</li>", bad[0], re.S)] if bad else [],
            "skip_ko": ko(skip.group(1)) if skip else "",
            "price_src": html.unescape(src_href.group(1)) if src_href else "",
            "price_src_ko": ko(srcl.group(1)) if srcl else "",
            "coupang_link": aff.group(1) if aff else None,
            "slot": slot,
            "coupang_price": cup,
        })

(ROOT / "data").mkdir(exist_ok=True)
(ROOT / "data/from-index.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(out)} cards")
for o in out:
    print(o["category"], "|", o["title"][:52], "|", o["coupang_price"], "|", bool(o["coupang_link"]))
