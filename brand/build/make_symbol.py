"""Builds the Corners Desk symbol: a heavy C with flat, level ends. The ball
sits in the opening, centred on the ring, the same width as the ring: it is
the last piece of the C."""
import math

def f(v):
    return f"{v:.2f}".rstrip('0').rstrip('.')

def symbol(cx, cy, R, r, gap):
    ball_r = (R - r) / 2 * 1.04        # optical: a circle looks smaller than a band of the same width
    bx = cx + (R + r) / 2
    g = ball_r + gap                     # half-height of the opening
    xo, xi = cx + math.sqrt(R * R - g * g), cx + math.sqrt(r * r - g * g)
    d = (f"M{f(xo)} {f(cy - g)}A{R} {R} 0 1 0 {f(xo)} {f(cy + g)}"
         f"H{f(xi)}A{r} {r} 0 1 1 {f(xi)} {f(cy - g)}Z")
    return d, (f(bx), f(cy), f(ball_r))

def svg(d, ball, title, tx=0, fill=None, ball_fill=None):
    g = f' transform="translate({tx} 0)"' if tx else ''
    pf = f' fill="{fill}"' if fill else ''
    bf = f' fill="{ball_fill}"' if ball_fill else pf
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><title>{title}</title><g{g}>'
            f'<path{pf} d="{d}"/><circle{bf} cx="{ball[0]}" cy="{ball[1]}" r="{ball[2]}"/></g></svg>\n')

if __name__ == '__main__':
    d, ball = symbol(128, 128, 96, 58, 14)
    open('cd-symbol.svg', 'w').write(svg(d, ball, 'Corners Desk symbol'))
    open('cd-symbol-colour.svg', 'w').write(svg(d, ball, 'Corners Desk symbol', fill='#14181f', ball_fill='#0b6e4f'))
    d, ball = symbol(128, 128, 104, 54, 18)          # small sizes: heavier ring, bigger ball, wider gaps
    open('cd-symbol-small.svg', 'w').write(svg(d, ball, 'Corners Desk symbol, small sizes'))
    print('ok')
