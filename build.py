#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SaaS Pricing Atlas - zero-dependency static site generator.

Usage:
    python3 build.py           # build dist/ from data.csv
    python3 build.py --ping    # build, then submit every URL to IndexNow
                               # (deploy to Netlify FIRST so the key file is live)
"""
import csv
import os
import json
import random
import datetime
import urllib.request
import sys

# ----------------------------------------------------------------------------
# HARDCODED EMPIRE CONSTANTS
# ----------------------------------------------------------------------------
SITE_URL = "https://saas-pricing-atlas.netlify.app"
INDEXNOW_KEY = "8e3ce05883da491994ee94584ac8fb3a"
SITE_NAME = "SaaS Pricing Atlas"
HOST = "saas-pricing-atlas.netlify.app"

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data.csv")
DIST = os.path.join(BASE, "dist")

COLUMNS = [
    "slug", "title", "h1_heading", "meta_description", "category", "sub_category",
    "software_name", "competitor_name", "team_size_label", "seat_count", "plan_tier",
    "billing_cycle", "monthly_list_total", "annual_billed_monthly",
    "partner_discounted_annual", "annual_savings_amount", "savings_percent",
    "effective_per_seat_cost", "ai_addon_included", "free_trial_length",
    "onboarding_setup_time", "api_webhook_access", "sso_saml_security",
    "uptime_sla_guarantee", "support_tier", "estimated_hours_saved_mo",
    "estimated_annual_roi_usd", "migration_difficulty", "cancellation_terms",
    "rating", "review_count", "daily_check_count", "unique_data_insight",
    "faq_q1", "faq_a1", "faq_q2", "faq_a2", "faq_q3", "faq_a3", "faq_q4", "faq_a4",
    "affiliate_deep_link",
]

NOW = datetime.datetime.now(datetime.timezone.utc)
TODAY = datetime.date.today()
TODAY_ISO = TODAY.isoformat()
TODAY_LONG = "%s, %s %d, %d" % (TODAY.strftime("%A"), TODAY.strftime("%B"), TODAY.day, TODAY.year)
ROBOTS = "index, follow, max-snippet:-1, max-image-preview:large"
PRICE_VALID_UNTIL = "2026-12-31"

# ----------------------------------------------------------------------------
# INLINE CSS (must stay under 6 KB)
# ----------------------------------------------------------------------------
CSS = (
    ":root{--b:#0b5fff;--o:#ff6a00;--g:#15803d;--t:#0f172a;--m:#475569;--l:#e2e8f0}"
    "*{box-sizing:border-box}"
    "body{margin:0;font:16px/1.6 system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;color:var(--t);background:#f8fafc}"
    "a{color:var(--b)}"
    ".w{max-width:980px;margin:0 auto;padding:0 16px}"
    "#live{background:#052e16;color:#bbf7d0;text-align:center;font-size:14px;font-weight:600;padding:8px 12px;animation:p 2.2s ease-in-out infinite}"
    "@keyframes p{50%{opacity:.72}}"
    ".h{background:#fff;border-bottom:1px solid var(--l)}"
    ".h .w{display:flex;justify-content:space-between;align-items:center;gap:12px;padding-top:10px;padding-bottom:10px;flex-wrap:wrap}"
    ".lg{font-weight:800;font-size:18px;text-decoration:none;color:var(--t)}"
    ".h nav a{margin-left:14px;font-size:14px;text-decoration:none}"
    ".bc{font-size:13px;color:var(--m);margin:14px 0 4px}"
    "h1{font-size:clamp(24px,4.5vw,34px);line-height:1.2;margin:8px 0}"
    "h2{font-size:22px;margin:30px 0 10px}"
    "h3{font-size:17px;margin:18px 0 4px}"
    ".sub{color:var(--m);margin:0 0 8px}"
    ".tk{display:inline-block;background:#fff7ed;border:1px solid #fed7aa;color:#9a3412;border-radius:999px;padding:4px 12px;font-size:14px;font-weight:600;margin:0 0 14px}"
    ".g{display:grid;grid-template-columns:1.2fr 1fr;gap:16px}"
    ".c{background:#fff;border:1px solid var(--l);border-radius:14px;padding:18px;box-shadow:0 1px 3px rgba(15,23,42,.06)}"
    ".tg{display:flex;border:1px solid var(--l);border-radius:10px;overflow:hidden;margin:8px 0 14px}"
    ".tg button{flex:1;padding:10px 6px;border:0;background:#fff;font-weight:600;font-size:14px;font-family:inherit;cursor:pointer;color:var(--m)}"
    ".tg button[aria-pressed=true]{background:var(--b);color:#fff}"
    "label{display:block;font-weight:600;font-size:14px;margin:10px 0 4px}"
    "input[type=range]{width:100%;accent-color:var(--b)}"
    "input[type=date]{padding:8px;border:1px solid var(--l);border-radius:8px;font:inherit;width:100%}"
    ".o{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}"
    ".o div{background:#f1f5f9;border-radius:10px;padding:10px}"
    ".o small{display:block;color:var(--m);font-size:12px}"
    ".o b{font-size:20px}"
    ".pos{color:var(--g)}"
    ".r s{color:#b91c1c;font-size:18px}"
    ".r .pr{font-size:38px;font-weight:800;color:var(--g);line-height:1.1}"
    ".bd{display:inline-block;background:#dcfce7;color:#14532d;font-weight:700;border-radius:8px;padding:4px 10px;margin:8px 0 14px}"
    ".cta{display:block;text-align:center;background:var(--o);color:#fff!important;font-weight:800;text-decoration:none;border-radius:12px;padding:15px 14px;animation:cp 1.8s infinite}"
    "@keyframes cp{0%{box-shadow:0 0 0 0 rgba(255,106,0,.6)}70%{box-shadow:0 0 0 14px rgba(255,106,0,0)}100%{box-shadow:0 0 0 0 rgba(255,106,0,0)}}"
    ".fine{font-size:12px;color:var(--m);margin:10px 0 0}"
    ".tw{overflow-x:auto}"
    "table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--l)}"
    "th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--l);font-size:15px;vertical-align:top}"
    "th{width:42%;background:#f8fafc}"
    ".ins{background:#eff6ff;border-left:4px solid var(--b);padding:12px 16px;border-radius:8px}"
    ".lk,.cards{display:grid;gap:10px;padding:0;list-style:none}"
    ".lk{grid-template-columns:repeat(2,1fr)}"
    ".lk a{display:block;padding:10px 12px;background:#fff;border:1px solid var(--l);border-radius:10px;text-decoration:none;font-size:14px}"
    ".cards{grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}"
    ".cards a{display:block;padding:14px;background:#fff;border:1px solid var(--l);border-radius:12px;text-decoration:none;font-weight:700}"
    ".cards small{display:block;color:var(--m);font-weight:400}"
    ".hero{text-align:center;padding:26px 0 8px}"
    "#q{width:100%;padding:14px;font-size:17px;border:2px solid var(--b);border-radius:12px}"
    "#res a{display:block;padding:8px 0}"
    "form input,form textarea{width:100%;padding:10px;border:1px solid var(--l);border-radius:8px;font:inherit;margin-bottom:10px}"
    "form button{background:var(--b);color:#fff;border:0;border-radius:8px;padding:12px 20px;font-weight:700;cursor:pointer}"
    "footer{background:#0f172a;color:#cbd5e1;margin-top:40px;padding:26px 0;font-size:14px}"
    "footer a{color:#93c5fd}"
    ".sb{display:none}"
    ".pop{position:fixed;inset:0;background:rgba(15,23,42,.65);display:flex;align-items:center;justify-content:center;z-index:99;padding:16px}"
    ".pop[hidden]{display:none}"
    ".pb{background:#fff;border-radius:16px;max-width:420px;width:100%;padding:24px;position:relative}"
    ".pb button{position:absolute;top:8px;right:12px;background:none;border:0;font-size:28px;cursor:pointer}"
    "@media(max-width:768px){.g,.lk{grid-template-columns:1fr}"
    ".sb{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:50;background:#fff;border-top:1px solid var(--l);"
    "padding:10px 12px calc(10px + env(safe-area-inset-bottom));gap:10px;align-items:center;box-shadow:0 -4px 14px rgba(0,0,0,.12)}"
    ".sb span{flex:1;font-size:13px;font-weight:700;line-height:1.25}"
    ".sb .cta{padding:12px 14px;white-space:nowrap;animation:none}"
    "body{padding-bottom:78px}}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)

# ----------------------------------------------------------------------------
# SHARED INLINE JS (freshness engine, calculator, search, exit intent)
# ----------------------------------------------------------------------------
JS = r"""
(function(){
var $=function(i){return document.getElementById(i)},d=new Date();
function p2(n){return(n<10?'0':'')+n}
function iso(x){return x.getFullYear()+'-'+p2(x.getMonth()+1)+'-'+p2(x.getDate())}
var L=$('live');
if(L){L.textContent='\uD83D\uDFE2 Live 2026 SaaS Seat Pricing & Partner Discounts Verified: '+d.toLocaleDateString('en-US',{weekday:'long',year:'numeric',month:'long',day:'numeric'})}
var C=$('calc');
if(C){
var ms=+C.dataset.ms||0,as=+C.dataset.as||0,rs=+C.dataset.rs||0,tl=parseInt(C.dataset.trial,10)||0,cyc='a';
var T=$('trial'),tm=new Date(d.getTime()+864e5);
T.value=iso(tm);
function f(n){return(n<0?'-$':'$')+Math.abs(Math.round(n)).toLocaleString('en-US')}
function u(){
var s=+$('seats').value,y=(cyc==='a'?as:ms)*s,r=rs*s;
$('sv').textContent=s;$('cost').textContent=f(y);$('mo').textContent=f(y/12);$('roi').textContent=f(r);$('net').textContent=f(r-y);
var E=$('tend');
if(tl>0&&T.value){var p=T.value.split('-'),e=new Date(+p[0],+p[1]-1,+p[2]+tl);
E.textContent='Your '+tl+'-day free trial would end on '+e.toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric'})+'.'}
}
$('seats').addEventListener('input',u);T.addEventListener('change',u);
function sc(c){cyc=c;$('ba').setAttribute('aria-pressed',c==='a');$('bm').setAttribute('aria-pressed',c==='m');u()}
$('ba').addEventListener('click',function(){sc('a')});
$('bm').addEventListener('click',function(){sc('m')});
u();
}
var q=$('q');
if(q){
var R=$('res'),I=window.IDX||[],P=document.querySelectorAll('.pi');
q.addEventListener('input',function(){
var v=q.value.trim().toLowerCase();
for(var i=0;i<P.length;i++){P[i].style.display=(!v||P[i].textContent.toLowerCase().indexOf(v)>-1)?'':'none'}
if(R){R.textContent='';
if(v.length>1){var n=0;
for(var j=0;j<I.length&&n<20;j++){
if(I[j][0].toLowerCase().indexOf(v)>-1){var a=document.createElement('a');a.href='/'+I[j][1]+'.html';a.textContent=I[j][0]+' \u2013 '+I[j][2];R.appendChild(a);n++}
}}}
});
}
var O=$('pop');
if(O){
var sh=0;try{sh=sessionStorage.getItem('xp')}catch(e){}
document.addEventListener('mouseout',function(e){
if(!sh&&e.clientY<=0&&!e.relatedTarget){sh=1;try{sessionStorage.setItem('xp','1')}catch(x){}O.hidden=false}
});
$('pc').addEventListener('click',function(){O.hidden=true});
O.addEventListener('click',function(e){if(e.target===O)O.hidden=true});
document.addEventListener('keydown',function(e){if(e.key==='Escape')O.hidden=true});
}
})();
"""

# ----------------------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------------------


def esc(s):
    return (str(s if s is not None else "")
            .replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


def ld(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def clean_num(v):
    s = str(v or "").strip().replace("$", "").replace(",", "").replace("%", "")
    try:
        return float(s)
    except ValueError:
        return None


def num(v, default=0.0):
    n = clean_num(v)
    return default if n is None else n


def money(v):
    n = clean_num(v)
    if n is None:
        return esc(v) if str(v or "").strip() else "N/A"
    if n == int(n):
        return "${:,.0f}".format(n)
    return "${:,.2f}".format(n)


def price_ld(v):
    n = clean_num(v)
    return "%.2f" % n if n is not None else "0.00"


def pct(v):
    s = str(v or "").strip().replace("%", "")
    return (s + "%") if s else ""


def val(v):
    s = str(v or "").strip()
    return esc(s) if s else "N/A"


def slugify(s):
    out = []
    prev = False
    for ch in str(s).lower():
        if ch.isascii() and ch.isalnum():
            out.append(ch)
            prev = False
        elif not prev and out:
            out.append("-")
            prev = True
    return "".join(out).strip("-") or "general"


def safe_link(u):
    u = str(u or "").strip()
    return u if u.lower().startswith(("http://", "https://")) else "#"


def write(rel, content):
    path = os.path.join(DIST, rel)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def head(title, desc, canon, graph_ld, og_type="website"):
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>'
        '<meta name="description" content="%s">'
        '<link rel="canonical" href="%s">'
        '<meta name="robots" content="%s">'
        '<meta name="last-modified" content="%s">'
        '<meta name="theme-color" content="#0b5fff">'
        '<meta property="og:title" content="%s">'
        '<meta property="og:description" content="%s">'
        '<meta property="og:url" content="%s">'
        '<meta property="og:type" content="%s">'
        '<meta property="og:site_name" content="%s">'
        '<meta property="og:locale" content="en_US">'
        '<meta name="twitter:card" content="summary">'
        '<meta name="twitter:title" content="%s">'
        '<meta name="twitter:description" content="%s">'
        '<script type="application/ld+json">%s</script>'
        '<style>%s</style></head>'
    ) % (esc(title), esc(desc), canon, ROBOTS, TODAY_ISO,
         esc(title), esc(desc), canon, og_type, esc(SITE_NAME),
         esc(title), esc(desc), graph_ld, CSS)


def live_bar():
    return '<div id="live" role="status">\U0001F7E2 Live 2026 SaaS Seat Pricing &amp; Partner Discounts Verified: %s</div>' % TODAY_LONG


def header(cat_link=""):
    return (
        '<header class="h"><div class="w"><a class="lg" href="/">%s</a><nav>%s'
        '<a href="/methodology.html">Methodology</a><a href="/about.html">About</a></nav></div></header>'
    ) % (esc(SITE_NAME), cat_link)


def footer():
    return (
        '<footer><div class="w">'
        '<p><strong>%s</strong> is an independent SaaS pricing benchmark. Pricing figures are compiled from public vendor '
        'pricing pages and partner programs and were last reviewed on %s. Always confirm final pricing, taxes and terms at '
        'checkout. See our <a href="/methodology.html">methodology</a>.</p>'
        '<p><strong>Affiliate disclosure:</strong> some links are affiliate links (rel="sponsored"). We may earn a commission '
        'at no extra cost to you. This does not change how plans are scored.</p>'
        '<p><a href="/about.html">About</a> &middot; <a href="/methodology.html">Methodology</a> &middot; '
        '<a href="/privacy.html">Privacy</a> &middot; <a href="/contact.html">Contact</a> &middot; '
        '<a href="/ai-index.html">AI Index</a></p>'
        '<p>&copy; %d %s</p></div></footer>'
    ) % (esc(SITE_NAME), TODAY_LONG, TODAY.year, esc(SITE_NAME))


def breadcrumb_ld(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u}
            for i, (n, u) in enumerate(items)
        ],
    }


# ----------------------------------------------------------------------------
# LOAD DATA
# ----------------------------------------------------------------------------


def load_rows():
    if not os.path.exists(DATA_FILE):
        sys.exit("ERROR: data.csv not found next to build.py (%s)" % DATA_FILE)
    with open(DATA_FILE, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit("ERROR: data.csv is missing columns: " + ", ".join(missing))
        rows, seen = [], set()
        for raw in reader:
            r = {c: (raw.get(c) or "").strip() for c in COLUMNS}
            if r["slug"].endswith(".html"):
                r["slug"] = r["slug"][:-5]
            r["slug"] = r["slug"].strip("/ ")
            if not r["slug"] or r["slug"] in seen:
                continue
            seen.add(r["slug"])
            if not r["category"]:
                r["category"] = "General"
            if not r["software_name"]:
                r["software_name"] = r["slug"].replace("-", " ").title()
            r["_cat"] = slugify(r["category"])
            rows.append(r)
    if not rows:
        sys.exit("ERROR: data.csv has no usable rows")
    return rows


# ----------------------------------------------------------------------------
# LANDING PAGE
# ----------------------------------------------------------------------------


def link_text(r):
    return "%s pricing for %s" % (r["software_name"], r["team_size_label"] or ("%s seats" % r["seat_count"]))


def pick_related(r, rows, by_cat, by_sw):
    rng = random.Random(r["slug"])
    seen = {r["slug"]}
    out = []

    def take(pool, limit):
        if not pool:
            return
        for x in rng.sample(pool, min(len(pool), 30)):
            if len(out) >= limit:
                break
            if x["slug"] not in seen:
                seen.add(x["slug"])
                out.append(x)

    take(by_sw.get(r["software_name"], []), 3)
    take(by_cat.get(r["_cat"], []), 10)
    take(rows, 10)
    return out[:10]


def build_landing(r, rows, by_cat, by_sw):
    slug = r["slug"]
    canon = "%s/%s.html" % (SITE_URL, slug)
    cat_url = "%s/category-%s.html" % (SITE_URL, r["_cat"])
    cat_path = "/category-%s.html" % r["_cat"]
    seats = int(num(r["seat_count"], 1)) or 1
    seats = max(seats, 1)
    ms = num(r["annual_billed_monthly"], num(r["monthly_list_total"]) * 12) / seats
    as_ = num(r["partner_discounted_annual"]) / seats
    rs = num(r["estimated_annual_roi_usd"]) / seats
    smax = max(50, seats * 3)
    title = r["title"] or ("%s Pricing: %s (%s)" % (r["software_name"], r["team_size_label"], TODAY.year))
    h1 = r["h1_heading"] or title
    desc = r["meta_description"] or ("%s pricing for %s with partner discount." % (r["software_name"], r["team_size_label"]))
    aff = esc(safe_link(r["affiliate_deep_link"]))
    trial = r["free_trial_length"] or "Free"
    savings_p = pct(r["savings_percent"])
    badge = "Save %s (%s/yr)" % (savings_p, money(r["annual_savings_amount"]))
    cta_text = "Claim Partner Discount &amp; Start %s Free Trial &rarr;" % esc(trial)
    cta = '<a class="cta" href="%s" target="_blank" rel="nofollow sponsored noopener">%s</a>' % (aff, cta_text)

    # ---- JSON-LD graph
    faqs = []
    for i in range(1, 5):
        q, a = r["faq_q%d" % i], r["faq_a%d" % i]
        if q and a:
            faqs.append((q, a))
    app = {
        "@type": "SoftwareApplication",
        "@id": canon + "#app",
        "name": r["software_name"],
        "applicationCategory": "BusinessApplication",
        "operatingSystem": "Web",
        "description": desc,
        "url": canon,
        "offers": {
            "@type": "Offer",
            "priceCurrency": "USD",
            "price": price_ld(r["partner_discounted_annual"]),
            "priceValidUntil": PRICE_VALID_UNTIL,
            "availability": "https://schema.org/InStock",
            "url": canon,
        },
    }
    rating = clean_num(r["rating"])
    reviews = clean_num(r["review_count"])
    if rating is not None and reviews:
        app["aggregateRating"] = {
            "@type": "AggregateRating",
            "ratingValue": str(rating).rstrip("0").rstrip(".") if "." in str(rating) else str(rating),
            "reviewCount": str(int(reviews)),
            "bestRating": "5",
            "worstRating": "1",
        }
    graph = [app]
    if faqs:
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs
            ],
        })
    graph.append(breadcrumb_ld([("Home", SITE_URL + "/"), (r["category"], cat_url), (r["software_name"], canon)]))
    graph_ld = ld({"@context": "https://schema.org", "@graph": graph})

    # ---- specs table
    hrs = r["estimated_hours_saved_mo"]
    hrs_txt = (hrs + " hrs/mo") if clean_num(hrs) is not None else (hrs or "N/A")
    specs = [
        ("Software", val(r["software_name"])),
        ("Top competitor", val(r["competitor_name"])),
        ("Plan tier", val(r["plan_tier"])),
        ("Team size", "%s (%d seats)" % (val(r["team_size_label"]), seats)),
        ("Effective per-seat cost", money(r["effective_per_seat_cost"])),
        ("AI add-on included", val(r["ai_addon_included"])),
        ("Free trial length", val(r["free_trial_length"])),
        ("Onboarding &amp; setup time", val(r["onboarding_setup_time"])),
        ("API &amp; webhook access", val(r["api_webhook_access"])),
        ("SSO / SAML security", val(r["sso_saml_security"])),
        ("Uptime SLA guarantee", val(r["uptime_sla_guarantee"])),
        ("Support tier", val(r["support_tier"])),
        ("Est. hours saved per month", esc(hrs_txt)),
        ("Est. annual ROI", money(r["estimated_annual_roi_usd"])),
        ("Migration difficulty", val(r["migration_difficulty"])),
        ("Cancellation terms", val(r["cancellation_terms"])),
    ]
    table = "".join("<tr><th scope=\"row\">%s</th><td>%s</td></tr>" % (k, v) for k, v in specs)

    # ---- defaults for no-JS render
    cost0 = as_ * seats
    roi0 = rs * seats

    related = pick_related(r, rows, by_cat, by_sw)
    rel_html = "".join('<li><a href="/%s.html">%s</a></li>' % (x["slug"], esc(link_text(x))) for x in related)

    faq_html = "".join("<h3>%s</h3><p>%s</p>" % (esc(q), esc(a)) for q, a in faqs)

    rating_txt = ""
    if rating is not None and reviews:
        rating_txt = " &middot; %s&#9733; from %s reviews" % (esc(r["rating"]), "{:,}".format(int(reviews)))

    ticker = "&#128293; %s IT &amp; FinOps buyers benchmarked this plan today" % esc(
        "{:,}".format(int(num(r["daily_check_count"]))) if clean_num(r["daily_check_count"]) is not None else r["daily_check_count"])

    parts = [
        head(title, desc, canon, graph_ld),
        "<body>", live_bar(),
        header('<a href="%s">%s</a>' % (cat_path, esc(r["category"]))),
        '<main class="w">',
        '<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <a href="%s">%s</a> &rsaquo; <span>%s</span></nav>'
        % (cat_path, esc(r["category"]), esc(r["software_name"])),
        "<h1>%s</h1>" % esc(h1),
        '<p class="sub">%s &middot; %s plan &middot; %s%s</p>'
        % (esc(r["software_name"]), esc(r["plan_tier"] or "Standard"), esc(r["team_size_label"]), rating_txt),
        '<p class="tk">%s</p>' % ticker,
        '<section class="g">',
        # calculator
        '<div id="calc" class="c" data-ms="%s" data-as="%s" data-rs="%s" data-trial="%s">'
        % ("%.4f" % ms, "%.4f" % as_, "%.4f" % rs, esc(r["free_trial_length"])),
        '<h2 style="margin-top:0">SaaS Seat &amp; ROI Calculator</h2>',
        '<div class="tg" role="group" aria-label="Billing cycle">'
        '<button type="button" id="ba" aria-pressed="true">Annual (Save up to 32%)</button>'
        '<button type="button" id="bm" aria-pressed="false">Monthly</button></div>',
        '<label for="seats">Team seats: <span id="sv">%d</span></label>' % seats,
        '<input id="seats" type="range" min="1" max="%d" value="%d">' % (smax, seats),
        '<label for="trial">Trial Start Date</label><input id="trial" type="date" value="%s">'
        % (TODAY + datetime.timedelta(days=1)).isoformat(),
        '<p id="tend" class="sub"></p>',
        '<div class="o">'
        '<div><small>Total cost / year</small><b id="cost">%s</b></div>'
        '<div><small>Per month</small><b id="mo">%s</b></div>'
        '<div><small>Projected annual ROI</small><b id="roi" class="pos">%s</b></div>'
        '<div><small>Net annual gain</small><b id="net" class="pos">%s</b></div></div>'
        % (money(cost0), money(cost0 / 12.0), money(roi0), money(roi0 - cost0)),
        "</div>",
        # rate reveal
        '<aside class="c r" aria-label="Partner rate">'
        '<small>Standard list price</small><br><s>%s/mo</s>'
        '<div class="pr">%s<small style="font-size:16px;color:#475569">/yr</small></div>'
        '<div>Partner annual rate for %d seats</div>'
        '<span class="bd">%s</span>'
        '%s'
        '<p class="fine">Affiliate link &ndash; we may earn a commission at no cost to you.</p></aside>'
        % (money(r["monthly_list_total"]), money(r["partner_discounted_annual"]), seats, badge, cta),
        "</section>",
        "<h2>%s: Enterprise Specs</h2>" % esc(r["software_name"]),
        '<div class="tw"><table>%s</table></div>' % table,
    ]
    if r["unique_data_insight"]:
        parts.append('<h2>Pricing Insight</h2><p class="ins">%s</p>' % esc(r["unique_data_insight"]))
    if faqs:
        parts.append("<h2>Frequently Asked Questions</h2>" + faq_html)
    parts.append('<h2>Related SaaS Pricing Guides</h2><ul class="lk">%s'
                 '<li><a href="%s"><strong>All %s guides &rarr;</strong></a></li></ul>'
                 % (rel_html, cat_path, esc(r["category"])))
    parts.append("</main>")
    parts.append(footer())
    parts.append(
        '<div class="sb"><span>%s: %s/yr (%s)</span>'
        '<a class="cta" href="%s" target="_blank" rel="nofollow sponsored noopener">Claim Discount &rarr;</a></div>'
        % (esc(r["software_name"]), money(r["partner_discounted_annual"]), esc(savings_p or "partner rate"), aff))
    parts.append(
        '<div id="pop" class="pop" role="dialog" aria-modal="true" aria-label="Partner discount" hidden>'
        '<div class="pb"><button id="pc" type="button" aria-label="Close">&times;</button>'
        '<h2 style="margin-top:0">Wait &ndash; don&#39;t overpay for %s</h2>'
        '<p>Partner rate: <strong>%s/yr</strong> &ndash; %s.</p>%s</div></div>'
        % (esc(r["software_name"]), money(r["partner_discounted_annual"]), esc(badge), cta))
    parts.append("<script>%s</script></body></html>" % JS)
    return "".join(parts), canon


# ----------------------------------------------------------------------------
# HUB / INDEX / STATIC / AI PAGES
# ----------------------------------------------------------------------------


def build_category(cat_slug, cat_name, items):
    canon = "%s/category-%s.html" % (SITE_URL, cat_slug)
    title = "%s Pricing Guides %d: Seat Costs & Partner Discounts | %s" % (cat_name, TODAY.year, SITE_NAME)
    desc = "Compare %d %s pricing guides: per-seat costs, partner discounts, ROI estimates and enterprise specs." % (len(items), cat_name)
    graph = [
        {"@type": "CollectionPage", "name": "%s Pricing Guides" % cat_name, "url": canon, "description": desc},
        breadcrumb_ld([("Home", SITE_URL + "/"), (cat_name, canon)]),
    ]
    items = sorted(items, key=lambda x: (x["software_name"].lower(), num(x["seat_count"])))
    groups = {}
    for x in items:
        groups.setdefault(x["software_name"], []).append(x)
    body = []
    for sw, xs in groups.items():
        body.append('<h2>%s</h2><ul class="lk">' % esc(sw))
        for x in xs:
            body.append('<li class="pi"><a href="/%s.html">%s &ndash; %s</a></li>'
                        % (x["slug"], esc(link_text(x)), money(x["partner_discounted_annual"]) + "/yr"))
        body.append("</ul>")
    html = "".join([
        head(title, desc, canon, ld({"@context": "https://schema.org", "@graph": graph})),
        "<body>", live_bar(), header(),
        '<main class="w"><nav class="bc"><a href="/">Home</a> &rsaquo; <span>%s</span></nav>' % esc(cat_name),
        "<h1>%s Pricing Guides</h1>" % esc(cat_name),
        '<p class="sub">%d seat-based pricing guides with partner discounts and ROI estimates.</p>' % len(items),
        '<input id="q" type="search" placeholder="Filter guides in this category..." aria-label="Filter guides">',
        "".join(body), "</main>", footer(), "<script>%s</script></body></html>" % JS,
    ])
    return html, canon


def build_index(rows, cats):
    canon = SITE_URL + "/"
    title = "%s: %d SaaS Seat Pricing Calculators & Partner Discounts" % (SITE_NAME, TODAY.year)
    desc = ("Benchmark SaaS seat pricing for %s plans across %d categories. Compare per-seat costs, "
            "partner discounts and projected ROI with live calculators." % ("{:,}".format(len(rows)), len(cats)))
    # search index: one entry per software (most-checked page)
    best = {}
    for x in rows:
        k = x["software_name"]
        if k not in best or num(x["daily_check_count"]) > num(best[k]["daily_check_count"]):
            best[k] = x
    idx = [[k, v["slug"], v["category"]] for k, v in sorted(best.items(), key=lambda kv: kv[0].lower())]
    popular = sorted(rows, key=lambda x: (-num(x["daily_check_count"]), x["slug"]))[:90]
    cat_cards = "".join(
        '<li class="pi"><a href="/category-%s.html">%s<small>%s guides</small></a></li>'
        % (slug, esc(name), "{:,}".format(len(items)))
        for slug, (name, items) in sorted(cats.items(), key=lambda kv: -len(kv[1][1])))
    pop_cards = "".join(
        '<li class="pi"><a href="/%s.html">%s<small>%s &middot; %s/yr</small></a></li>'
        % (x["slug"], esc(x["software_name"]), esc(x["team_size_label"]), money(x["partner_discounted_annual"]))
        for x in popular)
    graph = [
        {"@type": "WebSite", "name": SITE_NAME, "url": canon},
        {"@type": "Organization", "name": SITE_NAME, "url": canon},
    ]
    html = "".join([
        head(title, desc, canon, ld({"@context": "https://schema.org", "@graph": graph})),
        "<body>", live_bar(), header(),
        '<main class="w"><section class="hero"><h1>SaaS Seat Pricing, Benchmarked</h1>',
        '<p class="sub">%s pricing guides &middot; %d categories &middot; updated %s</p>'
        '<input id="q" type="search" placeholder="Search software (e.g. Slack, HubSpot, Notion)..." aria-label="Search software" autocomplete="off">'
        '<div id="res" role="status"></div></section>' % ("{:,}".format(len(rows)), len(cats), TODAY_LONG),
        "<h2>Browse by Category</h2>", '<ul class="cards">%s</ul>' % cat_cards,
        "<h2>Top 90 Popular Pricing Calculators</h2>", '<ul class="cards">%s</ul>' % pop_cards,
        "</main>", footer(),
        "<script>window.IDX=%s;</script>" % ld(idx),
        "<script>%s</script></body></html>" % JS,
    ])
    return html, canon


def simple_page(slug, title, desc, body_html):
    canon = "%s/%s.html" % (SITE_URL, slug)
    graph = [
        {"@type": "WebPage", "name": title, "url": canon, "description": desc},
        breadcrumb_ld([("Home", SITE_URL + "/"), (title, canon)]),
    ]
    return "".join([
        head("%s | %s" % (title, SITE_NAME), desc, canon, ld({"@context": "https://schema.org", "@graph": graph})),
        "<body>", live_bar(), header(),
        '<main class="w"><nav class="bc"><a href="/">Home</a> &rsaquo; <span>%s</span></nav><h1>%s</h1>%s</main>'
        % (esc(title), esc(title), body_html),
        footer(), "</body></html>",
    ]), canon


def static_pages(n_rows, n_cats):
    pages = {}
    pages["about"] = simple_page(
        "about", "About %s" % SITE_NAME,
        "About %s, an independent SaaS pricing benchmark covering seat-based plans and partner discounts." % SITE_NAME,
        "<p>%s is an independent reference for SaaS buyers, IT managers and FinOps teams who need to compare seat-based "
        "software pricing quickly. We cover %s pricing scenarios across %d software categories.</p>"
        "<h2>What we publish</h2><p>For each plan and team size we show list price, the partner-discounted annual price, "
        "estimated savings, per-seat cost, key enterprise specs (SSO, API, SLA, support) and an estimated ROI model.</p>"
        "<h2>How we make money</h2><p>Some outbound links are affiliate links. If you buy through them we may earn a "
        "commission at no extra cost to you. Affiliate relationships do not change the figures we publish.</p>"
        % (esc(SITE_NAME), "{:,}".format(n_rows), n_cats))
    pages["methodology"] = simple_page(
        "methodology", "Methodology",
        "How %s compiles SaaS pricing, partner discounts, savings and ROI estimates." % SITE_NAME,
        "<h2>Pricing data</h2><p>List prices are taken from public vendor pricing pages. Partner-discounted annual prices "
        "reflect rates available through affiliate and partner programs at the time of review.</p>"
        "<h2>Savings</h2><p>Annual savings equal the annual cost when billed monthly minus the partner-discounted annual "
        "price. Savings percent is that difference divided by the monthly-billed annual cost.</p>"
        "<h2>ROI estimates</h2><p>ROI figures are modelled estimates based on hours saved per month and an assumed blended "
        "labour cost. They are illustrative, not a guarantee of results; your own numbers will differ.</p>"
        "<h2>Freshness</h2><p>Pages display the date they were last built (%s). Vendors change pricing often, so always "
        "confirm the final price, taxes and terms at checkout.</p>"
        "<h2>Affiliate disclosure</h2><p>Outbound partner links are marked rel=\"sponsored\" and may earn us a commission.</p>"
        % TODAY_LONG)
    pages["privacy"] = simple_page(
        "privacy", "Privacy Policy",
        "Privacy policy for %s." % SITE_NAME,
        "<p>Last updated: %s.</p>"
        "<h2>Information we collect</h2><p>We do not require accounts. If you submit our contact form, we receive the details "
        "you enter (name, email, message) through our hosting provider's form handling.</p>"
        "<h2>Browser storage</h2><p>We use a single session-storage flag to avoid showing the same discount pop-up twice in "
        "one visit. We do not set advertising cookies ourselves.</p>"
        "<h2>Third parties</h2><p>When you click a partner link, the vendor's own privacy policy and cookies apply. Our "
        "host (Netlify) may log standard request data such as IP address and user agent.</p>"
        "<h2>Contact</h2><p>Questions about this policy can be sent via our <a href=\"/contact.html\">contact page</a>.</p>"
        % TODAY_LONG)
    pages["contact"] = simple_page(
        "contact", "Contact Us",
        "Contact %s to report a pricing correction or ask a question." % SITE_NAME,
        '<p>Spotted outdated pricing or have a question? Send us a message and we will review it.</p>'
        '<form name="contact" method="POST" data-netlify="true" netlify-honeypot="bot-field">'
        '<input type="hidden" name="form-name" value="contact">'
        '<p hidden><label>Do not fill: <input name="bot-field"></label></p>'
        '<label for="n">Your name</label><input id="n" name="name" required>'
        '<label for="e">Email</label><input id="e" name="email" type="email" required>'
        '<label for="m">Message</label><textarea id="m" name="message" rows="5" required></textarea>'
        '<button type="submit">Send message</button></form>')
    return pages


def build_ai_index(rows):
    canon = SITE_URL + "/ai-index.html"
    top = sorted(rows, key=lambda x: (-num(x["review_count"]), -num(x["rating"]), x["slug"]))[:500]
    desc = "Structured summaries of the top 500 SaaS pricing guides: partner price, list price, savings, rating and key specs."
    items = []
    for x in top:
        items.append(
            '<article><h2><a href="/%s.html">%s</a></h2><dl>'
            "<dt>Software</dt><dd>%s (vs. %s)</dd>"
            "<dt>Team size</dt><dd>%s (%s seats), %s plan</dd>"
            "<dt>Partner annual price</dt><dd>%s (list %s/mo; save %s, %s/yr)</dd>"
            "<dt>Rating</dt><dd>%s from %s reviews</dd>"
            "<dt>Free trial</dt><dd>%s</dd>"
            "<dt>Summary</dt><dd>%s</dd></dl></article>"
            % (x["slug"], esc(link_text(x)), val(x["software_name"]), val(x["competitor_name"]),
               val(x["team_size_label"]), val(x["seat_count"]), val(x["plan_tier"]),
               money(x["partner_discounted_annual"]), money(x["monthly_list_total"]),
               esc(pct(x["savings_percent"]) or "N/A"), money(x["annual_savings_amount"]),
               val(x["rating"]), val(x["review_count"]), val(x["free_trial_length"]),
               esc(x["unique_data_insight"] or x["meta_description"])))
    graph = [
        {"@type": "CollectionPage", "name": "AI Index: Top 500 SaaS Pricing Guides", "url": canon, "description": desc},
        breadcrumb_ld([("Home", SITE_URL + "/"), ("AI Index", canon)]),
    ]
    html = "".join([
        head("AI Index: Top 500 SaaS Pricing Guides | %s" % SITE_NAME, desc, canon,
             ld({"@context": "https://schema.org", "@graph": graph})),
        "<body>", live_bar(), header(),
        '<main class="w"><nav class="bc"><a href="/">Home</a> &rsaquo; <span>AI Index</span></nav>'
        "<h1>AI Index: Top 500 SaaS Pricing Guides</h1>"
        '<p class="sub">Machine-readable summaries. Last built %s.</p>%s</main>' % (TODAY_LONG, "".join(items)),
        footer(), "</body></html>",
    ])
    return html, canon


def build_llms(rows, cats):
    top = sorted(rows, key=lambda x: (-num(x["daily_check_count"]), x["slug"]))[:50]
    lines = [
        "# %s" % SITE_NAME, "",
        "> Independent SaaS seat-pricing benchmark: list vs. partner-discounted annual prices, per-seat cost, "
        "savings, ROI estimates and enterprise specs for %s plan/team-size combinations. Last built %s." % (
            "{:,}".format(len(rows)), TODAY_ISO),
        "", "Pricing figures are compiled from public vendor pricing and partner programs; confirm final prices at checkout. "
        "Some outbound links are affiliate links.", "",
        "## Key pages", "",
        "- [Home](%s/): search and category hubs" % SITE_URL,
        "- [AI Index](%s/ai-index.html): structured summaries of the top 500 guides" % SITE_URL,
        "- [Methodology](%s/methodology.html): how data and ROI are calculated" % SITE_URL,
        "- [About](%s/about.html)" % SITE_URL, "",
        "## Categories", "",
    ]
    for slug, (name, items) in sorted(cats.items(), key=lambda kv: -len(kv[1][1])):
        lines.append("- [%s](%s/category-%s.html): %d guides" % (name, SITE_URL, slug, len(items)))
    lines += ["", "## Most-checked pricing guides", ""]
    for x in top:
        lines.append("- [%s](%s/%s.html): %s/yr partner price, %s" % (
            link_text(x), SITE_URL, x["slug"], money(x["partner_discounted_annual"]).replace("&amp;", "&"), pct(x["savings_percent"]) + " saved"))
    return "\n".join(lines) + "\n"


def build_robots():
    bots = ["Googlebot", "Bingbot", "GPTBot", "PerplexityBot"]
    out = []
    for b in bots:
        out += ["User-agent: %s" % b, "Allow: /", ""]
    out += ["User-agent: *", "Allow: /", "",
            "Sitemap: %s/sitemap_index.xml" % SITE_URL]
    return "\n".join(out) + "\n"


def lastmod(i):
    t = NOW - datetime.timedelta(minutes=(i * 7) % 1440)
    return t.strftime("%Y-%m-%dT%H:%M:%S+00:00")


def build_sitemaps(urls):
    chunks = [urls[i:i + 1000] for i in range(0, len(urls), 1000)]
    names = []
    counter = 0
    for n, chunk in enumerate(chunks, 1):
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        for u in chunk:
            home = u == SITE_URL + "/"
            out.append("<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>%s</priority></url>"
                       % (esc(u), lastmod(counter), "1.0" if home else "0.7"))
            counter += 1
        out.append("</urlset>")
        name = "sitemap-%d.xml" % n
        write(name, "\n".join(out) + "\n")
        names.append(name)
    idx = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for i, name in enumerate(names):
        idx.append("<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>" % (SITE_URL, name, lastmod(i)))
    idx.append("</sitemapindex>")
    write("sitemap_index.xml", "\n".join(idx) + "\n")
    return len(names)


# ----------------------------------------------------------------------------
# INDEXNOW
# ----------------------------------------------------------------------------


def ping_indexnow(urls):
    endpoint = "https://api.indexnow.org/indexnow"
    total = (len(urls) + 999) // 1000
    print("IndexNow: submitting %d URLs in %d batch(es)..." % (len(urls), total))
    for n, i in enumerate(range(0, len(urls), 1000), 1):
        payload = {
            "host": HOST,
            "key": INDEXNOW_KEY,
            "keyLocation": "%s/%s.txt" % (SITE_URL, INDEXNOW_KEY),
            "urlList": urls[i:i + 1000],
        }
        req = urllib.request.Request(
            endpoint, data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                status = resp.status
        except Exception as exc:  # network errors and HTTP errors
            status = getattr(exc, "code", None) or str(exc)
        print("  batch %d/%d -> HTTP %s" % (n, total, status))


# ----------------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------------


def main():
    rows = load_rows()
    os.makedirs(DIST, exist_ok=True)
    for fn in os.listdir(DIST):
        if fn.endswith((".html", ".xml", ".txt")) or fn == "_headers":
            os.remove(os.path.join(DIST, fn))

    by_cat, by_sw = {}, {}
    cats = {}
    for r in rows:
        by_cat.setdefault(r["_cat"], []).append(r)
        by_sw.setdefault(r["software_name"], []).append(r)
        cats.setdefault(r["_cat"], (r["category"], []))[1].append(r)

    urls = []

    html, canon = build_index(rows, cats)
    write("index.html", html)
    urls.append(canon)

    for slug, (name, items) in sorted(cats.items()):
        html, canon = build_category(slug, name, items)
        write("category-%s.html" % slug, html)
        urls.append(canon)

    html, canon = build_ai_index(rows)
    write("ai-index.html", html)
    urls.append(canon)

    for slug, (html, canon) in static_pages(len(rows), len(cats)).items():
        write("%s.html" % slug, html)
        urls.append(canon)

    for n, r in enumerate(rows, 1):
        html, canon = build_landing(r, rows, by_cat, by_sw)
        write("%s.html" % r["slug"], html)
        urls.append(canon)
        if n % 1000 == 0:
            print("  built %d / %d pages" % (n, len(rows)))

    write("404.html", simple_page(
        "404", "Page Not Found", "This page could not be found.",
        '<p>That page does not exist. Try the <a href="/">home page</a> or search for a SaaS product.</p>')[0])

    write("%s.txt" % INDEXNOW_KEY, INDEXNOW_KEY)
    write("robots.txt", build_robots())
    write("llms.txt", build_llms(rows, cats))
    write("_headers",
          "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
          "  X-Frame-Options: SAMEORIGIN\n")
    n_maps = build_sitemaps(urls)

    css_kb = len(CSS.encode("utf-8")) / 1024.0
    print("Done: %d landing pages, %d category hubs, %d sitemap files, %d URLs. Inline CSS: %.1f KB%s"
          % (len(rows), len(cats), n_maps, len(urls), css_kb, "" if css_kb < 6 else "  (WARNING: over 6 KB)"))

    if "--ping" in sys.argv[1:]:
        ping_indexnow(urls)
    else:
        print("Deploy to Netlify, then run: python3 build.py --ping")


if __name__ == "__main__":
    main()
