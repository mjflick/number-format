#!/usr/bin/env python3
"""Writes lib/Number/Locale/Data.strada from Unicode CLDR.

  curl -s https://registry.npmjs.org/cldr-numbers-full/-/cldr-numbers-full-48.0.0.tgz | tar xz -C NUMBERS
  curl -s https://registry.npmjs.org/cldr-core/-/cldr-core-48.0.0.tgz | tar xz -C CORE
  python3 -I tools/make-data.py NUMBERS/package CORE/package > lib/Number/Locale/Data.strada
"""
import json, os, re, sys
num, core = sys.argv[1:3]
def sup(n): return json.load(open(core + "/supplemental/" + n + ".json"))["supplemental"]
version = json.load(open(core + "/package.json"))["version"]
main = num + "/main/"
names = sorted(os.listdir(main))
parents = sup("parentLocales")["parentLocales"]["parentLocale"]
likely = sup("likelySubtags")["likelySubtags"]
def parent(l):
    if l in parents: return parents[l]
    m = re.match(r"([a-z]{2,3})-([A-Z][a-z]{3})$", l)
    if m and likely.get(m[1], "").split("-")[1:2] != [m[2]]: return "und"   # the rule "nonlikelyScript"
    p = l.rpartition("-")[0]
    return p or "und"
recs, rec_id, loc, cur, full, special = [], {}, [], [], {}, []
for l in names:
    d = json.load(open(main + l + "/numbers.json"))["main"][l]["numbers"]
    dflt = d["defaultNumberingSystem"]; native = d["otherNumberingSystems"]["native"]
    uses = []
    for s in sorted({k[len("symbols-numberSystem-"):] for k in d if k.startswith("symbols-numberSystem-")}):
        y = d["symbols-numberSystem-" + s]; c = d["currencyFormats-numberSystem-" + s]
        r = [y["decimal"], y["group"], y["minusSign"], y["plusSign"], y["percentSign"], y["infinity"], y["nan"],
             y.get("currencyDecimal", ""), y.get("currencyGroup", ""),
             d["decimalFormats-numberSystem-" + s]["standard"], d["percentFormats-numberSystem-" + s]["standard"],
             c["standard"], c["standard-noCurrency"], c["accounting"], c["accounting-noCurrency"]]
        r = "\t".join(r)
        if r not in rec_id: rec_id[r] = len(recs); recs.append(r)
        uses.append("%s=%d" % (s, rec_id[r]))
    cs = json.load(open(main + l + "/currencies.json"))["main"][l]["numbers"]["currencies"]
    full[l] = {k: (v.get("symbol", k), v.get("symbol-alt-narrow", "")) for k, v in cs.items()}
    for k, v in sorted(cs.items()):
        if "pattern" in v or "decimal" in v or "group" in v:
            special.append("\t".join([l + " " + k, v.get("pattern", ""), v.get("decimal", ""), v.get("group", "")]))
    loc.append((l, d["minimumGroupingDigits"], dflt, native, " ".join(uses)))
def chain(l):
    p = parent(l)
    while p != "und" and p not in full: p = parent(p)
    return p
root = full["und"]
lines = []
for l, *rest in loc:
    p = "" if l == "und" else chain(l)
    base = full[p] if p else {}
    diff = []
    for k in sorted(full[l]):
        v = full[l][k]
        b = base.get(k, root.get(k, (k, "")) if p else (k, ""))
        if v != b: diff += [k, v[0], v[1]]
    for k in base:
        assert k in full[l] or base[k] == root.get(k, (k, "")), (l, k)
    lines.append("\t".join([l, p, *rest]))
    if diff: cur.append("\t".join([l, *diff]))
cd = sup("currencyData")["currencyData"]
frac = []
for k, v in sorted(cd["fractions"].items()):
    if k != "DEFAULT": frac.append(" ".join([k, v["_digits"], v["_cashDigits"] if "_cashDigits" in v else v["_digits"], v.get("_cashRounding", "0")]))
codes = sorted(set(c for v in full.values() for c in v) | {c for r in cd["region"].values() for e in r for c in e})
region = []
for r, es in sorted(cd["region"].items()):
    now = [c for e in es for c, v in e.items() if "_to" not in v and v.get("_tender") != "false"]
    lk = likely.get("und-" + r, "")
    if now or lk: region.append(" ".join([r, now[0] if now else "-", lk or "-"]))
script = sorted(k + " " + v.split("-")[1] for k, v in likely.items() if v.count("-") == 2 and not k.startswith("und"))
script = [s for s in script if re.match(r"[a-z]{2,3}(-([A-Z]{2}|\d{3}))? ", s) and s.split(" ")[0].split("-")[0] in names]
systems = [k + "\t" + v["_digits"] for k, v in sorted(sup("numberingSystems")["numberingSystems"].items()) if v["_type"] == "numeric"
           and any((" " + k + "=") in (" " + x[4]) for x in loc)]
def lit(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch in '\\"$@': out.append("\\" + ch)
        elif ch == "\t": out.append("\\t")
        elif ch == "\n": out.append("\\n")
        elif o < 127: out.append(ch)
        else: out.append("\\x{%x}" % o)
    return "".join(out)
def func(name, doc, rows):
    # pieces, because C compilers do not like very long literals
    body = "\n".join(rows); parts = []; row = ""
    for r in rows:
        row += r + "\n"
        if len(row) > 1500: parts.append(row); row = ""
    if row: parts.append(row)
    print("# " + doc); print("func " + name + "() str {"); print("    my str $s = \"\";")
    for p in parts: print("    $s .= \"" + lit(p) + "\";")
    print("    return $s;\n}\n")
lic = open(core + "/LICENSE").read().strip()
print("/*\n This file is part of number-format, a package for the Strada Language.\n It was made by tools/make-data.py from the Unicode CLDR " + version + "\n (https://cldr.unicode.org/), under this licence:\n")
print("\n".join((" " + x).rstrip() for x in lic.split("\n")) + "\n*/\n")
print("=head1 NAME\n\nNumber::Locale::Data - the tables of Number::Locale, from Unicode CLDR " + version + "\n\n=head1 DESCRIPTION\n\nNot meant to be used directly. Made by F<tools/make-data.py>; the licence of the\ndata, Unicode-3.0, is at the top of the file.\n\n=cut\n")
print("package Number::Locale::Data;\n")
print('func version() str { return "' + version + '"; }\n')
func("formats", "one record in a line: symbols and patterns, by number", recs)
func("locales", "locale, parent, least digits for grouping, default and native digits, SYSTEM=RECORD ...", lines)
func("symbols", "locale, then CODE SYMBOL NARROW ... where they are not those of the parent", cur)
func("special", "locale CODE, then the pattern, decimal mark and group mark this currency has there", special)
func("fractions", "code, digits, digits of cash, rounding of cash", frac)
func("codes", "all currency codes", [" ".join(codes)])
func("countries", "country, currency, most likely locale", region)
func("scripts", "language or language-country, usual script", script)
func("digits", "numbering system, its ten digits", systems)
