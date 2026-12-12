# Corners Desk logo: usage guide

## The idea
A heavy C with level ends. The ball in its opening is as wide as the ring, so it reads as the last piece of the C. C stands for Corners, and the ball sits where a corner kick starts.

## Files
- Symbol: `cd-symbol-colour.svg` (ink and green), `cd-symbol.svg` (black master), `cd-symbol-white.svg`, `cd-symbol-mono-0b6e4f.svg`
- Small-size symbol, for 32 px and under: `cd-symbol-small.svg` (heavier ring, bigger ball, wider gaps)
- Horizontal logo: `cd-horizontal.svg`, `cd-horizontal-dark.svg`, `cd-horizontal-black.svg`, `cd-horizontal-white.svg`, `cd-horizontal-mono-0b6e4f.svg`
- Horizontal logo for small sizes (site header): `cd-horizontal-small.svg`, `cd-horizontal-small-dark.svg`
- Stacked logo: `cd-stacked.svg`. Wordmark only: `cd-wordmark.svg`
- Web icons: `favicon.ico`, `favicon.svg`, `favicon-16/32/48.png`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `maskable-512.png`, `site.webmanifest`
- Presentation board: `board.html`, slides in `slides/`
- Source scripts: `../build/make_symbol.py` and `../build/make_wordmark.py` rebuild every logo file

## Colour
| Use | HEX | RGB |
|---|---|---|
| Ink (the C and the name) | #14181f | 20, 24, 31 |
| Corners green (the ball, app tile) | #0b6e4f | 11, 110, 79 |
| Ink on dark backgrounds | #e9edf2 | 233, 237, 242 |
| Green on dark backgrounds | #4cc79a | 76, 199, 154 |

The green is the site's existing accent. White on #0b6e4f has a contrast ratio of 6.3:1, so white text on the green tile passes WCAG AA.
For print, ask your printer to match the HEX values. A Pantone match has not been checked.

## Type
The name is Inter Bold, turned into outlines, with tracking (the space across a whole word) of -1%. Inter is under the SIL Open Font Licence, which allows logo use.

## Clear space
Keep a space at least as wide as the ball on every side of the logo. Nothing else goes in that space.

## Minimum sizes
- Symbol: 16 px on screen. Use `cd-symbol-small.svg` at 32 px and below.
- Horizontal logo: 24 px tall on screen. Use the small-size version under 48 px tall.
- Print: symbol 6 mm, horizontal logo 5 mm tall.

## Backgrounds
- Light backgrounds: ink and green version.
- Dark backgrounds: the dark version (light ink, bright green).
- Photos or busy backgrounds: one-colour white or black, on a calm area only.
- App icon: white symbol on the green tile.

## Do not
- Change the colours, or swap the ink and green.
- Move, resize or recolour the ball on its own.
- Stretch, rotate, outline or add shadows or gradients.
- Retype the name in another font.
- Pair the logo with betting imagery, odds or bookmaker logos.

## Tests run
- Symbol and lockups pass the SVG audit with no warnings (no live text, no filters, one or two colours).
- Checked at 16, 24, 32 and 64 px, in one colour and reversed.
- Header logo checked in the site's light and dark modes.

## Open items
- No trademark search has been done. Run one before registering the name or mark.
- The business card mockup on the board uses a placeholder name and email address.
