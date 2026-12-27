# number-format

Numbers, money and percentages as people write them in about 700 locales, and
back again, for [Strada](https://github.com/strada-lang/strada-lang). Pure
Strada, no libraries: the data (Unicode CLDR 48) is in the package. The module is
called `Number::Locale`.

```bash
pacco add number-format
```

```strada
use lib "pacco_modules";
use Number::Locale;

func main() int {
    my $de = Number::Locale->new("de-DE");
    say($de->format(1234567.891));                 # 1.234.567,891
    say($de->money("1234.5", "EUR"));              # 1.234,50 €
    say($de->percent(0.125, digits => 1));         # 12,5 %
    say($de->parse("1.234,56"));                   # 1234.56

    my $in = Number::Locale->new("en-IN");
    say($in->money("12345678.5", "INR"));          # ₹1,23,45,678.50

    my ($amount, $currency) = $de->parse_money("99,90 €");
    say($amount . " " . $currency);                # 99.90 EUR

    my $ch = Number::Locale->for_country("CH");
    say($ch->money("12.93", "CHF", cash => 1));    # CHF 12.95
    say(Number::Locale::round("2.675", 2));        # 2.68
    say(Number::Locale::currency_digits("JPY"));   # 0
    return 0;
}
```

Amounts can be given as strings and are then never turned into floating point
numbers: `"123456789012345678.99"` keeps every digit. `parse` and `round` return
such strings.

The comment at the top of `lib/Number/Locale.strada` is the reference
(`stradadoc lib/Number/Locale.strada`).

## Limits

- No compact forms ("1.2 million"), no numbers or currencies in words, no
  scientific notation.
- The digits of a currency are CLDR's, how people write amounts. ISO 4217 differs
  for some (IDR, HUF, IQD, ...): give `digits` where the ISO number counts.
- A result rounded to zero has no minus sign.
- The tables are read when the first locale is made, in a few hundredths of a
  second.

## Tested against

JavaScript's Intl in Node 24 (ICU 78, also CLDR 48): 206,000 texts in 638
locales. They are the same but for 4,000 in 24 locales like `en-FR` and `pt-CV`,
where Node does not use the marks that CLDR gives for amounts of money; there
this module does what the Python package Babel does. A part of these texts is
read back and compared when the tests run.

## Licence

The program is GPL-2.0. The data in `lib/Number/Locale/Data.strada` is
Copyright © 2004-2025 Unicode, Inc., under the Unicode License V3, which stands
at the top of that file. `tools/make-data.py` made it.
