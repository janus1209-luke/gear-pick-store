#!/usr/bin/env python3
"""Build the five category sub-pages and the index "new arrivals" snippet.

Sources:
  data/from-index.json  — cards already on index.html (scraped by extract_cards.py)
  data/new-items.json   — the 10 picks added on 2026-12-15
Outputs:
  {tech,home,beauty,outdoor,digital}/index.html
  data/index-newarrivals.html
  data/catalog.json
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://janus1209-luke.github.io/gear-pick-store"
CHECKED = "2026-12-16"
OVERRIDES_PATH = ROOT / "data/copy-overrides.json"

CATS = {
    "tech": {
        "no": "01",
        "name": "테크·장비",
        "en": "Tech & gear",
        "title": "실패가 조용한 테크 구매 — 스펙보다 확인 항목",
        "lede": "충전기가 절반 속도로 충전되고, SSD가 20GB를 넘기면 느려지고, 헤드폰이 두 시간을 못 버티는 식의 실패는 고장이 아니라 실망입니다. 이 페이지의 모든 상품은 쿠팡 판매가가 다나와 국내 정품 최저가 이하인 것만 실었습니다.",
    },
    "home": {
        "no": "02",
        "name": "홈·리빙",
        "en": "Home & living",
        "title": "몇 년 쓰는 가전은 소모품부터 확인합니다",
        "lede": "구매가는 작은 숫자입니다. 필터·세제·걸레·수리비가 5년 뒤의 실제 비용을 정합니다. 청소기, 주방가전, 겨울 가전을 한자리에 모았고, 전부 쿠팡 판매가가 다나와 국내 정품 최저가 이하인 상품만 남겼습니다.",
    },
    "beauty": {
        "no": "03",
        "name": "뷰티·건강",
        "en": "Beauty & health",
        "title": "매일 쓰는 것만 — 입안, 피부, 몸의 숫자",
        "lede": "뷰티·헬스는 '한 번 사서 매일 쓰는' 물건만 값을 합니다. 전동칫솔, 체성분계, 헤어·스킨 디바이스를 같은 기준(쿠팡가 ≤ 다나와 국내 정품 최저가)으로 걸렀습니다.",
    },
    "outdoor": {
        "no": "04",
        "name": "아웃도어·스포츠",
        "en": "Outdoor & sports",
        "title": "캠핑·MTB·골프 — 장비는 한 번에 제대로",
        "lede": "주말에 실제로 쓰는 장비만 담았습니다. 파워스테이션, 텐트, 체어, 자전거 컴퓨터, 골프 거리측정기 — 겨울에 사두면 가장 싼 시즌 상품이 많습니다.",
    },
    "digital": {
        "no": "05",
        "name": "디지털 키트",
        "en": "Digital kits",
        "title": "재고 0, 반품 0 — 바로 받는 실무 파일",
        "lede": "사업계획·매출 FCST, AI 업무 자동화 프롬프트 60개, 아웃도어 시즌 플래너. 결제하면 즉시 다운로드되고, 무료 샘플로 먼저 확인할 수 있습니다.",
    },
}

KITS = [
    {"name": "사업계획·매출 FCST 실무 키트", "en": "Business Plan & Revenue Forecast Kit",
     "price": "$29", "krw": "약 39,000원", "url": "https://janusphere2.gumroad.com/l/finance-fcst-kit",
     "desc": "드라이버 기반 12개월 매출 전망 3시나리오 + 1페이지 사업계획 + 노션 KPI 구조 가이드. Excel 워크북과 설명 PDF.",
     "desc_en": "Twelve-month revenue model with three scenarios driven by unit economics, a one-page business plan, and a Notion KPI structure. Excel workbook plus a 5-page PDF guide. Every formula cell carries a cached value, so it reads correctly in Google Sheets preview.",
     "badge": "재경 실무", "badge_en": "FP&A ready", "file": "XLSX · PDF"},
    {"name": "AI 업무 자동화 프롬프트 키트", "en": "AI Work Automation Prompt Kit",
     "price": "$19", "krw": "약 26,000원", "url": "https://janusphere2.gumroad.com/l/ai-prompt-kit",
     "desc": "메일·보고·엑셀·회의용 60개 프롬프트. 프롬프트 수집가가 아니라 AI를 업무에 쓰는 사람을 위해 썼습니다.",
     "desc_en": "Sixty prompts across six work groups — finance and reporting, email and communication, market research, marketing copy, data summaries, daily automation. Written for people who use AI at work, not for prompt collectors.",
     "badge": "업무 자동화", "badge_en": "Work automation", "file": "PDF · Markdown"},
    {"name": "아웃도어 시즌 플래너", "en": "Outdoor Season Planner — Camp · MTB · Golf",
     "price": "$15", "krw": "약 20,500원", "url": "https://janusphere2.gumroad.com/l/outdoor-planner",
     "desc": "주말에 실제로 하는 세 가지를 한 곳에: 캠핑 준비, 자전거 정비, 라운드 기록.",
     "desc_en": "The three things you actually do at weekends in one workbook: camping prep lists, bike maintenance intervals, and round records with per-club distance and cost.",
     "badge": "주말 계획", "badge_en": "Weekend planning", "file": "XLSX · PDF"},
    {"name": "세 키트 묶음", "en": "All three kits — bundle",
     "price": "$49", "krw": "약 65,500원 · 18,700원 절약", "url": "https://janusphere2.gumroad.com/l/all-in-one-bundle",
     "desc": "세 상품을 한 번에. 결제하면 세 파일이 모두 라이브러리에 들어옵니다.",
     "desc_en": "All three kits in one purchase. After checkout the three files land in your Gumroad library — $49 instead of $63.",
     "badge": "묶음 할인", "badge_en": "Bundle price", "file": "3종 전체", "file_en": "All 3 files"},
]

DISCLOSURE = "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."

# /rx/ "귀찮음 처방전" — companion free tool, one line under the top notice.
# index.html is hand-maintained and carries the bilingual (EN/KO) version;
# the generated Korean pages use this snippet so a rebuild keeps the link.
RX_URL = "https://janus1209-luke.github.io/rx/"
RX_STRIP = (f'<div class="rx-strip"><div class="wrap">'
            f'<a href="{RX_URL}"><b>귀찮음 처방전</b> — 미루던 일 하나, 오늘 끝내는 방법 →</a>'
            f'</div></div>')


SUBS = {
    "tech-usbc-charger-140w": "충전",
    "tech-anc-headphones": "오디오",
    "tech-portable-ssd-2tb": "저장장치",
    "home-air-purifier": "공기",
    "home-airfryer": "주방",
    "home-espresso-machine": "주방",
    "home-humidifier": "계절가전",
    "beauty-airwrap": "헤어",
    "beauty-medicube": "스킨",
    "power-ecoflow-delta3plus-kr": "파워",
    "camp-shelter-carcamp-34p": "캠핑",
    "camp-chair-helinox": "캠핑",
    "mtb-computer-gps": "MTB",
    "golf-rangefinder-mid": "골프",
}


def legacy_market_lows():
    """marketLow recorded in storefront/coupang-links.json for the 14 links already live."""
    p = ROOT.parent.parent / "storefront/coupang-links.json"
    if not p.exists():
        return {}
    slots = json.loads(p.read_text(encoding="utf-8"))["slots"]
    return {s["slot"]: s.get("marketLow") for s in slots if s.get("marketLow")}


def delivery_badges():
    """Per-slot delivery badge from the 2026-12-16 Coupang Partners console sweep.

    Only badge_1998ab96bf7.png means a domestic Rocket listing. global_b.png is
    Coupang Global (overseas seller) and a missing badge is a marketplace seller
    — neither may be labelled as Rocket on the shop.
    """
    p = ROOT.parent.parent / "storefront/coupang-links.json"
    if not p.exists():
        return {}
    slots = json.loads(p.read_text(encoding="utf-8"))["slots"]
    out = {}
    # 슬롯 이름이 카드 id와 다른 두 건만 별칭으로 잇는다.
    alias = {"home-shinil-suh-s240ge": "home-shinil-humidifier",
             "home-ninja-blast-bc151": "home-ninja-blast"}
    for s in slots:
        b = (s.get("deliveryBadge2026-12-16") or {})
        key = alias.get(s["slot"], s["slot"])
        out[key] = (b.get("type") == "rocket")
    return out


def load_overrides():
    if not OVERRIDES_PATH.exists():
        return {}, {}
    data = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))
    return data.get("items", {}), data.get("guides", {})


def load_retired():
    """Slots taken off the shop (price/overseas standard failed), with the reason.

    The source card stays in data/*.json so the history is kept; this list is
    what keeps it out of the generated pages and catalog.json.
    """
    if not OVERRIDES_PATH.exists():
        return {}
    data = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))
    return data.get("retired", {}) or {}


def load_catalog():
    old = [c for c in json.loads((ROOT / "data/from-index.json").read_text(encoding="utf-8"))
           if c.get("coupang_link") and c.get("coupang_price")]
    new = json.loads((ROOT / "data/new-items.json").read_text(encoding="utf-8"))
    new2_path = ROOT / "data/new-items-2.json"
    if new2_path.exists():
        new = new + json.loads(new2_path.read_text(encoding="utf-8"))
    new3_path = ROOT / "data/new-items-3.json"
    if new3_path.exists():
        new = new + json.loads(new3_path.read_text(encoding="utf-8"))
    new4_path = ROOT / "data/new-items-4.json"
    if new4_path.exists():
        new = new + json.loads(new4_path.read_text(encoding="utf-8"))
    new5_path = ROOT / "data/new-items-5.json"
    if new5_path.exists():
        new = new + json.loads(new5_path.read_text(encoding="utf-8"))
    lows = legacy_market_lows()
    items = []
    for c in old:
        items.append({
            "id": c["slot"],
            "category": c["category"],
            "sub": SUBS.get(c["slot"], ""),
            "badge": c["badge_ko"],
            "title": c["title"],
            "model": "",
            "coupangPrice": c["coupang_price"],
            "marketLow": lows.get(c["slot"]),
            "originPrice": None,
            "link": c["coupang_link"],
            "priceSrc": c["price_src"],
            "priceSrcLabel": c["price_src_ko"].replace("가격 출처 — ", ""),
            "verdict": c["verdict_ko"],
            "good": c["good_ko"],
            "bad": c["bad_ko"],
            "skip": re.sub(r"^(이런 분은 패스|이럴 땐 패스)\s*", "", c["skip_ko"]).strip(),
            "specs": [],
            "whyNow": "",
            "checked": CHECKED,
            "legacy": True,
        })
    for c in new:
        items.append({
            "id": c["slot"], "category": c["category"], "sub": c["sub"], "badge": c["badge"],
            "title": c["title"], "model": c["model"], "coupangPrice": c["coupang_price"],
            "marketLow": c["market_low"], "originPrice": c["origin_price"], "link": c["link"],
            "productId": c["product_id"], "priceSrc": c["price_src"], "priceSrcLabel": c["price_src_label"],
            "verdict": c["verdict"], "good": c["good"], "bad": [], "skip": c["skip"],
            "specs": c["specs"], "whyNow": c["why_now"], "checked": c["checked"], "legacy": False,
        })
    # 9차 카피 점검 반영분: 문안·가격 패치와 배지 판정을 얹는다.
    overrides, _ = load_overrides()
    badges = delivery_badges()
    for it in items:
        patch = overrides.get(it["id"]) or {}
        if "coupangPrice" in patch:
            it["coupangPrice"] = patch["coupangPrice"]
        if "marketLow" in patch:
            it["marketLow"] = patch["marketLow"]
        for field in ("verdict", "good", "bad", "skip", "specs", "whyNow", "fitLink"):
            if field in patch:
                it[field] = patch[field]
        if it["id"] in overrides:
            it["checked"] = CHECKED
        # A card re-checked on a different day keeps its own date.
        if patch.get("checked"):
            it["checked"] = patch["checked"]
        it["rocket"] = bool(badges.get(it["id"]))
    retired = load_retired()
    kept = [it for it in items if it["id"] not in retired]
    for slot in retired:
        print(f"retired — {slot} kept out of the shop ({retired[slot].get('date', '')})")
    return kept


CSS = """
:root{--bg:#f7f6f1;--surface:#fff;--surface2:#efeee6;--ink:#111614;--soft:#59605b;--line:#dedbd0;--accent:#14603f;--accent-soft:#e2f1e9;--gold:#9a5b05;--gold-soft:#fdf0d0;--radius:16px;--max:1120px}
@media (prefers-color-scheme:dark){:root{--bg:#0b0f0d;--surface:#141a17;--surface2:#1c2420;--ink:#eef2ef;--soft:#9aa69f;--line:#2a342f;--accent:#45d39a;--accent-soft:#0f2a20;--gold:#f0b64a;--gold-soft:#2c2109}}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Apple SD Gothic Neo","Malgun Gothic",sans-serif;line-height:1.65;-webkit-font-smoothing:antialiased}
a{color:var(--accent);text-underline-offset:3px}
img{max-width:100%}
.wrap{max-width:var(--max);margin:0 auto;padding:0 20px}
.bar{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.bar-in{display:flex;align-items:center;gap:18px;height:60px}
.brand{font-weight:800;letter-spacing:-.02em;text-decoration:none;color:var(--ink);font-size:17px}
.brand b{color:var(--accent)}
.bar nav{display:flex;gap:4px;margin-left:auto;flex-wrap:wrap}
.bar nav a{font-size:13px;padding:6px 10px;border-radius:999px;text-decoration:none;color:var(--soft)}
.bar nav a[aria-current]{background:var(--accent-soft);color:var(--accent);font-weight:700}
.head{padding:42px 0 18px}
.kicker{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);font-weight:700;margin:0 0 10px}
h1{font-size:clamp(26px,4vw,40px);line-height:1.2;letter-spacing:-.03em;margin:0 0 14px}
.lede{color:var(--soft);max-width:70ch;margin:0 0 18px}
.facts{display:flex;gap:8px;flex-wrap:wrap;list-style:none;padding:0;margin:0 0 22px}
.facts li{font-size:12.5px;background:var(--surface2);border:1px solid var(--line);border-radius:999px;padding:5px 11px;color:var(--soft)}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:14px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius)}
.controls input,.controls select{font:inherit;font-size:14px;padding:9px 12px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
.controls input{flex:1 1 200px;min-width:0}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chips button{font:inherit;font-size:12.5px;padding:6px 12px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--soft);cursor:pointer}
.chips button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:700}
@media (prefers-color-scheme:dark){.chips button[aria-pressed="true"]{color:#06130d}}
.grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));padding:22px 0 8px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:20px;display:flex;flex-direction:column;gap:12px}
.card-top{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}
.badge{font-size:11px;letter-spacing:.08em;text-transform:uppercase;font-weight:800;color:var(--gold);background:var(--gold-soft);padding:4px 9px;border-radius:999px;white-space:nowrap}
.card h2{font-size:19px;line-height:1.3;margin:0;letter-spacing:-.02em}
.model{font-size:12.5px;color:var(--soft);margin:-6px 0 0}
.verdict{margin:0;font-size:14.5px}
.specs{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:6px}
.specs li{font-size:12px;font-family:ui-monospace,Menlo,monospace;background:var(--surface2);border-radius:6px;padding:3px 7px;color:var(--soft)}
.good{list-style:none;padding:0;margin:0;display:grid;gap:6px;font-size:13.5px}
.good li{position:relative;padding-left:18px}
.good li::before{content:"→";position:absolute;left:0;color:var(--accent);font-weight:700}
.bad{list-style:none;padding:0;margin:0;display:grid;gap:5px;font-size:13px;color:var(--soft)}
.bad li{position:relative;padding-left:16px}
.bad li::before{content:"·";position:absolute;left:2px}
.skip{font-size:13px;background:var(--surface2);border-left:3px solid var(--gold);border-radius:0 8px 8px 0;padding:9px 12px;color:var(--soft)}
.skip b{color:var(--ink)}
.price{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin-top:auto;padding-top:4px;border-top:1px dashed var(--line)}
.price .now{font-size:24px;font-weight:800;letter-spacing:-.03em}
.price .low{font-size:12.5px;color:var(--soft)}
.price .gap{font-size:12px;font-weight:800;color:var(--accent);background:var(--accent-soft);padding:3px 8px;border-radius:999px}
.price .gap.parity{color:var(--gold);background:var(--gold-soft)}
.src{font-size:11.5px;color:var(--soft)}
.src a{color:var(--soft)}
.cta{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.btn{display:inline-block;text-decoration:none;background:var(--accent);color:#fff;font-weight:800;font-size:14px;padding:11px 16px;border-radius:10px}
@media (prefers-color-scheme:dark){.btn{color:#06130d}}
.btn:hover{filter:brightness(1.07)}
.cta small{font-size:11.5px;color:var(--soft)}
.note{margin:34px 0 0;padding:20px;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);font-size:13.5px;color:var(--soft)}
.note b{color:var(--ink)}
.note ol{margin:8px 0 0;padding-left:20px}
footer{border-top:1px solid var(--line);margin-top:44px;padding:26px 0 40px;font-size:13px;color:var(--soft)}
footer a{color:var(--soft)}
.top-disclosure{background:var(--gold-soft);border-bottom:1px solid color-mix(in srgb,var(--gold) 38%,transparent);font-size:12.5px;line-height:1.5;color:var(--ink)}
.top-disclosure .wrap{padding-top:10px;padding-bottom:10px}
.top-disclosure p{margin:0}
.rx-strip{background:var(--accent-soft);border-bottom:1px solid color-mix(in srgb,var(--accent) 28%,transparent);font-size:13px;line-height:1.5;color:var(--ink)}
.rx-strip .wrap{padding-top:8px;padding-bottom:8px;text-align:center}
.rx-strip a{color:var(--ink);text-decoration:none;font-weight:600}
.rx-strip a:hover{text-decoration:underline}
.rx-strip b{color:var(--accent);font-weight:800}
.hide{display:none!important}
.guides{margin:22px 0 0;padding:18px 20px;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface)}
.guides h2{font-size:15px;letter-spacing:-.01em;margin:0 0 12px;color:var(--ink)}
.guides-grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.guide{background:var(--surface2);border-radius:12px;padding:12px 14px}
.guide h3{font-size:13px;margin:0 0 6px;color:var(--gold);letter-spacing:.02em}
.guide p{margin:0;font-size:13px;color:var(--soft);line-height:1.6}
.rocket{font-size:11px;font-weight:800;color:var(--accent);background:var(--accent-soft);padding:4px 9px;border-radius:999px;white-space:nowrap}
.instant{margin:-4px 0 18px;padding:10px 14px;border-left:3px solid var(--accent);background:var(--accent-soft);border-radius:0 10px 10px 0;font-size:14px;color:var(--ink)}
.fitlink{margin:0;font-size:13px;font-weight:700}
.fitlink a{color:var(--accent)}
"""

JS = """
const q=document.getElementById('q'), chips=[...document.querySelectorAll('[data-filter]')], cards=[...document.querySelectorAll('.card')], sort=document.getElementById('sort');
let sub='all';
function apply(){
  const t=(q.value||'').trim().toLowerCase();
  cards.forEach(c=>{
    const okSub = sub==='all' || c.dataset.sub===sub;
    const okText = !t || c.dataset.name.includes(t);
    c.classList.toggle('hide', !(okSub&&okText));
  });
}
chips.forEach(b=>b.addEventListener('click',()=>{sub=b.dataset.filter;chips.forEach(o=>o.setAttribute('aria-pressed',String(o===b)));apply();}));
q.addEventListener('input',apply);
sort.addEventListener('change',()=>{
  const g=document.querySelector('.grid');
  const arr=[...cards].sort((a,b)=>{
    if(sort.value==='asc') return +a.dataset.price - +b.dataset.price;
    if(sort.value==='desc') return +b.dataset.price - +a.dataset.price;
    return +a.dataset.rank - +b.dataset.rank;
  });
  arr.forEach(c=>g.appendChild(c));
});
"""


def money(v):
    return f"{v:,}원"


def guide_html(cat_key):
    """'이 카테고리에서 뭐 고를까' 3문장 블록 (data/copy-overrides.json)."""
    _, guides = load_overrides()
    rows = guides.get(cat_key) or []
    if not rows:
        return ""
    cards = "".join(
        f'<article class="guide"><h3>{html.escape(g["title"])}</h3>'
        f'<p>{html.escape(g["text"])}</p></article>'
        for g in rows)
    return (f'<div class="guides"><h2>무엇을 고를까 — 같은 카테고리 안의 기준</h2>'
            f'<div class="guides-grid">{cards}</div></div>')


def gap_html(item):
    low = item["marketLow"]
    if not low:
        return ""
    diff = item["coupangPrice"] - low
    if diff <= 0:
        pct = round(-diff / low * 100)
        if diff == 0:
            return '<span class="gap parity">다나와 최저가와 동일</span>'
        if pct == 0:
            return f'<span class="gap">{abs(diff):,}원 낮음</span>'
        return f'<span class="gap">다나와 최저가 대비 {pct}% 낮음</span>'
    return f'<span class="gap parity">다나와 최저가보다 {diff:,}원 높음</span>'


def card_html(item, rank=None, n=None):
    title = html.escape(item["title"])
    model = f'<p class="model">{html.escape(item["model"])}</p>' if item.get("model") else ""
    specs = ""
    if item.get("specs"):
        specs = '<ul class="specs">' + "".join(f"<li>{html.escape(s)}</li>" for s in item["specs"]) + "</ul>"
    good = '<ul class="good">' + "".join(f"<li>{html.escape(g)}</li>" for g in item["good"]) + "</ul>" if item["good"] else ""
    bad = '<ul class="bad">' + "".join(f"<li>{html.escape(b)}</li>" for b in item["bad"]) + "</ul>" if item.get("bad") else ""
    skip = f'<div class="skip"><b>이럴 땐 패스</b> {html.escape(item["skip"])}</div>' if item.get("skip") else ""
    fit_line = ""
    if item.get("fitLink"):
        fl = item["fitLink"]
        fit_line = f'        <p class="fitlink"><a href="{html.escape(fl["href"])}">{html.escape(fl["label"])} →</a></p>\n'
    why = f'<p class="verdict"><b>왜 지금:</b> {html.escape(item["whyNow"])}</p>' if item.get("whyNow") else ""
    low = ""
    if item.get("marketLow"):
        low = f'<span class="low">다나와 국내 정품 최저 {money(item["marketLow"])}</span>'
    src = ""
    if item.get("priceSrc"):
        src = (f'<p class="src">가격 출처 — <a href="{html.escape(item["priceSrc"])}" rel="nofollow noopener" '
               f'target="_blank">{html.escape(item.get("priceSrcLabel") or "다나와")}</a> · 확인 {item["checked"]}</p>')
    name = (item["title"] + " " + item.get("model", "")).lower()
    rocket = '<span class="rocket">쿠팡 로켓 확인</span>' if item.get("rocket") else ""
    return f"""      <article class="card" data-sub="{html.escape(item.get('sub') or '')}" data-price="{item['coupangPrice']}" data-rank="{rank}" data-name="{html.escape(name)}">
        <div class="card-top"><span class="badge">{html.escape(item['badge'])}</span>{rocket}</div>
        <h2>{title}</h2>
        {model}
        <p class="verdict">{html.escape(item['verdict'])}</p>
        {specs}
        {good}
        {bad}
        {skip}
{fit_line}        {why}
        <div class="price"><span class="now">{money(item['coupangPrice'])}</span>{low}{gap_html(item)}</div>
        {src}
        <div class="cta">
          <a class="btn" href="{item['link']}" data-affiliate-slot="{item['id']}" data-coupang-price="{item['coupangPrice']}" rel="sponsored nofollow noopener" target="_blank">쿠팡에서 {money(item['coupangPrice'])}에 보기</a>
          <small>제휴 링크 · 구매자 가격은 같습니다</small>
        </div>
      </article>"""


# --- Google Analytics 4 (one snippet per page; no ad features, no PII) --------
GA = """<!-- Google Analytics 4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XSVJ68ZNSJ"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XSVJ68ZNSJ');
</script>
"""

# --- Our own visits off, and the three click events --------------------------
# Open any page with ?noga=1 once: the flag sticks in localStorage and every page
# reads it before the GA tag loads. Both sites share the github.io origin, so one
# visit covers the store and the free calculator.
NOGA = """<!-- our own visits: open any page with ?noga=1 once. It sticks in localStorage and turns GA off on every page. -->
<script>
  try {
    if (new URLSearchParams(location.search).get('noga') === '1') localStorage.setItem('noga', '1');
    if (localStorage.getItem('noga') === '1') window['ga-disable-G-XSVJ68ZNSJ'] = true;
  } catch (e) {}
</script>
"""

# Event names and parameters are the same as the free calculator's:
#   buy_click     Gumroad button   {item, place}
#   sample_open   free sample PDF  {item, place}
#   coupang_click Coupang button   {item, place}
EVENTS_TPL = """<!-- click events: buy_click · sample_open · coupang_click (same names as the free calculator) -->
<script>
  window.GP_PLACE = '%(place)s';
  (function () {
    function track(name, params) {
      try { if (typeof gtag === 'function') gtag('event', name, params); } catch (e) {}
    }
    window.gpTrack = track;
    function gumroadItem(href) {
      var tail = String(href).split('/l/')[1] || '';
      return tail.split('?')[0].split('/')[0] || String(href);
    }
    document.addEventListener('click', function (ev) {
      var a = ev.target && ev.target.closest ? ev.target.closest('a') : null;
      if (!a) return;
      var href = a.getAttribute('href') || '';
      if (href.indexOf('gumroad.com') > -1) {
        track('buy_click', { item: gumroadItem(href), place: window.GP_PLACE });
        return;
      }
      if (/samples\/[^/]+\.pdf/i.test(href)) {
        track('sample_open', { item: href.split('/').pop().split('?')[0], place: window.GP_PLACE });
        return;
      }
      if (a.hasAttribute('data-affiliate-slot') || href.indexOf('link.coupang.com') > -1) {
        track('coupang_click', { item: a.getAttribute('data-affiliate-slot') || 'coupang', place: window.GP_PLACE });
      }
    }, true);
  })();
</script>
"""

UTM = "?utm_source=%(place)s&amp;utm_medium=store&amp;utm_campaign=2027_plan"


def analytics(place):
    """GA tag with the opt-out script before it and the event listeners after it."""
    return NOGA + GA + (EVENTS_TPL % {"place": place})
GA_NOTE_KO = "<p>방문 통계를 위해 Google 애널리틱스를 사용합니다.</p>"
GA_NOTE_KOR = ('<p><span class="ko">방문 통계를 위해 Google 애널리틱스를 사용합니다.</span>'
               '<span class="en">We use Google Analytics for visitor statistics.</span></p>')


def page(cat_key, items):
    cat = CATS[cat_key]
    nav = "".join(
        f'<a href="../{k}/" {"aria-current=page" if k == cat_key else ""}>{v["name"]}</a>'
        for k, v in CATS.items()) + '<a href="../guides/">가이드</a>'
    subs = sorted({i.get("sub") or "" for i in items})
    chips = '<button type="button" data-filter="all" aria-pressed="true">전체</button>' + "".join(
        f'<button type="button" data-filter="{html.escape(s)}" aria-pressed="false">{html.escape(s)}</button>'
        for s in subs if s)
    body = "\n".join(card_html(i, n) for n, i in enumerate(items))
    guide = guide_html(cat_key)
    title = f'{cat["name"]} 최저가 큐레이션 — GearPick'
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
{analytics(cat_key)}
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(cat['title'])} — {len(items)}종. 쿠팡 판매가가 다나와 국내 정품 최저가 이하인 상품만 실었습니다. 가격 확인 {CHECKED}.">
<link rel="canonical" href="{SITE}/{cat_key}/">
<style>{CSS}</style>
</head>
<body>
<div class="top-disclosure" role="note" aria-label="제휴 고지"><div class="wrap"><p><b>이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</b></p></div></div>
{RX_STRIP}
<header class="bar"><div class="wrap bar-in">
  <a class="brand" href="../">Gear<b>Pick</b></a>
  <nav aria-label="카테고리">{nav}</nav>
</div></header>
<main class="wrap">
  <section class="head">
    <p class="kicker">카테고리 {cat['no']} · {html.escape(cat['en'])}</p>
    <h1>{html.escape(cat['title'])}</h1>
    <p class="lede">{html.escape(cat['lede'])}</p>
    <ul class="facts">
      <li>실물 {len(items)}종</li>
      <li>다나와 대조 {CHECKED}</li>
      <li>쿠팡가 ≤ 다나와 국내 정품 최저가</li>
    </ul>
    <div class="controls">
      <input id="q" type="search" placeholder="상품명·브랜드 검색" aria-label="상품 검색">
      <div class="chips" role="group" aria-label="세부 필터">{chips}</div>
      <select id="sort" aria-label="정렬">
        <option value="rank">추천순</option>
        <option value="asc">낮은 가격순</option>
        <option value="desc">높은 가격순</option>
      </select>
    </div>
    {guide}
  </section>
  <section class="grid">
{body}
  </section>
  <section class="note">
    <p><b>가격 비교 기준</b> — 쿠팡 파트너스 콘솔이 반환한 판매가와 다나와 국내 정품 최저가를 같은 날({CHECKED}) 대조했습니다. 해외구매·리퍼·병행 상품은 기준에서 제외하고, 쿠팡 가격이 다나와 최저가보다 비싼 상품은 이 페이지에 넣지 않았습니다. 다나와 최저가와 같거나 낮은 상품만 남겼습니다. 카드에 적힌 확인일은 그 금액을 마지막으로 확인한 날입니다.</p>
    <p><b>{DISCLOSURE}</b></p>
    <p>가격은 실시간으로 바뀝니다. 결제 전 쿠팡 상품 페이지에서 최종 가격과 옵션을 확인하세요. 재고는 보유하지 않으며, 배송·교환·반품은 모두 쿠팡이 처리합니다.</p>
  </section>
</main>
<footer><div class="wrap">
  <p>GearPick · <a href="../">전체 카테고리로 돌아가기</a> · 무료 샘플과 디지털 키트는 <a href="../digital/">디지털 키트</a></p>
  <p>{DISCLOSURE}</p>
  {GA_NOTE_KO}
</div></footer>
<script>{JS}</script>
</body>
</html>
"""


def digital_page():
    cat = CATS["digital"]
    nav = "".join(
        f'<a href="../{k}/" {"aria-current=page" if k == "digital" else ""}>'
        f'<span class="ko">{v["name"]}</span><span class="en">{html.escape(v["en"])}</span></a>'
        for k, v in CATS.items())
    cards = []
    for k in KITS:
        cards.append(f"""      <article class="card" data-sub="키트" data-price="0" data-rank="0" data-name="{html.escape((k['name'] + k['en']).lower())}">
        <div class="card-top"><span class="badge"><span class="ko">{html.escape(k['badge'])}</span><span class="en">{html.escape(k['badge_en'])}</span></span></div>
        <h2><span class="ko">{html.escape(k['name'])}</span><span class="en">{html.escape(k['en'])}</span></h2>
        <p class="model"><span class="ko">{html.escape(k['en'])} · {html.escape(k['file'])}</span><span class="en">{html.escape(k.get('file_en') or k['file'])} · instant download</span></p>
        <p class="verdict ko">{html.escape(k['desc'])}</p>
        <p class="verdict en">{html.escape(k['desc_en'])}</p>
        <div class="price"><span class="now">{html.escape(k['price'])}</span><span class="low"><span class="ko">{html.escape(k['krw'])}</span><span class="en">USD · card or PayPal</span></span><span class="gap"><span class="ko">즉시 다운로드</span><span class="en">Instant</span></span></div>
        <div class="cta">
          <a class="btn" href="{k['url']}{UTM % {'place': 'digital'}}" rel="noopener" target="_blank"><span class="ko">Gumroad에서 구매</span><span class="en">Buy on Gumroad</span></a>
          <small><span class="ko">결제 전 환불 정책 확인 · 무료 샘플 제공</span><span class="en">No refunds after download; defective files replaced or refunded</span></small>
        </div>
      </article>""")
    ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "GearPick digital kits",
        "itemListElement": [
            {"@type": "ListItem", "position": n, "item": {
                "@type": "Product",
                "name": k["en"],
                "description": k["desc_en"],
                "url": k["url"],
                "brand": {"@type": "Brand", "name": "GearPick"},
                "offers": {"@type": "Offer", "price": k["price"].replace("$", ""),
                           "priceCurrency": "USD", "availability": "https://schema.org/InStock",
                           "url": k["url"]}}}
            for n, k in enumerate(KITS, 1)],
    }, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
{analytics("digital")}
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Digital kits · 디지털 키트 — GearPick</title>
<meta name="description" content="Business plan & revenue forecast ($29), 60 AI work prompts ($19), outdoor season planner ($15), bundle $49. Pay on Gumroad, download instantly, free samples, 4 to 9 pages. 사업계획·매출 FCST, AI 업무 프롬프트, 아웃도어 플래너.">
<link rel="canonical" href="{SITE}/digital/">
<meta property="og:type" content="website">
<meta property="og:title" content="GearPick digital kits — $15 to $49, instant download">
<meta property="og:description" content="Finance forecast model, 60 AI work prompts, outdoor season planner. Free samples, no subscription.">
<meta property="og:url" content="{SITE}/digital/">
<script type="application/ld+json">{ld}</script>
<style>{CSS}{LANG_CSS}</style>
</head>
<body>
<input type="checkbox" id="lang" class="langbox" aria-label="Switch language / 언어 전환">
<div class="top-disclosure" role="note"><div class="wrap"><p><b><span class="ko">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</span><span class="en">This post is part of the Coupang Partners programme, and we receive a fixed commission from it.</span></b></p></div></div>
<header class="bar"><div class="wrap bar-in">
  <a class="brand" href="../">Gear<b>Pick</b></a>
  <nav aria-label="카테고리">{nav}</nav>
  <label class="langswitch" for="lang"><span class="ko">English</span><span class="en">한국어</span></label>
</div></header>
<main class="wrap">
  <section class="head">
    <p class="kicker"><span class="ko">카테고리 {cat['no']} · {html.escape(cat['en'])}</span><span class="en">Category {cat['no']} · digital kits</span></p>
    <h1><span class="ko">{html.escape(cat['title'])}</span><span class="en">Zero stock, zero returns — files you download in a minute</span></h1>
    <p class="lede"><span class="ko">{html.escape(cat['lede'])}</span><span class="en">Four files we made ourselves: a revenue forecast model with three scenarios, 60 prompts for real office work, and a weekend planner for camping, MTB and golf. Pay on Gumroad with a card or PayPal, download at once, and read a free sample before you pay. No subscription, no account, no stock.</span></p>
    <ul class="facts"><li><span class="ko">4개 상품</span><span class="en">4 products</span></li><li><span class="ko">즉시 다운로드</span><span class="en">Instant download</span></li><li><span class="ko">무료 샘플</span><span class="en">Free samples</span></li><li><span class="ko">직접 만든 파일</span><span class="en">Made by us</span></li></ul>
    <p class="instant"><b><span class="ko">결제하면 바로 내려받습니다. 배송을 기다릴 필요가 없습니다.</span><span class="en">Instant download, no shipping.</span></b></p>
  </section>
  <section class="grid">
{chr(10).join(cards)}
  </section>
  <section class="note">
    <p><span class="ko"><b>환불 정책</b> — 디지털 상품 특성상 단순 변심 환불은 제공하지 않습니다(결제 전 고지). 파일 하자·오류가 있으면 재전송 또는 환불합니다.</span><span class="en"><b>Refunds</b> — Because the file is delivered instantly, change-of-mind refunds are not offered; this is stated before checkout. If a file is missing, corrupted or will not open, we resend it or refund it in full.</span></p>
    <p><span class="ko">구매 전 <a href="../samples/AI_Prompt_Kit_Sample.pdf">AI 키트 무료 샘플</a> · <a href="../samples/Outdoor_Planner_Sample.pdf">아웃도어 샘플</a> · <a href="../samples/Finance_FCST_Sample.pdf">FCST 샘플</a>을 먼저 확인하세요.</span><span class="en">Read before buying: <a href="../samples/Finance_FCST_Sample.pdf">finance model sample</a> · <a href="../samples/AI_Prompt_Kit_Sample.pdf">AI prompt sample</a> · <a href="../samples/Outdoor_Planner_Sample.pdf">outdoor planner sample</a> (free PDFs, 4, 9 and 5 pages).</span></p>
    <p><span class="ko"><b>결제 흐름</b> — ① 구성 미리보기 ② 무료 샘플 ③ 다운로드 개시 시 청약철회 제한 고지·동의 ④ 결제 후 즉시 다운로드. 카드 정보는 판매 플랫폼(Gumroad)만 받습니다.</span><span class="en"><b>How checkout works</b> — ① read what is inside ② open the free sample ③ accept the notice that the right of withdrawal ends once the download starts ④ pay on Gumroad and download. Gumroad handles the card details; we never see them.</span></p>
  </section>
</main>
<footer><div class="wrap"><p>GearPick · <a href="../"><span class="ko">전체 카테고리로</span><span class="en">All categories</span></a></p>{GA_NOTE_KOR}</div></footer>
</body>
</html>
"""


LANG_CSS = """
.langbox{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.en{display:none}
.langbox:checked ~ header .ko,.langbox:checked ~ main .ko,.langbox:checked ~ footer .ko{display:none}
.langbox:checked ~ header .en,.langbox:checked ~ main .en,.langbox:checked ~ footer .en{display:revert}
.langbox:checked ~ .top-disclosure .ko{display:none}
.langbox:checked ~ .top-disclosure .en{display:revert}
.langswitch{margin-left:8px;font-size:12.5px;font-weight:700;cursor:pointer;border:1px solid var(--line);border-radius:999px;padding:5px 11px;color:var(--accent);background:var(--accent-soft);white-space:nowrap}
.langswitch:hover{filter:brightness(1.05)}
"""


def sitemap(items):
    """사이트맵을 새로 쓰되, 기존 sitemap.xml에 있던 URL(예: /margin-check/ 같은 다른 경로)은
    지우지 않고 그대로 보존한다."""
    today = "2026-12-16"
    urls = [("", "daily", "1.0"), ("tech/", "daily", "0.9"), ("home/", "daily", "0.9"),
            ("beauty/", "daily", "0.9"), ("outdoor/", "daily", "0.9"), ("digital/", "weekly", "0.9"),
            ("daily/", "weekly", "0.8"),
            ("guides/", "weekly", "0.8"),
            ("guides/store-break-even-guide.html", "monthly", "0.7"),
            ("guides/robot-vacuum-maintenance-guide.html", "monthly", "0.7"),
            ("guides/2027-startup-numbers-guide.html", "monthly", "0.7"),
            ("guides/seol-gift-under-50000.html", "monthly", "0.7"),
            ("guides/heavy-food-to-door.html", "monthly", "0.7"),
            ("guides/right-refill-for-your-machine.html", "monthly", "0.7")]
    rows = ["<?xml version=\"1.0\" encoding=\"UTF-8\"?>",
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    seen = set()
    for path, freq, prio in urls:
        loc = f"{SITE}/{path}"
        seen.add(loc)
        rows.append(f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod>"
                    f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>")
    for name in ("Finance_FCST_Sample.pdf", "AI_Prompt_Kit_Sample.pdf", "Outdoor_Planner_Sample.pdf"):
        loc = f"{SITE}/samples/{name}"
        seen.add(loc)
        rows.append(f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod></url>")
    # 기존 sitemap.xml에 있던 다른 URL은 지우지 않고 그대로 둔다.
    xml_path = ROOT / "sitemap.xml"
    if xml_path.exists():
        for m in re.finditer(r"<url>.*?</url>", xml_path.read_text(encoding="utf-8"), re.S):
            block = m.group(0)
            loc_m = re.search(r"<loc>(.*?)</loc>", block)
            if loc_m and loc_m.group(1).strip() not in seen:
                seen.add(loc_m.group(1).strip())
                rows.append("  " + block.strip())
    rows.append("</urlset>")
    return "\n".join(rows) + "\n"


ROBOTS = f"""User-agent: *
Allow: /
Disallow: /products/

Sitemap: {SITE}/sitemap.xml
"""


def main():
    import sys
    items = load_catalog()
    (ROOT / "data/catalog.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    for key in CATS:
        if key == "digital":
            # /digital/ is hand-maintained (shop planner, copy, screens). Never
            # regenerate it by default; pass --with-digital to overwrite on purpose.
            if "--with-digital" not in sys.argv:
                print("digital/index.html — skipped (hand-edited; use --with-digital to regenerate)")
                continue
            out = digital_page()
        else:
            out = page(key, [i for i in items if i["category"] == key])
        d = ROOT / key
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(out, encoding="utf-8")
        n = len([i for i in items if i["category"] == key])
        print(f"{key}/index.html — {n} items, {len(out):,} bytes")
    # new-arrivals snippet for the index page
    new = [i for i in items if not i.get("legacy")]
    rows = []
    for n, i in enumerate(new, 1):
        low = f'다나와 {money(i["marketLow"])}' if i.get("marketLow") else ""
        rows.append(f"""        <li>
          <a class="na-main" href="{i['category']}/">
            <span class="na-no">{n:02d}</span>
            <span><b>{html.escape(i['title'])}</b><small>{html.escape(i.get('model') or '')} · {html.escape(i['badge'])}</small></span>
          </a>
          <span class="na-price"><b>{money(i['coupangPrice'])}</b><small>{low}</small></span>
          <a class="na-buy" href="{i['link']}" data-affiliate-slot="{i['id']}" data-coupang-price="{i['coupangPrice']}" rel="sponsored nofollow noopener" target="_blank">쿠팡</a>
        </li>""")
    snippet = "\n".join(rows)
    (ROOT / "data/index-newarrivals.html").write_text(snippet, encoding="utf-8")
    print(f"data/index-newarrivals.html — {len(new)} rows")
    (ROOT / "sitemap.xml").write_text(sitemap(items), encoding="utf-8")
    (ROOT / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    print("sitemap.xml · robots.txt written")


if __name__ == "__main__":
    main()
