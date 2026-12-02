/* Payslip Lab PAYE engine. Rates verified against IRD IR340 (April 2025 and April 2026) and IRD/ACC pages, see COMPETITORS.md. */
(function (root) {
  "use strict";
  var BANDS = [[15600, .105], [53500, .175], [78100, .30], [180000, .33], [Infinity, .39]];
  var YEARS = {
    "2026-27": { acc: .0175, accMax: 156641, ksDefault: 3.5, empMin: 3.5 },
    "2025-26": { acc: .0167, accMax: 152790, ksDefault: 3, empMin: 3 }
  };
  var SEC = { SB: .105, S: .175, SH: .30, ST: .33, SA: .39 };
  var SL_RATE = .12, SL_T = 24128, GOVT_MAX = 260.72, GOVT_LIMIT = 180000;

  function incomeTax(inc) {
    var t = 0, prev = 0;
    for (var i = 0; i < BANDS.length; i++) {
      if (inc > prev) t += (Math.min(inc, BANDS[i][0]) - prev) * BANDS[i][1];
      prev = BANDS[i][0];
    }
    return t;
  }
  function marginal(inc) { for (var i = 0; i < BANDS.length; i++) if (inc <= BANDS[i][0]) return BANDS[i][1]; return .39; }
  function ietc(inc) { return inc < 24000 || inc > 70000 ? 0 : Math.max(0, 520 - Math.max(0, inc - 66000) * .13); }
  function esctRate(inc) { return inc <= 18720 ? .105 : inc <= 64200 ? .175 : inc <= 93720 ? .30 : inc <= 216000 ? .33 : .39; }
  function secondaryCode(total) { return total <= 15600 ? "SB" : total <= 53500 ? "S" : total <= 78100 ? "SH" : total <= 180000 ? "ST" : "SA"; }
  function floor2(v) { return Math.floor(v * 100 + 1e-7) / 100; }

  /* Annual gross from what the user typed. period: 1,12,26,52 or "hour". */
  function annualGross(amount, period, hours, holidayPay) {
    var g = period === "hour" ? amount * hours * 52 : amount * period;
    return holidayPay ? g * 1.08 : g;
  }

  /* o = {gross, job:"main"|"second", ietc:bool, other:number, code:"auto"|SB..SA, ks:%, employer:%, sl:bool, year} */
  function calc(o) {
    var Y = YEARS[o.year || "2026-27"], g = Math.max(0, +o.gross || 0), second = o.job === "second";
    var ksPct = +o.ks || 0, r = {};
    r.gross = g;
    if (second) {
      r.code = o.code && SEC[o.code] ? o.code : secondaryCode((+o.other || 0) + g);
      r.rate = SEC[r.code];
      r.tax = g * r.rate;
      r.credit = 0;
      r.acc = g * Y.acc; // secondary PAYE includes the levy on every dollar; any excess over the cap comes back at year end
      r.sl = o.sl ? g * SL_RATE : 0;
    } else {
      r.credit = o.ietc ? ietc(g) : 0;
      r.code = r.credit > 0 ? "ME" : "M";
      r.rate = marginal(g);
      r.tax = incomeTax(g);
      r.acc = Math.min(g, Y.accMax) * Y.acc;
      r.sl = o.sl ? Math.max(0, g - SL_T) * SL_RATE : 0;
    }
    if (o.sl) r.code += " SL";
    r.ks = g * ksPct / 100;
    r.net = g - (r.tax - r.credit) - r.acc - r.ks - r.sl;
    var empPct = ksPct ? (+o.employer || Y.empMin) : 0;
    var eg = g * empPct / 100, er = esctRate(g + eg);
    r.employer = { pct: empPct, gross: eg, esctRate: er, esct: eg * er, net: eg * (1 - er) };
    var totalIncome = g + (second ? (+o.other || 0) : 0);
    r.govt = ksPct && totalIncome <= GOVT_LIMIT ? Math.min(GOVT_MAX, r.ks * .25) : 0;
    if (second) {
      var main = +o.other || 0, total = main + g;
      var withheld = incomeTax(main) + Math.min(main, Y.accMax) * Y.acc + r.tax + r.acc + (o.sl ? Math.max(0, main - SL_T) * SL_RATE + r.sl : 0);
      var owed = incomeTax(total) + Math.min(total, Y.accMax) * Y.acc + (o.sl ? Math.max(0, total - SL_T) * SL_RATE : 0);
      r.yearEnd = { total: total, withheld: withheld, owed: owed, diff: withheld - owed };
    }
    return r;
  }

  /* What payroll deducts in one pay, IR340 method: annualise, tax, divide, round down to the cent. */
  function perPay(o, periods) {
    var Y = YEARS[o.year || "2026-27"], pg = (+o.gross || 0) / periods, paye, sl;
    if (o.job === "second") {
      var code = o.code && SEC[o.code] ? o.code : secondaryCode((+o.other || 0) + (+o.gross || 0));
      paye = floor2(pg * (SEC[code] + Y.acc));
      sl = o.sl ? floor2(pg * SL_RATE) : 0;
    } else {
      var annual = pg * periods;
      var t = incomeTax(annual) / periods - (o.ietc ? ietc(annual) / periods : 0);
      paye = floor2(t + Math.min(pg, Y.accMax / periods) * Y.acc);
      sl = o.sl ? floor2(Math.max(0, pg - floor2(SL_T / periods)) * SL_RATE) : 0;
    }
    return { gross: pg, paye: paye, sl: sl, ks: floor2(pg * (+o.ks || 0) / 100) };
  }

  var api = { BANDS: BANDS, YEARS: YEARS, SEC: SEC, incomeTax: incomeTax, ietc: ietc, esctRate: esctRate, secondaryCode: secondaryCode, annualGross: annualGross, calc: calc, perPay: perPay, marginal: marginal };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.PAYE = api;
})(this);
