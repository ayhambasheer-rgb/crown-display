# Crown Display

The typeface of Crown Car Wash & Café, Amman. English and Arabic in five weights: Thin, Light, Regular, SemiBold and Bold.

![Crown Display in English and Arabic](images/preview.png)

One idea joins the two scripts: a slight serif where the pen starts and where it finishes, mirrored for right-to-left.

## Install

| Use | Folder |
|---|---|
| Design apps, Mac and Windows | `fonts/otf` |
| Microsoft Office on Windows, if the OTF files look wrong | `fonts/ttf` |
| Websites | `fonts/web` |

Install either the OTF or the TTF files, not both.

```css
@font-face {
  font-family: "Crown Display";
  src: url("CrownDisplay-Regular.woff2") format("woff2");
  font-weight: 400;
  font-display: swap;
}
```

Weights: Thin 100, Light 300, Regular 400, SemiBold 600, Bold 700.

## Settings

| | Weight | Line height | Letter spacing |
|---|---|---|---|
| English headlines | Bold or SemiBold | 1.05 | 0 to -0.01em |
| English text | Regular | 1.45 | 0 |
| ALL CAPS labels | SemiBold | 1.2 | 0.04 to 0.08em |
| Arabic headlines | Bold or SemiBold | 1.35 or more | 0 |
| Arabic text | Regular | 1.7 | 0 |
| Arabic with full vowel marks | Any | 2 | 0 |

- Never add letter spacing to Arabic. It pulls the joined letters apart.
- Use Thin at 40 px and larger.
- Arabic numerals always line up in columns. For English numerals, turn on tabular figures: `font-variant-numeric: tabular-nums`.

## Status

Version 2.0. The Arabic has not yet been reviewed by a native Arabic type designer. Persian and Urdu letters are not included.

## Build

Needs Python 3.13.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/python scripts/build/export_arabic.py
```

```bash
.venv/bin/python scripts/build/build_crown2.py
```

The fonts are written to `dist/crown-2`. English drawings are in `sources/commissioner/serif.py`, Arabic drawings in `sources/arabic/letters.py`, and `approved/` holds the approved English letters. `sources/ufo` opens in font editors.

## Licence

[SIL Open Font License 1.1](OFL.txt). Anyone may use, change and share the font, but may not sell it on its own. Keep `OFL.txt` with every copy.

Crown Display is a modified version of [Commissioner](https://github.com/kosbarts/Commissioner) (English) and [Noto Sans Arabic](https://github.com/notofonts/arabic) (Arabic).

The licence covers the font only. The Crown name and logo are brand assets of Crown Car Wash & Café.
