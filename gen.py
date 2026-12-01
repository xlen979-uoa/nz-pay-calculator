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
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">'
HEADER = f'<header class="top"><a class="mark" href="{BASE}">Payslip<span>Lab</span></a><a href="{BASE}salaries/">Salary tables</a></header>'
FOOT = '<footer>Payslip Lab is independent and not affiliated with Inland Revenue. Estimates for one main job (tax code M), tax year 1 April 2026 to 31 March 2027. Not tax advice; check <a href="https://www.ird.govt.nz/">ird.govt.nz</a>.</footer>'


def page(path, title, desc, h1, lead, gross, nav):
    net = breakdown(gross)[-1][1]
    net_sl = breakdown(gross, True)[-1][1]
    html = f"""<!DOCTYPE html><html lang="en-NZ"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{BASE}{path}">{FONTS}<style>{CSS}</style></head>
<body>{HEADER}<main>
<h1>{h1}</h1><p class="lead">{lead}</p>
<section class="card slip" style="margin-top:26px"><div class="slip-head"><span>Payslip estimate</span><span>KiwiSaver 3.5% · no student loan</span></div>
<div class="big">{m(net / 52)} / week · {m(net)} / year</div>{table(breakdown(gross))}
<p class="note">Effective tax rate {tax(gross) / gross * 100:.1f}%. With a student loan, take-home is {m(net_sl)} a year ({m(net_sl / 52)} a week).</p></section>
<section class="card cta"><strong>Different KiwiSaver rate, a student loan, or other hours?</strong> <a href="{BASE}">Put your own numbers into the calculator</a>.</section>
<section class="card cta"><strong>Know where the {m(net / 12)} a month goes.</strong> The Payslip Lab budget spreadsheet starts from your take-home pay and splits it into bills, savings and spending, with a month-by-month tracker for the tax year.<br><a class="buy" href="https://buy.stripe.com/28EcN51oBa5Q0st4Gk2VG00">Get the budget planner, NZ$12<small>Excel · Google Sheets</small></a></section>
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
         g, nav)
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

today = dt.date.today().isoformat()
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                  + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
print(len(urls), "urls")
