"""Outlines 'Corners Desk' in Inter Bold (SIL Open Font Licence, logo use allowed)
and builds the lockups. No live text in any output file."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import re

FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
font = TTFont(FONT)
gs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font['hmtx']
upm = font['head'].unitsPerEm
cap = font['OS/2'].sCapHeight

def word(text, cap_px, track=-0.01):
    """Path for text with its cap height = cap_px, baseline at y=0, x from 0."""
    s = cap_px / cap
    pen = SVGPathPen(gs)
    x = 0
    for ch in text:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, 0)))
        x += hmtx[g][0] * s + track * upm * s
    return pen.getCommands(), x - track * upm * s

def rnd(d):
    return re.sub(r'-?\d+\.\d+', lambda m: f"{float(m.group()):.2f}".rstrip('0').rstrip('.'), d)

def body_of(f):
    return re.search(r'<g>(.*)</g>', open(f).read()).group(1)
sym_body = body_of('cd-symbol.svg')

def lockup(name, ink, ball, title, src='cd-symbol.svg'):
    sym_body = body_of(src)
    # horizontal: symbol 256 tall, cap height 40% of symbol, clear gap 0.25 of symbol
    cap_px, gap = 104, 64
    d, w = word('Corners Desk', cap_px)
    # symbol drawn 32..224 vertically (ring 192 tall); centre caps on the ring centre (128)
    x0 = 32 + 192 + gap
    body = sym_body.replace('<path ', f'<path fill="{ink}" ').replace('<circle ', f'<circle fill="{ball}" ')
    W = int(x0 + w + 8)
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="24 24 {W - 24} 208"><title>{title}</title>'
           f'{body}<path fill="{ink}" transform="translate({x0} {128 + cap_px / 2})" d="{rnd(d)}"/></svg>\n')
    open(name, 'w').write(out)

def stacked(name, ink, ball, title):
    cap_px = 72
    d, w = word('Corners Desk', cap_px)
    W = max(256, int(w + 32))
    sx = (W - 256) / 2
    body = sym_body.replace('<path ', f'<path fill="{ink}" ').replace('<circle ', f'<circle fill="{ball}" ')
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 24 {W} 344"><title>{title}</title>'
           f'<g transform="translate({sx:.1f} 0)">{body}</g>'
           f'<path fill="{ink}" transform="translate({(W - w) / 2:.1f} {256 + 8 + cap_px})" d="{rnd(d)}"/></svg>\n')
    open(name, 'w').write(out)

def wordmark(name, ink):
    d, w = word('Corners Desk', 104)
    open(name, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {int(w)+8} 136"><title>Corners Desk wordmark</title>'
                          f'<path fill="{ink}" transform="translate(4 116)" d="{rnd(d)}"/></svg>\n')

INK, GREEN, DARK_INK, DARK_GREEN = '#14181f', '#0b6e4f', '#e9edf2', '#4cc79a'
lockup('cd-horizontal.svg', INK, GREEN, 'Corners Desk logo')
lockup('cd-horizontal-dark.svg', DARK_INK, DARK_GREEN, 'Corners Desk logo, for dark backgrounds')
lockup('cd-horizontal-black.svg', '#000000', '#000000', 'Corners Desk logo, black')
stacked('cd-stacked.svg', INK, GREEN, 'Corners Desk logo, stacked')
wordmark('cd-wordmark.svg', INK)
lockup('cd-horizontal-small.svg', INK, GREEN, 'Corners Desk logo, small sizes', 'cd-symbol-small.svg')
lockup('cd-horizontal-small-dark.svg', DARK_INK, DARK_GREEN, 'Corners Desk logo, small sizes, dark', 'cd-symbol-small.svg')
print('ok')
