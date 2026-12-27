// The expected texts of t/number-format.strada, written by JavaScript's Intl
// (ICU 78, CLDR 48): node make-intl.js > intl.txt
const locales = "ar-EG ar-MA bg bn ca cs da de de-AT de-CH el en-AU en-CA en-GB en-IN en-US en-ZA es es-MX et fa fi fr fr-CA fr-CH ga he hi hr hu id it ja ko lt lv mk mr mt my nb ne nl pl pt pt-PT ro ru sk sl sq sr sv sw ta th tr uk ur uz vi zh zh-Hant".split(" ");
const values = ["0", "-1", "1234.5", "-1234567.895", "99999999999999999999.995"];
const currencies = ["USD", "EUR", "JPY", "CHF", "INR", "GBP", "CNY", "KWD", "PLN", "BRL", "XAF", "SEK", "EGP"];
const out = ["# LOCALE KIND VALUE TEXT, from Intl.NumberFormat of ICU " + process.versions.icu + ", CLDR " + process.versions.cldr];
locales.forEach((l, i) => {
  const add = (k, o) => { const n = new Intl.NumberFormat(l, { signDisplay: "negative", ...o }); for (const v of values) out.push([l, k, v, n.format(v)].join("\t")); };
  add("number", {}); add("percent", { style: "percent", maximumFractionDigits: 1 });
  for (const c of [currencies[i % 13], "EUR"]) {
    const o = { style: "currency", currency: c, minimumFractionDigits: 2, maximumFractionDigits: 2 };
    add("symbol " + c, o); add("narrow " + c, { ...o, currencyDisplay: "narrowSymbol" });
    add("code " + c, { ...o, currencyDisplay: "code" }); add("accounting " + c, { ...o, currencySign: "accounting" });
  }
});
console.log(out.join("\n"));
