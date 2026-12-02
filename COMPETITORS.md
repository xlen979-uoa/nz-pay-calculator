# Competitor review: "PAYE calculator NZ" (checked 2 Dec 2026)

Excluding IRD and Xero. Screenshots taken with headless Edge at 1366px and 390px.

## paye.net.nz/calculator
- Inputs: income + frequency (Auto/Hour/Week/Fortnight/Month/Year); checkboxes KiwiSaver, Student Loan, Secondary Income; Calculate button (nothing shows until you click).
- 10 option tabs: General (hours, proration/FTE, overtime hours + rate, casual holiday pay %, % pay rise), PAYE (editable bands), ACC (rate, cap), KiwiSaver (3/3.5/4/6/8/10/custom, salary sacrifice, employer %), Student loan (rate, threshold), IETC (editable), Payroll giving, Payments (child support, court fines, other), Secondary (total other income), Advanced (decimals, weeks in year).
- Outputs: table Hour/Week/Fortnight/Month/Year with Gross, PAYE/IETC, ACC, KiwiSaver, Student loan, Take home; tax code; take-home %; effective rate.
- URL params (q, k, l, h) but no share button. No print. No ESCT. No year label anywhere on the page, no year comparison.
- UX: very ad-heavy (3+ ad units, jQuery, ~12 scripts); empty table on load; options hidden in tabs; secondary is a single flag, does not show which code (SB/S/SH/ST/SA) or a year-end square-up.

## count.co.nz
- Inputs: one income box, Hour / Auto / Year, KiwiSaver on/off (3.5% min, 4/6/8/10), student loan toggle, casual holiday pay %, hours per week (min-wage warning).
- Outputs: take-home week/fortnight/year, table Hour/Week/Fortnight/Month/Year. Tax code fixed to M; other codes only described in text (separate secondary-tax page). Copy button.
- No employer KiwiSaver/ESCT, no IETC toggle, no second-job mode, no comparison, no print. Dark minimal UI, blank until you type. Loads Chart.js.

## paycalculator.co.nz
- Inputs: Single / Compare two; amount + cycle (Annual/Monthly/Fortnightly/Weekly/Daily/Hourly), hours + days per week, tax year 2024/25, 2025/26, 2026/27, 2027/28 (provisional), overtime + bonus, KiwiSaver 3-10%, employer rate, student loan, ACC toggle, tax code M, ME, MSL, MESL, SB, S (no SH, ST, SA, and "S" is mislabelled "Secondary plus Student Loan").
- Outputs: take-home, PAYE, IETC, ACC, KiwiSaver you/employer (employer shown gross, no ESCT), marginal/effective rate, government contribution, charts, percentile; CSV, share link, print.
- Problems: summary text says "2025-26" while 2026/27 selected; ad units inside the results column; dark, chart-heavy (Chart.js x12 refs, jQuery), ~225 KB HTML; blank until you enter a salary; on 390px the first screen is an ad.

## Gaps we close (and how we beat all three)
| Gap | paye.net | count | paycalculator | Payslip Lab (new) |
|---|---|---|---|---|
| Result on load, no click | no | no | no | yes ($65k example) |
| All secondary codes SB/S/SH/ST/SA + SL | flag only | text only | SB, S only | yes, auto-picked from total income, override |
| Year-end refund/bill for second job | no | no | no | yes |
| PAYE per pay in cents, IR340 method | no | no | no | yes (matches IR340 rows) |
| ME/IETC tax code shown | partly | no | yes | yes |
| Employer KiwiSaver net of ESCT | no | no | gross only | yes, with ESCT band |
| Government contribution | no | no | yes | yes ($180k cut-off) |
| Pay-rise difference per week | % only | separate page | compare mode | yes |
| 2025-26 vs 2026-27 | no | no | yes | yes (verified rates only) |
| Share link / print | URL only / no | copy / no | yes / yes | yes / yes (print layout) |
| Ads, heavy libs | yes | Chart.js | yes | none, no libraries |

## Verified rates (sources)
- Tax bands 10.5% to $15,600, 17.5% to $53,500, 30% to $78,100, 33% to $180,000, 39% above (from 1 April 2025; composite rates applied 2024-25 after the 31 July 2024 change): https://www.ird.govt.nz/income-tax/income-tax-for-individuals/tax-codes-and-tax-rates-for-individuals/tax-rates-for-individuals
- Secondary codes SB 10.5%, S 17.5%, SH 30%, ST 33%, SA 39% (before ACC) chosen by total annual income from all sources; PAYE incl. ACC 12.25/19.25/31.75/34.75 and 33% above $156,641: https://www.ird.govt.nz/income-tax/income-tax-for-individuals/tax-codes-and-tax-rates-for-individuals/tax-codes-for-individuals
- IR340 April 2026 (tax tables 1 April 2026 to March 2027): main codes M, ME, M SL, ME SL; secondary SB, S, SH, ST, SA each with SL; secondary SL = 12% of all secondary pay with no threshold; KiwiSaver rates 3.5/4/6/8/10, default 3.5%; employer minimum 3.5%; ESCT bands $18,720 / $64,200 / $93,720 / $216,000 on salary plus employer contributions. Weekly row $1,250: M 247.26, ME 237.26, SL 94.32, SB 153.12, S 240.62, SH 396.87, ST 434.37, SA 509.37. https://www.ird.govt.nz/-/media/project/ir/home/documents/forms-and-guides/ir300---ir399/ir340/ir340-apr-2026.pdf
- IR340 April 2025 (2025-26): same bands and ESCT bands; default KiwiSaver 3%; weekly $1,250 M = 246.26. https://www.ird.govt.nz/-/media/project/ir/home/documents/forms-and-guides/ir300---ir399/ir340/ir340-2025.pdf
- ACC earners' levy 2025-26 1.67% to $152,790 (max $2,551.59); 2026-27 1.75% to $156,641 (max $2,741.22): https://www.ird.govt.nz/income-tax/income-tax-for-individuals/acc-clients-and-carers/acc-earners-levy-rates
- Student loan 12% over $24,128 a year ($464 a week, $928 a fortnight, $2,010.66 a month); secondary jobs 12% of all earnings: https://www.ird.govt.nz/student-loans/living-in-new-zealand-with-a-student-loan/repaying-my-student-loan-when-i-earn-salary-or-wages (IR340 2026-27 tables use the same $464 weekly threshold).
- IETC $520 ($10/week) for income $24,000-$70,000, reduced 13c per $ over $66,000: https://www.ird.govt.nz/income-tax/income-tax-for-individuals/individual-tax-credits/independent-earner-tax-credit-ietc
- KiwiSaver default 3% to 3.5% on 1 April 2026 (employee and employer), 4% from 1 April 2028, temporary reduction to 3% for 3-12 months, government contribution 25c per $1 up to $260.72: https://www.ird.govt.nz/kiwisaver-changes
- Government contribution not paid if taxable income over $180,000 (from 1 July 2025), $1,042.86 needed for the maximum: https://www.ird.govt.nz/kiwisaver/kiwisaver-individuals/growing-my-kiwisaver-account/getting-the-kiwisaver-government-contribution

Not verified / not modelled: 2024-25 composite rates (left out on purpose), 2027-28 rates (not published), child support, payroll giving, tailored tax codes, lump-sum/bonus PAYE.
