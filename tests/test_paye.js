// Run: node tests/test_paye.js   (checks paye.js against hand-worked figures and IRD IR340 2026-27 / 2025-26 rows)
const P = require("../paye.js");
let fail = 0, n = 0;
function eq(name, got, want, tol = 0.5) {
  n++;
  const ok = Math.abs(got - want) <= tol;
  if (!ok) fail++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}: got ${got.toFixed(2)}, want ${want}`);
}
const base = { job: "main", ietc: true, ks: 3.5, employer: 3.5, sl: false, year: "2026-27" };
const c = o => P.calc(Object.assign({}, base, o));

// 1. $65,000, code ME (IETC), 3.5% KiwiSaver, no SL
eq("$65k M+IETC 3.5% KS take-home", c({ gross: 65000 }).net, 50387, 1);
// 2. same with student loan: 12% of (65,000 - 24,128) = 4,904.64
eq("$65k with SL take-home", c({ gross: 65000, sl: true }).net, 50387 - 4904.64, 1);
// 3. hourly: $30/h x 40h x 52 = 62,400, no KiwiSaver, no IETC
const g3 = P.annualGross(30, "hour", 40, false);
eq("hourly gross", g3, 62400, 0.01);
// tax 1638 + 6632.5 + 8900*.3=2670 => 10940.5 ; ACC 1092 ; net 50367.5
eq("$30/h 40h take-home", c({ gross: g3, ks: 0, ietc: false }).net, 50367.5, 0.5);
// 4. second job on SH: 20,000 at 30% + 1.75% ACC + 3.5% KS
const s = c({ gross: 20000, job: "second", other: 50000, code: "auto" });
eq("secondary code auto = SH (total 70k)", s.code === "SH" ? 1 : 0, 1, 0);
eq("SH second job take-home", s.net, 20000 * (1 - .30 - .0175 - .035), 0.01);
// 5. secondary SL is 12% of every dollar
eq("SB SL student loan on $10k", c({ gross: 10000, job: "second", other: 0, code: "SB", sl: true }).sl, 1200, 0.01);
// 6. ACC cap at $200k: 156,641 x 1.75% = 2,741.22
eq("ACC capped at 200k", c({ gross: 200000 }).acc, 2741.22, 0.01);
// 7. Employer KiwiSaver ESCT: 65,000 + 2,275 = 67,275 -> 30% ESCT; net 1,592.50
eq("employer KS net of ESCT", c({ gross: 65000 }).employer.net, 1592.5, 0.01);
// 8. per-pay PAYE matches IR340 April 2026 weekly rows (M / ME / SL / secondary)
const w = (o) => P.perPay(Object.assign({}, base, { ietc: false }, o), 52);
eq("IR340 $1,250/wk M PAYE", w({ gross: 1250 * 52 }).paye, 247.26, 0.001);
eq("IR340 $1,250/wk ME PAYE", w({ gross: 1250 * 52, ietc: true }).paye, 237.26, 0.001);
eq("IR340 $1,250/wk SL", w({ gross: 1250 * 52, sl: true }).sl, 94.32, 0.001);
eq("IR340 $464/wk M PAYE", w({ gross: 464 * 52 }).paye, 68.32, 0.001);
eq("IR340 $1,000/wk M PAYE", w({ gross: 1000 * 52 }).paye, 171.50, 0.001);
for (const [code, want] of [["SB", 153.12], ["S", 240.62], ["SH", 396.87], ["ST", 434.37], ["SA", 509.37]])
  eq(`IR340 $1,250/wk ${code}`, w({ gross: 1250 * 52, job: "second", code }).paye, want, 0.001);
// 9. 2025-26 tables (ACC 1.67%): IR340 April 2025 $1,250/wk M = 246.26
eq("IR340 2025 $1,250/wk M PAYE", w({ gross: 1250 * 52, year: "2025-26" }).paye, 246.26, 0.001);
// 10. year-end: 50k main (tax 7,658) + 20k on SH (6,000) withholds 13,658; tax on 70k is 13,220.50 => refund 437.50 (ACC equal both ways)
eq("year-end refund, SH second job", s.yearEnd.diff, 437.5, 0.01);
console.log(`\n${n - fail}/${n} passed`);
process.exit(fail ? 1 : 0);
