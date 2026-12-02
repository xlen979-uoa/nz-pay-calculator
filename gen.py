"""Generate long-tail SEO pages (salary/<n>/, hourly/<n>/), sitemap.xml, robots.txt."""
from pathlib import Path
import datetime as dt

ROOT = Path(__file__).parent
BASE = "https://xlen979-uoa.github.io/nz-pay-calculator/"
BANDS = [(15600, .105), (53500, .175), (78100, .30), (180000, .33), (float("inf"), .39)]


def tax(i):
    t, prev = 0, 0
    for top, r in BANDS:
        if i > prev: t += (min(i, top) - prev) * r
        prev = top
    return t


def ietc(i):
    return 0 if i < 24000 or i > 70000 else max(0, 520 - max(0, i - 66000) * .13)


def breakdown(g, sl=False):
    rows = [("Gross pay", g), ("PAYE tax", -tax(g))]
    if ietc(g): rows.append(("IETC credit", ietc(g)))
    rows += [("ACC earners' levy (1.75%)", -min(g, 156641) * .0175), ("KiwiSaver (3.5%)", -g * .035)]
    if sl: rows.append(("Student loan (12%)", -max(0, g - 24128) * .12))
    rows.append(("Take-home pay", sum(v for _, v in rows)))
    return rows


m = lambda v: f"${v:,.0f}"


def table(rows):
    body = "".join(
        f"<tr{' class=total' if k == 'Take-home pay' else ''}><td>{k}</td>" + "".join(f"<td>{m(v / d)}</td>" for d in (1, 12, 26, 52)) + "</tr>"
        for k, v in rows)
    return f"<table><thead><tr><th></th><th>Year</th><th>Month</th><th>Fortnight</th><th>Week</th></tr></thead><tbody>{body}</tbody></table>"


CSS = (ROOT / "index.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700;800&display=swap" rel="stylesheet">'
HEADER = f'<header class="top"><a class="mark" href="{BASE}"><span>PL</span>Payslip Lab</a><a href="{BASE}salaries/">Salary tables</a><a href="{BASE}minimum-wage-2027/">Minimum wage 2027</a><a href="{BASE}#planner">Budget planner</a></header>'
FOOT = '<footer>Payslip Lab is independent and not affiliated with Inland Revenue. Estimates for one main job (tax code M), tax year 1 April 2026 to 31 March 2027. Not tax advice; check <a href="https://www.ird.govt.nz/">ird.govt.nz</a>.</footer>'


import json as _json


def esct(i):
    return .105 if i <= 18720 else .175 if i <= 64200 else .30 if i <= 93720 else .33 if i <= 216000 else .39


def insights(gross, label):
    """Page-specific analysis + FAQ schema so each page is genuinely different."""
    rate = next(r for t, r in BANDS if gross <= t)
    nxt = next((t for t, r in BANDS if gross < t), None)
    acc = .0175 if gross < 156641 else 0
    keep = 1 - rate - acc - .035
    keep_sl = keep - (.12 if gross > 24128 else 0)
    net = breakdown(gross)[-1][1]
    raise5 = breakdown(gross + 5000)[-1][1] - net
    sl = max(0, gross - 24128) * .12
    emp = gross * .035 * (1 - esct(gross * 1.035))
    ie = ietc(gross)
    to_next = f" You have {m(nxt - gross)} of income left before the next tax band starts." if nxt and nxt != float("inf") else ""
    ietc_txt = (f"At this income you can get {m(ie)} a year of Independent Earner Tax Credit (IETC), already included above, as long as you don't get Working for Families, a main benefit, NZ Super or a student allowance."
                if ie else "At this income you are not eligible for the Independent Earner Tax Credit (IETC), which only applies between $24,000 and $70,000.")
    html = f"""<h2>What {label} means for you</h2>
<p><strong>Tax band.</strong> The top part of your income is taxed at {rate * 100:.1f}%. Your overall (effective) income tax rate is {tax(gross) / gross * 100:.1f}%.{to_next}</p>
<p><strong>Each extra dollar.</strong> Of every extra dollar you earn, you keep about {keep * 100:.0f} cents after tax, ACC and 3.5% KiwiSaver ({max(keep_sl, 0) * 100:.0f} cents if you're repaying a student loan). A {m(5000)} pay rise would add about {m(raise5 / 52)} a week to your take-home pay.</p>
<p><strong>Student loan.</strong> If you have a student loan, {m(sl)} a year ({m(sl / 52)} a week) goes to repayments: 12% of everything over {m(24128)}.</p>
<p><strong>KiwiSaver.</strong> At the 3.5% default you put in {m(gross * .035)} a year, and your employer adds about {m(emp)} after employer contribution tax.</p>
<p><strong>IETC.</strong> {ietc_txt}</p>"""
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f"How much is {label} after tax in NZ?",
         "acceptedAnswer": {"@type": "Answer", "text": f"About {m(net)} a year, {m(net / 12)} a month or {m(net / 52)} a week in the 2026-27 tax year, after PAYE, ACC (1.75%) and KiwiSaver at 3.5%, with no student loan."}},
        {"@type": "Question", "name": f"What tax bracket is {label} in New Zealand?",
         "acceptedAnswer": {"@type": "Answer", "text": f"The top part of the income is taxed at {rate * 100:.1f}%. The effective income tax rate is {tax(gross) / gross * 100:.1f}%."}},
        {"@type": "Question", "name": f"How much student loan repayment on {label} in NZ?",
         "acceptedAnswer": {"@type": "Answer", "text": f"{m(sl)} a year ({m(sl / 52)} a week): 12% of income above the {m(24128)} repayment threshold."}}]}
    return html, '<script type="application/ld+json">' + _json.dumps(faq) + "</script>"


def page(path, title, desc, h1, lead, gross, nav, label=None):
    net = breakdown(gross)[-1][1]
    net_sl = breakdown(gross, True)[-1][1]
    extra, schema = insights(gross, label or m(gross))
    html = f"""<!DOCTYPE html><html lang="en-NZ"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{BASE}{path}">{FONTS}<style>{CSS}</style>{schema}</head>
<body>{HEADER}<main>
<h1>{h1}</h1><p class="lead">{lead}</p>
<section class="card"><div class="slip-head"><span>Payslip estimate</span><span>KiwiSaver 3.5% · no student loan</span></div>
<div class="big">{m(net / 52)} / week · {m(net)} / year</div>{table(breakdown(gross))}
<p class="note">Effective tax rate {tax(gross) / gross * 100:.1f}%. With a student loan, take-home is {m(net_sl)} a year ({m(net_sl / 52)} a week).</p></section>
<div class="prose" style="margin-top:32px">{extra}</div>
<section class="cta"><strong>Different KiwiSaver rate, a student loan, or other hours?</strong> <a href="{BASE}">Put your own numbers into the calculator</a>.</section>
<section class="product"><div><h2>Know where the {m(net / 12)} a month goes</h2><p>The Payslip Lab budget spreadsheet starts from your take-home pay, splits it into bills, savings and spending, and tracks each month of the tax year.</p></div><a class="buy" href="https://buy.stripe.com/28EcN51oBa5Q0st4Gk2VG00">Get it for NZ$12<small>Excel and Google Sheets</small></a></section>
<h2>Nearby amounts</h2><p>{nav}</p>
</main>{FOOT}</body></html>"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


urls = [""]
salaries = list(range(20000, 200001, 1000)) + [250000, 300000]
for s in salaries:
    near = [x for x in salaries if abs(x - s) <= 5000 and x != s]
    nav = " · ".join(f'<a href="{BASE}salary/{x}/">{m(x)}</a>' for x in near)
    net = breakdown(s)[-1][1]
    page(f"salary/{s}/", f"{m(s)} After Tax NZ 2026-27 | Take Home Pay on {s // 1000}k",
         f"On a {m(s)} salary in New Zealand you take home {m(net)} a year ({m(net / 52)} a week) after PAYE, ACC and 3.5% KiwiSaver in 2026-27.",
         f"{m(s)} after tax in NZ", f"If you earn {m(s)} a year in New Zealand, your take-home pay is about <strong>{m(net)}</strong> a year, {m(net / 12)} a month or {m(net / 52)} a week.",
         s, nav)
    urls.append(f"salary/{s}/")

hours = [h / 2 for h in range(47, 121)]  # $23.50 .. $60.00
for h in hours:
    g = h * 40 * 52
    slug = f"{h:g}".replace(".", "-")
    near = [x for x in hours if abs(x - h) <= 2 and x != h]
    nav = " · ".join(f'<a href="{BASE}hourly/{f"{x:g}".replace(".", "-")}/">${x:.2f}/hr</a>' for x in near)
    net = breakdown(g)[-1][1]
    page(f"hourly/{slug}/", f"${h:.2f} an Hour After Tax NZ 2026-27 | Weekly Take Home Pay",
         f"Earning ${h:.2f} an hour for 40 hours a week in NZ you take home {m(net / 52)} a week after PAYE, ACC and KiwiSaver (2026-27).",
         f"${h:.2f} an hour after tax in NZ", f"At ${h:.2f} an hour and 40 hours a week ({m(g)} a year), you take home about <strong>{m(net / 52)}</strong> a week or {m(net)} a year.",
         g, nav, f"${h:.2f} an hour")
    urls.append(f"hourly/{slug}/")

# hub page
links = "".join(f'<li><a href="{BASE}salary/{s}/">{m(s)} after tax</a></li>' for s in salaries)
hl = "".join(f'<li><a href="{BASE}hourly/{f"{h:g}".replace(".", "-")}/">${h:.2f} an hour after tax</a></li>' for h in hours)
(ROOT / "salaries").mkdir(exist_ok=True)
(ROOT / "salaries/index.html").write_text(f"""<!DOCTYPE html><html lang="en-NZ"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>NZ Salary After Tax Table 2026-27 | Every Salary & Hourly Rate</title><meta name="description" content="Take-home pay for every NZ salary from $20,000 to $300,000 and hourly rates from $23.50 to $60, 2026-27 tax year.">
<link rel="canonical" href="{BASE}salaries/"><style>{CSS} ul{{columns:3 180px}}</style>{FONTS}</head><body>{HEADER}<main>
<h1>Take-home pay for every NZ salary, 2026-27</h1>
<h2>Annual salaries</h2><ul>{links}</ul><h2>Hourly rates (40 hours a week)</h2><ul>{hl}</ul></main>{FOOT}</body></html>""", encoding="utf-8")
urls.append("salaries/")
urls.append("minimum-wage-2027/")  # hand-written page; listed here so regenerating keeps it in the sitemap

today = dt.date.today().isoformat()
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                  + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
print(len(urls), "urls")
