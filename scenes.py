#!/usr/bin/env python3
"""Original illustrated scenes for local place cards (NJ Dream Home palette).

These are generic illustrations of a TYPE of place (a cafe storefront at dusk, a park path,
a train platform), drawn from scratch. They never depict or claim to be the actual business.
Every scene carries a small "ILLUSTRATION" tag.

Usage from Python:  render_scene(kind, variant, out_png, w=920, h=560)
kind:    LOCAL places only: coffee | brunch | bakery | pizza | market | library | park | train | chalets | museum | theater | default
         HOME-BUYING topics: home | savings | keys | documents | calendar | inspection | taxes (see home_scenes.py)
variant: 0, 1, 2 (changes awning/facade colors so three cards in a row look different)
"""
import io
import cairosvg
from PIL import Image

PAL = {
    "cream": "#F5ECD7", "bronze": "#E1B785", "bronze_d": "#B98B57", "forest": "#1F352D",
    "forest_d": "#13241A", "night": "#2A3549", "dusk": "#6B4F3A", "ink": "#16201A",
}
VARIANTS = [
    {"facade": "#4A3428", "trim": "#2E1F18", "aw1": "#E1B785", "aw2": "#F5ECD7"},
    {"facade": "#2F4A3C", "trim": "#1B2C23", "aw1": "#1F352D", "aw2": "#E1B785"},
    {"facade": "#5A4636", "trim": "#33261D", "aw1": "#B5533C", "aw2": "#F5ECD7"},
]
SIGN = {"coffee": "COFFEE", "brunch": "BRUNCH", "bakery": "BAKERY", "pizza": "PIZZA",
        "market": "MARKET", "library": "LIBRARY", "default": "OPEN"}


def _decal(kind, cx, cy, s, col):
    """Window decal glyph for the shop type."""
    if kind == "coffee":
        return (f'<g fill="none" stroke="{col}" stroke-width="{s*0.08}" stroke-linecap="round">'
                f'<path d="M{cx-s*0.45},{cy-s*0.1} h{s*0.75} v{s*0.35} a{s*0.3},{s*0.3} 0 0 1 -{s*0.3},{s*0.3} h-{s*0.15} a{s*0.3},{s*0.3} 0 0 1 -{s*0.3},-{s*0.3} z"/>'
                f'<path d="M{cx+s*0.3},{cy} a{s*0.15},{s*0.15} 0 0 1 0,{s*0.3}"/>'
                f'<path d="M{cx-s*0.2},{cy-s*0.25} q{s*0.08},-{s*0.12} 0,-{s*0.24} M{cx},{cy-s*0.25} q{s*0.08},-{s*0.12} 0,-{s*0.24}"/></g>')
    if kind == "pizza":
        return (f'<g fill="none" stroke="{col}" stroke-width="{s*0.08}" stroke-linejoin="round">'
                f'<path d="M{cx},{cy+s*0.5} L{cx-s*0.45},{cy-s*0.35} Q{cx},{cy-s*0.55} {cx+s*0.45},{cy-s*0.35} Z"/>'
                f'<circle cx="{cx-s*0.08}" cy="{cy-s*0.1}" r="{s*0.07}"/><circle cx="{cx+s*0.12}" cy="{cy+s*0.08}" r="{s*0.07}"/></g>')
    if kind == "bakery":
        return (f'<g fill="none" stroke="{col}" stroke-width="{s*0.08}" stroke-linecap="round">'
                f'<path d="M{cx-s*0.5},{cy+s*0.2} q0,-{s*0.55} {s*0.5},-{s*0.55} q{s*0.5},0 {s*0.5},{s*0.55} z"/>'
                f'<path d="M{cx-s*0.2},{cy-s*0.2} l{s*0.1},{s*0.18} M{cx},{cy-s*0.25} l{s*0.1},{s*0.2} M{cx+s*0.2},{cy-s*0.2} l{s*0.1},{s*0.18}"/></g>')
    if kind == "brunch":
        return (f'<g fill="none" stroke="{col}" stroke-width="{s*0.08}" stroke-linecap="round">'
                f'<circle cx="{cx}" cy="{cy}" r="{s*0.38}"/><circle cx="{cx}" cy="{cy}" r="{s*0.16}"/>'
                f'<path d="M{cx-s*0.62},{cy-s*0.35} v{s*0.7} M{cx+s*0.62},{cy-s*0.35} v{s*0.7}"/></g>')
    if kind == "library":
        return (f'<g fill="none" stroke="{col}" stroke-width="{s*0.08}" stroke-linejoin="round">'
                f'<path d="M{cx},{cy-s*0.3} L{cx-s*0.5},{cy-s*0.4} V{cy+s*0.35} L{cx},{cy+s*0.45} Z"/>'
                f'<path d="M{cx},{cy-s*0.3} L{cx+s*0.5},{cy-s*0.4} V{cy+s*0.35} L{cx},{cy+s*0.45} Z"/></g>')
    if kind == "market":
        return (f'<g fill="none" stroke="{col}" stroke-width="{s*0.08}" stroke-linejoin="round">'
                f'<path d="M{cx-s*0.5},{cy-s*0.1} h{s} l-{s*0.12},{s*0.5} h-{s*0.76} z"/>'
                f'<path d="M{cx-s*0.3},{cy-s*0.1} a{s*0.3},{s*0.3} 0 0 1 {s*0.6},0"/></g>')
    return ""


def storefront_svg(kind, v, w, h):
    V = VARIANTS[v % 3]
    sign = SIGN.get(kind, SIGN["default"])
    ground = h * 0.84
    fx, fw = w * 0.17, w * 0.66            # facade x and width
    ftop = h * 0.14
    aw_y = h * 0.36                        # awning top
    win_x, win_y, win_w, win_h = fx + fw * 0.07, h * 0.50, fw * 0.52, h * 0.30
    door_x, door_w = fx + fw * 0.66, fw * 0.24
    stripes = 9
    sw = (fw + 40) / stripes
    aw = ""
    for k in range(stripes):
        col = V["aw1"] if k % 2 == 0 else V["aw2"]
        x0 = fx - 20 + k * sw
        aw += (f'<path d="M{x0},{aw_y} h{sw} l{-sw*0.0},{h*0.09} q{-sw/2},{h*0.04} {-sw},0 z" fill="{col}"/>')
    # scallops
    sc = "".join(f'<path d="M{fx-20+k*sw},{aw_y+h*0.09} q{sw/2},{h*0.045} {sw},0" fill="{V["aw1"] if k%2==0 else V["aw2"]}"/>' for k in range(stripes))
    # brick lines
    bricks = "".join(f'<line x1="{fx}" y1="{ftop+12+r*18}" x2="{fx+fw}" y2="{ftop+12+r*18}" stroke="{V["trim"]}" stroke-opacity=".35" stroke-width="2"/>'
                     for r in range(int((aw_y - ftop) / 18)))
    lamps = "".join(f'<g><line x1="{win_x+win_w*p}" y1="{win_y}" x2="{win_x+win_w*p}" y2="{win_y+h*0.06}" stroke="#7A5A3A" stroke-width="3"/>'
                    f'<circle cx="{win_x+win_w*p}" cy="{win_y+h*0.075}" r="{h*0.018}" fill="#FFE7B8"/>'
                    f'<circle cx="{win_x+win_w*p}" cy="{win_y+h*0.075}" r="{h*0.05}" fill="url(#bulb)"/></g>' for p in (0.22, 0.5, 0.78))
    plants = "".join(
        f'<rect x="{px-18}" y="{ground-40}" width="36" height="40" rx="6" fill="{V["trim"]}"/>'
        f'<ellipse cx="{px}" cy="{ground-52}" rx="30" ry="26" fill="#2F5A3F"/>'
        f'<ellipse cx="{px-14}" cy="{ground-62}" rx="16" ry="18" fill="#3D7350"/>' for px in (fx - 34, fx + fw + 34))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
 <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAL['night']}"/><stop offset=".7" stop-color="{PAL['dusk']}"/><stop offset="1" stop-color="#8A6A4A"/></linearGradient>
 <linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE3AE"/><stop offset="1" stop-color="#E9A866"/></linearGradient>
 <radialGradient id="bulb"><stop offset="0" stop-color="#FFE7B8" stop-opacity=".9"/><stop offset="1" stop-color="#FFE7B8" stop-opacity="0"/></radialGradient>
 <radialGradient id="spill" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#FFD9A0" stop-opacity=".55"/><stop offset="1" stop-color="#FFD9A0" stop-opacity="0"/></radialGradient>
 <radialGradient id="lampglow"><stop offset="0" stop-color="#FFE7B8" stop-opacity=".8"/><stop offset="1" stop-color="#FFE7B8" stop-opacity="0"/></radialGradient>
</defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<path d="M0,{h*0.42} h{w*0.12} v-{h*0.12} h{w*0.06} v{h*0.12} h{w*0.0} V{ground} H0 Z" fill="#20302A"/>
<path d="M{w},{h*0.3} h-{w*0.13} v{h*0.1} h-{w*0.04} V{ground} H{w} Z" fill="#20302A"/>
<rect x="{w*0.02}" y="{h*0.48}" width="{w*0.05}" height="{h*0.07}" fill="#C79A5E" opacity=".55"/>
<rect x="{w*0.9}" y="{h*0.4}" width="{w*0.05}" height="{h*0.07}" fill="#C79A5E" opacity=".45"/>
<rect x="{fx}" y="{ftop}" width="{fw}" height="{ground-ftop}" fill="{V['facade']}"/>
{bricks}
<rect x="{fx-12}" y="{ftop-14}" width="{fw+24}" height="22" fill="{V['trim']}"/>
<rect x="{fx+fw*0.2}" y="{ftop+h*0.06}" width="{fw*0.6}" height="{h*0.12}" rx="8" fill="{PAL['ink']}" stroke="{PAL['bronze']}" stroke-width="3"/>
<text x="{fx+fw*0.5}" y="{ftop+h*0.145}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="{h*0.075}" letter-spacing="{h*0.012}" fill="{PAL['bronze']}">{sign}</text>
{aw}{sc}
<rect x="{win_x-8}" y="{win_y-8}" width="{win_w+16}" height="{win_h+16}" fill="{V['trim']}"/>
<rect x="{win_x}" y="{win_y}" width="{win_w}" height="{win_h}" fill="url(#win)"/>
{lamps}
<rect x="{win_x}" y="{win_y+win_h*0.72}" width="{win_w}" height="{win_h*0.28}" fill="#7A4E2E" opacity=".55"/>
<line x1="{win_x+win_w/2}" y1="{win_y}" x2="{win_x+win_w/2}" y2="{win_y+win_h}" stroke="{V['trim']}" stroke-width="6"/>
{_decal(kind, win_x+win_w*0.25, win_y+win_h*0.4, h*0.12, PAL['ink'])}
<rect x="{door_x-8}" y="{win_y-30}" width="{door_w+16}" height="{ground-win_y+30}" fill="{V['trim']}"/>
<rect x="{door_x}" y="{win_y-22}" width="{door_w}" height="{ground-win_y+22}" fill="#3A2A20"/>
<rect x="{door_x+door_w*0.15}" y="{win_y-6}" width="{door_w*0.7}" height="{(ground-win_y)*0.55}" fill="url(#win)" opacity=".9"/>
<circle cx="{door_x+door_w*0.8}" cy="{win_y+(ground-win_y)*0.62}" r="6" fill="{PAL['bronze']}"/>
<rect x="0" y="{ground}" width="{w}" height="{h-ground}" fill="#2B2620"/>
<rect x="0" y="{ground}" width="{w}" height="6" fill="#4A4036"/>
<path d="M{win_x},{ground+6} L{win_x+win_w},{ground+6} L{win_x+win_w+40},{h} L{win_x-40},{h} Z" fill="#FFD9A0" opacity=".12"/>
{plants}
<line x1="{w*0.08}" y1="{ground}" x2="{w*0.08}" y2="{h*0.38}" stroke="#151A17" stroke-width="10"/>
<rect x="{w*0.08-16}" y="{h*0.33}" width="32" height="40" rx="6" fill="#151A17"/>
<rect x="{w*0.08-10}" y="{h*0.34}" width="20" height="26" rx="4" fill="#FFE7B8"/>
<circle cx="{w*0.08}" cy="{h*0.36}" r="{h*0.14}" fill="url(#lampglow)"/>
</svg>'''


def park_svg(v, w, h):
    """Park scene. variant 0 = midday, 1 = late afternoon (mirrored layout), 2 = night with moon and stars."""
    v = int(v) % 3
    ground = h * 0.62
    skies = (("#6F9BC4", "#CFE0E8"), ("#2A3549", "#C98B5A"), ("#0E1424", "#2A3549"))
    sun = ((w*0.22, h*0.24, h*0.1, "#FFF1C9", 1), (w*0.62, h*0.5, h*0.13, "#F5D9A8", .9), (w*0.5, h*0.2, h*0.08, "#E9ECF2", 1))[v]
    stars = ""
    if v == 2:
        for i, (sx, sy) in enumerate(((0.12,0.1),(0.3,0.18),(0.42,0.08),(0.66,0.14),(0.8,0.07),(0.9,0.2),(0.2,0.3),(0.72,0.32))):
            stars += f'<circle cx="{w*sx}" cy="{h*sy}" r="{3 if i % 2 else 2}" fill="#F5ECD7"/>'
    trees = ""
    tree_cols = ("#2F5A3F", "#3D7350") if v < 2 else ("#1E3A2A", "#264A35")
    for (x, r, c) in ((w*0.1, h*0.22, 0), (w*0.28, h*0.17, 1), (w*0.78, h*0.24, 0), (w*0.93, h*0.17, 1)):
        trees += f'<rect x="{x-7}" y="{ground-r*0.6}" width="14" height="{r*0.9}" fill="#3A2A20"/><circle cx="{x}" cy="{ground-r}" r="{r}" fill="{tree_cols[c]}"/>'
    flip = f' transform="translate({w},0) scale(-1,1)"' if v == 1 else ""
    lamp = ""
    if v == 2:
        lamp = (f'<line x1="{w*0.36}" y1="{ground+30}" x2="{w*0.36}" y2="{h*0.42}" stroke="#151A17" stroke-width="8"/>'
                f'<circle cx="{w*0.36}" cy="{h*0.41}" r="12" fill="#FFE7B8"/><circle cx="{w*0.36}" cy="{h*0.41}" r="{h*0.1}" fill="#FFE7B8" opacity=".18"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{skies[v][0]}"/><stop offset="1" stop-color="{skies[v][1]}"/></linearGradient>
<linearGradient id="grass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{"#2F5A3F" if v < 2 else "#1B3324"}"/><stop offset="1" stop-color="#13241A"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
{stars}
<circle cx="{sun[0]}" cy="{sun[1]}" r="{sun[2]}" fill="{sun[3]}" opacity="{sun[4]}"/>
<g{flip}>
<path d="M0,{ground} Q{w*0.3},{ground-40} {w*0.55},{ground-10} T{w},{ground-20} V{h} H0 Z" fill="url(#grass)"/>
{trees}
<path d="M{w*0.42},{h} Q{w*0.5},{h*0.8} {w*0.56},{ground} L{w*0.6},{ground} Q{w*0.58},{h*0.8} {w*0.66},{h} Z" fill="#C9A577" opacity="{.85 if v < 2 else .5}"/>
<g fill="#3A2A20"><rect x="{w*0.68}" y="{h*0.74}" width="{w*0.14}" height="10"/><rect x="{w*0.68}" y="{h*0.69}" width="{w*0.14}" height="8"/>
<rect x="{w*0.69}" y="{h*0.74}" width="8" height="34"/><rect x="{w*0.8}" y="{h*0.74}" width="8" height="34"/></g>
{lamp}
</g>
</svg>'''


def train_svg(v, w, h):
    """Train at a platform. variant 0 = dusk, 1 = daytime, 2 = daytime with a small stone depot beside the track."""
    top, bot = {0: ("#2A3549", "#8A6A4A"), 1: ("#6F9BC4", "#E3D9BF"), 2: ("#7FA6C9", "#EADFC6")}.get(v, ("#2A3549", "#8A6A4A"))
    depot = ""
    if v == 2:
        x0, dw, y0, dh = w*0.06, w*0.16, h*0.44, h*0.31
        stones = ""
        rows = 6
        for r in range(rows):
            ry = y0 + r*dh/rows
            off = 0 if r % 2 == 0 else dw/8
            cx = x0 - off
            while cx < x0 + dw:
                sx, ex = max(cx, x0), min(cx + dw/4, x0 + dw)
                stones += f'<rect x="{sx+2}" y="{ry+2}" width="{ex-sx-4}" height="{dh/rows-4}" rx="4" fill="#A39886"/>'
                cx += dw/4
        depot = (f'<rect x="{x0}" y="{y0}" width="{dw}" height="{dh}" fill="#6E6556"/>' + stones
                 + f'<polygon points="{x0-w*0.015},{y0+2} {x0+dw/2},{h*0.31} {x0+dw+w*0.015},{y0+2}" fill="#5A3B2E"/>'
                 + f'<rect x="{x0+dw*0.55}" y="{y0+dh*0.42}" width="{dw*0.28}" height="{dh*0.58}" rx="4" fill="#3B2A22"/>'
                 + f'<rect x="{x0+dw*0.12}" y="{y0+dh*0.3}" width="{dw*0.26}" height="{dh*0.24}" fill="#FFE7B8"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<rect x="0" y="{h*0.2}" width="{w}" height="14" fill="#1B2C23"/>
<g fill="#1B2C23">{''.join(f'<rect x="{x}" y="{h*0.2}" width="10" height="{h*0.5}"/>' for x in range(40, int(w), 180))}</g>
<rect x="{w*0.3}" y="{h*0.3}" width="{w*0.4}" height="{h*0.45}" rx="40" fill="#C9CFC8"/>
<rect x="{w*0.34}" y="{h*0.36}" width="{w*0.32}" height="{h*0.16}" rx="12" fill="#2A3549"/>
<rect x="{w*0.3}" y="{h*0.56}" width="{w*0.4}" height="18" fill="{PAL['bronze']}"/>
<circle cx="{w*0.37}" cy="{h*0.66}" r="16" fill="#FFE7B8"/><circle cx="{w*0.63}" cy="{h*0.66}" r="16" fill="#FFE7B8"/>
<rect x="0" y="{h*0.75}" width="{w}" height="{h*0.25}" fill="#3A3530"/>
<rect x="0" y="{h*0.75}" width="{w}" height="10" fill="{PAL['bronze']}"/>
{depot}
</svg>'''


def parking_svg(v, w, h):
    """Open-air commuter parking lot: painted spaces, parked cars, a P sign."""
    cars = ""
    for i, c in enumerate(("#8FA3B5", "#B5583F", "#C9CFC8", "#4F6F5A", "#D9B26B")):
        x = w * (0.1 + 0.17 * i)
        cars += (f'<rect x="{x}" y="{h*0.56}" width="{w*0.12}" height="{h*0.15}" rx="16" fill="{c}"/>'
                 f'<rect x="{x+w*0.02}" y="{h*0.585}" width="{w*0.08}" height="{h*0.05}" rx="6" fill="#2A3549"/>'
                 f'<circle cx="{x+w*0.025}" cy="{h*0.71}" r="11" fill="#1B2C23"/><circle cx="{x+w*0.095}" cy="{h*0.71}" r="11" fill="#1B2C23"/>')
    lines = "".join(f'<rect x="{w*(0.085+0.17*i)}" y="{h*0.54}" width="6" height="{h*0.26}" fill="#E8E2D2"/>' for i in range(6))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F9BC4"/><stop offset="1" stop-color="#E3D9BF"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<rect x="0" y="{h*0.42}" width="{w}" height="{h*0.1}" fill="#2F5A3F"/>
<rect x="0" y="{h*0.5}" width="{w}" height="{h*0.5}" fill="#4A4A48"/>
{lines}{cars}
<rect x="{w*0.875}" y="{h*0.3}" width="10" height="{h*0.22}" fill="#1B2C23"/>
<rect x="{w*0.825}" y="{h*0.17}" width="{w*0.12}" height="{w*0.12}" rx="12" fill="#2A5AA8"/>
<text x="{w*0.885}" y="{h*0.17+w*0.092}" font-family="Montserrat,Arial,sans-serif" font-weight="800" font-size="{w*0.085}" fill="#FFFFFF" text-anchor="middle">P</text>
</svg>'''


def highway_svg(v, w, h):
    """Interstate with a green exit sign (Therm's local place cards; no real sign reproduced)."""
    dashes = "".join(f'<polygon points="{w*0.5-2-i*3},{h*(0.5+0.1*i)} {w*0.5+2+i*3},{h*(0.5+0.1*i)} {w*0.5+3+i*4},{h*(0.56+0.11*i)} {w*0.5-3-i*4},{h*(0.56+0.11*i)}" fill="#F1E6C9"/>' for i in range(5))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F9BC4"/><stop offset="1" stop-color="#E3D9BF"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<path d="M0,{h*0.5} Q{w*0.25},{h*0.34} {w*0.5},{h*0.46} T{w},{h*0.42} V{h*0.56} H0 Z" fill="#2F5A3F"/>
<rect x="0" y="{h*0.5}" width="{w}" height="{h*0.5}" fill="#3D7350"/>
<polygon points="{w*0.46},{h*0.5} {w*0.54},{h*0.5} {w*0.95},{h} {w*0.05},{h}" fill="#4A4A48"/>
{dashes}
<rect x="{w*0.68}" y="{h*0.46}" width="10" height="{h*0.2}" fill="#1B2C23"/><rect x="{w*0.88}" y="{h*0.46}" width="10" height="{h*0.2}" fill="#1B2C23"/>
<rect x="{w*0.64}" y="{h*0.16}" width="{w*0.3}" height="{h*0.3}" rx="10" fill="#1F6B45" stroke="#FFFFFF" stroke-width="4"/>
<text x="{w*0.79}" y="{h*0.28}" font-family="Montserrat,Arial,sans-serif" font-weight="800" font-size="{h*0.075}" fill="#FFFFFF" text-anchor="middle">EXIT 30</text>
<text x="{w*0.79}" y="{h*0.39}" font-family="Montserrat,Arial,sans-serif" font-weight="600" font-size="{h*0.055}" fill="#FFFFFF" text-anchor="middle">Howard Blvd</text>
</svg>'''


def lake_svg(v, w, h):
    """Lake scene, daytime. variant 0 = midday, 1 = late afternoon (mirrored)."""
    v = int(v) % 2
    sky = (("#6F9BC4", "#CFE0E8"), ("#B98F6B", "#F0D6AE"))[v]
    shore = h * 0.46
    trees = ""
    for (x, r, c) in ((w*0.08, h*0.14, "#2F5A3F"), (w*0.24, h*0.11, "#3D7350"), (w*0.88, h*0.13, "#2F5A3F")):
        trees += f'<rect x="{x-6}" y="{shore-r*0.5}" width="12" height="{r*0.7}" fill="#3A2A20"/><circle cx="{x}" cy="{shore-r}" r="{r}" fill="{c}"/>'
    flip = f' transform="translate({w},0) scale(-1,1)"' if v else ""
    ripples = "".join(f'<rect x="{w*a}" y="{h*b}" width="{w*c}" height="4" rx="2" fill="#E8F1F4" opacity=".45"/>' for a, b, c in ((.12,.55,.2),(.48,.6,.26),(.25,.68,.18),(.62,.72,.2)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<circle cx="{w*0.68}" cy="{h*0.2}" r="{h*0.08}" fill="#FFF1C9"/>
<g{flip}>
<path d="M0,{shore} Q{w*0.4},{shore-46} {w},{shore-14} V{shore+24} H0 Z" fill="#2F5A3F"/>
{trees}
<rect y="{shore}" width="{w}" height="{h*0.38}" fill="#4F86A6"/>
{ripples}
<path d="M0,{h*0.8} Q{w*0.5},{h*0.74} {w},{h*0.83} V{h} H0 Z" fill="#2F5A3F"/>
<path d="M{w*0.1},{h} Q{w*0.32},{h*0.84} {w*0.72},{h*0.8} L{w*0.78},{h*0.83} Q{w*0.44},{h*0.9} {w*0.28},{h} Z" fill="#C9A577" opacity=".85"/>
</g></svg>'''


def trail_svg(v, w, h):
    """Old rail-bed trail through woods, daytime: straight path, faded ties, no bench or lamp."""
    ground = h * 0.46
    trees = ""
    for (x, r, c) in ((.06,.17,"#2F5A3F"),(.2,.14,"#3D7350"),(.34,.1,"#2F5A3F"),(.66,.1,"#3D7350"),(.8,.15,"#2F5A3F"),(.95,.18,"#3D7350")):
        trees += f'<rect x="{w*x-6}" y="{ground-h*r*0.5}" width="12" height="{h*r*0.8}" fill="#3A2A20"/><circle cx="{w*x}" cy="{ground-h*r}" r="{h*r}" fill="{c}"/>'
    ties = ""
    for i in range(7):
        t = i / 6
        y = ground + (h - ground) * (t ** 1.5) * 0.96 + 6
        hw = w * (0.03 + 0.2 * t)
        ties += f'<rect x="{w*0.5-hw}" y="{y}" width="{hw*2}" height="{3+9*t}" fill="#7A6146" opacity=".65"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F9BC4"/><stop offset="1" stop-color="#CFE0E8"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<path d="M0,{ground} H{w} V{h} H0 Z" fill="#2F5A3F"/>
{trees}
<path d="M{w*0.47},{ground} L{w*0.53},{ground} L{w*0.8},{h} L{w*0.2},{h} Z" fill="#C9A577"/>
{ties}
</svg>'''


def mill_svg(v, w, h):
    """Old stone grist mill by a stream with a wooden water wheel, daytime (generic, not a real building)."""
    ground = h * 0.62
    trees = ""
    for (x, r, c) in ((.07,.16,"#2F5A3F"),(.2,.12,"#3D7350"),(.86,.17,"#2F5A3F"),(.97,.12,"#3D7350")):
        trees += f'<rect x="{w*x-6}" y="{ground-h*r*0.5}" width="12" height="{h*r*0.8}" fill="#3A2A20"/><circle cx="{w*x}" cy="{ground-h*r}" r="{h*r}" fill="{c}"/>'
    bx, bw, by = w*0.3, w*0.36, h*0.3
    stones = "".join(f'<rect x="{bx+12+(i%5)*bw/5.2+(8 if (i//5)%2 else 0)}" y="{by+h*0.08+(i//5)*h*0.055}" width="{bw/6}" height="{h*0.04}" rx="5" fill="#9C9384" opacity=".55"/>' for i in range(20))
    cx, cy, R = bx-w*0.02, ground-h*0.05, h*0.17
    spokes = "".join(f'<line x1="{cx}" y1="{cy}" x2="{cx+R*__import__("math").cos(a*0.5236)}" y2="{cy+R*__import__("math").sin(a*0.5236)}" stroke="#5A3F2A" stroke-width="6"/>' for a in range(12))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F9BC4"/><stop offset="1" stop-color="#E3D9BF"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<circle cx="{w*0.6}" cy="{h*0.2}" r="{h*0.07}" fill="#FFF1C9"/>
<path d="M0,{ground} Q{w*0.4},{ground-30} {w},{ground-8} V{h} H0 Z" fill="#2F5A3F"/>
{trees}
<rect x="{bx}" y="{by+h*0.06}" width="{bw}" height="{ground-by-h*0.06}" fill="#B8AE9C"/>
{stones}
<polygon points="{bx-14},{by+h*0.07} {bx+bw/2},{by-h*0.1} {bx+bw+14},{by+h*0.07}" fill="#5A3F2A"/>
<rect x="{bx+bw*0.4}" y="{ground-h*0.16}" width="{bw*0.2}" height="{h*0.16}" fill="#3A2A20"/>
<rect x="{bx+bw*0.12}" y="{by+h*0.12}" width="{bw*0.16}" height="{h*0.08}" fill="#2A3549"/>
<rect x="{bx+bw*0.72}" y="{by+h*0.12}" width="{bw*0.16}" height="{h*0.08}" fill="#2A3549"/>
<path d="M0,{h*0.8} Q{w*0.3},{h*0.74} {w*0.6},{h*0.82} T{w},{h*0.8} V{h} H0 Z" fill="#4F86A6"/>
<rect x="{w*0.1}" y="{h*0.86}" width="{w*0.16}" height="4" rx="2" fill="#E8F1F4" opacity=".5"/><rect x="{w*0.55}" y="{h*0.9}" width="{w*0.2}" height="4" rx="2" fill="#E8F1F4" opacity=".5"/>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#6B4A30" stroke-width="14"/>
{spokes}
<circle cx="{cx}" cy="{cy}" r="14" fill="#3A2A20"/>
</svg>'''


def museum_svg(v, w, h):
    """Generic stately old house museum at winter dusk, a lit decorated tree in the center window
    and a wreath on the door (generic, not a real building)."""
    ground = h * 0.74
    bx, bw, by = w*0.2, w*0.6, h*0.3
    # variant: 0 winter dusk, cream stone; 1 clear winter day, red brick; 2 night, grey stone
    sky_top, sky_bot, facade = (("#1B2438", "#6B4F3A", "#E3D9BF"), ("#6FA3C8", "#CFE3EE", "#9C4A36"), ("#0F1626", "#2E3B55", "#B9B6AE"))[v % 3]
    win = ""
    for i, x in enumerate((0.08, 0.27, 0.6, 0.79)):
        for y in (0.12, 0.42):
            win += f'<rect x="{bx+bw*x}" y="{by+h*y}" width="{bw*0.13}" height="{h*0.12}" fill="#FFD98A"/><line x1="{bx+bw*(x+0.065)}" y1="{by+h*y}" x2="{bx+bw*(x+0.065)}" y2="{by+h*(y+0.12)}" stroke="#4A3428" stroke-width="4"/>'
    cols = "".join(f'<rect x="{bx+bw*x}" y="{by+h*0.04}" width="{bw*0.035}" height="{ground-by-h*0.04}" fill="#F5ECD7"/>' for x in (0.39, 0.47, 0.53, 0.61))
    tx, ty = bx+bw*0.5, by+h*0.13
    tree = (f'<polygon points="{tx},{ty} {tx-28},{ty+52} {tx+28},{ty+52}" fill="#2F5A3F"/>'
            f'<circle cx="{tx-10}" cy="{ty+30}" r="4" fill="#B5533C"/><circle cx="{tx+12}" cy="{ty+40}" r="4" fill="#E1B785"/><circle cx="{tx+2}" cy="{ty+18}" r="4" fill="#FFF1C9"/>')
    snow = "".join(f'<circle cx="{w*x}" cy="{h*y}" r="3" fill="#F5ECD7" opacity=".8"/>' for x, y in ((.06,.1),(.15,.3),(.3,.08),(.85,.12),(.93,.34),(.72,.06),(.5,.05),(.1,.55),(.9,.6)))
    trees = "".join(f'<polygon points="{w*x},{ground-h*r} {w*x-h*r*0.35},{ground} {w*x+h*r*0.35},{ground}" fill="#1E3A2A"/>' for x, r in ((.07,.32),(.14,.24),(.88,.3),(.95,.22)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky_top}"/><stop offset="1" stop-color="{sky_bot}"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
{snow}
<rect x="0" y="{ground}" width="{w}" height="{h-ground}" fill="#E8E4DA"/>
{trees}
<rect x="{bx}" y="{by}" width="{bw}" height="{ground-by}" fill="{facade}"/>
<polygon points="{bx-16},{by+4} {bx+bw/2},{by-h*0.12} {bx+bw+16},{by+4}" fill="#3A2A20"/>
<polygon points="{bx+bw*0.36},{by+h*0.04} {bx+bw/2},{by-h*0.04} {bx+bw*0.64},{by+h*0.04}" fill="#F5ECD7"/>
{win}
<rect x="{tx-40}" y="{by+h*0.12}" width="80" height="{h*0.12}" fill="#FFD98A"/>
{cols}
<rect x="{tx-26}" y="{ground-h*0.16}" width="52" height="{h*0.16}" fill="#1F352D"/>
<circle cx="{tx}" cy="{ground-h*0.11}" r="15" fill="none" stroke="#2F5A3F" stroke-width="8"/><circle cx="{tx}" cy="{ground-h*0.11+15}" r="4" fill="#B5533C"/>
<rect x="{w*0.42}" y="{ground}" width="{w*0.16}" height="{h-ground}" fill="#C9C1B0"/>
<polygon points="{w*0.13},{h*0.36} {w*0.04},{h*0.9} {w*0.22},{h*0.9}" fill="#2F5A3F"/>
<rect x="{w*0.125}" y="{h*0.9}" width="{w*0.012}" height="{h*0.05}" fill="#3A2A20"/>
<polygon points="{w*0.13},{h*0.31} {w*0.137},{h*0.345} {w*0.123},{h*0.345}" fill="#FFD98A"/>
<circle cx="{w*0.13}" cy="{h*0.33}" r="9" fill="#FFD98A"/>
{"".join(f'<circle cx="{w*x}" cy="{h*y}" r="6" fill="{c}"/>' for x, y, c in ((.11,.5,"#B5533C"),(.15,.56,"#FFF1C9"),(.09,.66,"#E1B785"),(.17,.7,"#B5533C"),(.12,.78,"#FFF1C9"),(.07,.84,"#B5533C"),(.19,.83,"#E1B785"),(.14,.62,"#E1B785")))}
<polygon points="{w*0.87},{h*0.42} {w*0.8},{h*0.9} {w*0.94},{h*0.9}" fill="#3D7350"/>
{"".join(f'<circle cx="{w*x}" cy="{h*y}" r="5" fill="{c}"/>' for x, y, c in ((.86,.55,"#FFF1C9"),(.89,.65,"#B5533C"),(.84,.74,"#E1B785"),(.9,.82,"#FFF1C9"),(.83,.85,"#B5533C")))}
</svg>'''


def chalets_svg(v, w, h):
    """Generic outdoor holiday market: three small wooden chalets with string lights on a plaza at dusk
    (generic, not a real market)."""
    ground = h * 0.7
    huts = ""
    for i, (x, col) in enumerate(((0.06, "#6B4A30"), (0.37, "#5A3F2A"), (0.68, "#6B4A30"))):
        bx, bw = w*x, w*0.26
        huts += (f'<rect x="{bx}" y="{ground-h*0.3}" width="{bw}" height="{h*0.3}" fill="{col}"/>'
                 f'<polygon points="{bx-14},{ground-h*0.29} {bx+bw/2},{ground-h*0.5} {bx+bw+14},{ground-h*0.29}" fill="#F5ECD7"/>'
                 f'<rect x="{bx+bw*0.12}" y="{ground-h*0.22}" width="{bw*0.76}" height="{h*0.12}" fill="#FFD98A"/>'
                 f'<rect x="{bx+bw*0.06}" y="{ground-h*0.1}" width="{bw*0.88}" height="{h*0.03}" fill="#3A2A20"/>'
                 + "".join(f'<rect x="{bx+bw*(0.16+k*0.18)}" y="{ground-h*0.155}" width="{bw*0.12}" height="{h*0.05}" rx="4" fill="{c}"/>' for k, c in enumerate(("#B5533C", "#2F5A3F", "#E1B785", "#1F352D"))))
    bulbs = "".join(f'<circle cx="{w*k/24}" cy="{h*0.12 + h*0.06*abs(((k % 8) - 4)/4)}" r="6" fill="#FFE7B8"/>' for k in range(25))
    snow = "".join(f'<circle cx="{w*x}" cy="{h*y}" r="3" fill="#F5ECD7" opacity=".8"/>' for x, y in ((.1,.3),(.25,.06),(.4,.28),(.58,.08),(.75,.3),(.9,.1),(.95,.34)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A3549"/><stop offset="1" stop-color="#C98B5A"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
{snow}
<path d="M0,{h*0.12} Q{w*0.25},{h*0.2} {w*0.5},{h*0.12} T{w},{h*0.12}" stroke="#16201A" stroke-width="3" fill="none"/>
{bulbs}
<rect x="0" y="{ground}" width="{w}" height="{h-ground}" fill="#9C9384"/>
{"".join(f'<rect x="{w*k/8}" y="{ground}" width="2" height="{h-ground}" fill="#7E7668"/>' for k in range(1, 8))}
{huts}
</svg>'''


def theater_svg(v, w, h):
    """Generic stage with red curtains, a spotlight and dancers' silhouettes (generic, no real theater or people)."""
    floor = h * 0.78
    curt = ""
    for i in range(6):
        curt += f'<rect x="{i*w*0.035}" y="0" width="{w*0.035}" height="{h}" fill="{"#8E2F25" if i % 2 else "#A63A2E"}"/>'
        curt += f'<rect x="{w-(i+1)*w*0.035}" y="0" width="{w*0.035}" height="{h}" fill="{"#8E2F25" if i % 2 else "#A63A2E"}"/>'
    val = "".join(f'<path d="M{w*x},{h*0.0} q{w*0.05},{h*0.12} {w*0.1},0" fill="#8E2F25"/>' for x in (0.2,0.3,0.4,0.5,0.6,0.7))
    def dancer(x, flip):
        s = -1 if flip else 1
        return (f'<g fill="#16201A"><circle cx="{x}" cy="{floor-h*0.36}" r="{h*0.035}"/>'
                f'<path d="M{x-10},{floor-h*0.32} L{x+10},{floor-h*0.32} L{x+6},{floor-h*0.16} L{x-6},{floor-h*0.16} Z"/>'
                f'<path d="M{x-6},{floor-h*0.17} L{x-30*s},{floor} M{x+6},{floor-h*0.17} L{x+40*s},{floor-h*0.08}" stroke="#16201A" stroke-width="12" stroke-linecap="round"/>'
                f'<path d="M{x-8},{floor-h*0.3} L{x-55*s},{floor-h*0.42} M{x+8},{floor-h*0.3} L{x+50*s},{floor-h*0.2}" stroke="#16201A" stroke-width="10" stroke-linecap="round"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="{w}" height="{h}" fill="#13241A"/>
<polygon points="{w*0.45},0 {w*0.55},0 {w*0.75},{floor} {w*0.25},{floor}" fill="#FFF1C9" opacity=".22"/>
<rect x="0" y="{floor}" width="{w}" height="{h-floor}" fill="#5A3F2A"/>
<ellipse cx="{w*0.5}" cy="{floor+6}" rx="{w*0.25}" ry="{h*0.04}" fill="#FFF1C9" opacity=".35"/>
{dancer(w*0.42, False)}
{dancer(w*0.6, True)}
{curt}
<rect x="0" y="0" width="{w}" height="{h*0.06}" fill="#8E2F25"/>
{val}
</svg>'''


def waterfall_svg(v, w, h):
    """Wide waterfall dropping over a rocky cliff into a river gorge, daytime, with a footbridge (generic, not a real place)."""
    top, pool = h * 0.34, h * 0.78
    trees = ""
    for (x, r, c) in ((.06,.11,"#2F5A3F"),(.17,.08,"#3D7350"),(.83,.1,"#3D7350"),(.95,.12,"#2F5A3F")):
        trees += f'<rect x="{w*x-5}" y="{top-h*r*0.4}" width="10" height="{h*r*0.6}" fill="#3A2A20"/><circle cx="{w*x}" cy="{top-h*r}" r="{h*r}" fill="{c}"/>'
    streaks = "".join(f'<rect x="{w*0.3+i*w*0.4/14}" y="{top+6+(i%3)*8}" width="{w*0.012}" height="{pool-top-30-(i%4)*10}" rx="4" fill="#FFFFFF" opacity="{.35+(i%3)*.15}"/>' for i in range(14))
    foam = "".join(f'<circle cx="{w*0.3+i*w*0.4/9}" cy="{pool-4}" r="{h*0.035+(i%2)*6}" fill="#F4F8FA" opacity=".9"/>' for i in range(10))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F9BC4"/><stop offset="1" stop-color="#CFE0E8"/></linearGradient>
<linearGradient id="fall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FC1DA"/><stop offset="1" stop-color="#D9EDF5"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<circle cx="{w*0.78}" cy="{h*0.14}" r="{h*0.07}" fill="#FFF1C9"/>
<path d="M0,{top} H{w*0.3} V{pool} H0 Z" fill="#6E5E50"/>
<path d="M{w*0.7},{top} H{w} V{pool} H{w*0.7} Z" fill="#6E5E50"/>
<g fill="#5A4C40" opacity=".8"><rect x="{w*0.04}" y="{top+h*0.1}" width="{w*0.12}" height="{h*0.05}" rx="6"/><rect x="{w*0.14}" y="{top+h*0.24}" width="{w*0.1}" height="{h*0.05}" rx="6"/>
<rect x="{w*0.76}" y="{top+h*0.13}" width="{w*0.12}" height="{h*0.05}" rx="6"/><rect x="{w*0.84}" y="{top+h*0.28}" width="{w*0.1}" height="{h*0.05}" rx="6"/></g>
<rect x="{w*0.3}" y="{top}" width="{w*0.4}" height="{pool-top}" fill="url(#fall)"/>
{streaks}
<rect x="0" y="{top-8}" width="{w}" height="14" fill="#2F5A3F"/>
{trees}
<rect x="0" y="{pool}" width="{w}" height="{h-pool}" fill="#4A86A8"/>
{foam}
<g stroke="#F5ECD7" stroke-width="3" opacity=".6"><line x1="{w*0.1}" y1="{h*0.9}" x2="{w*0.24}" y2="{h*0.9}"/><line x1="{w*0.72}" y1="{h*0.94}" x2="{w*0.88}" y2="{h*0.94}"/></g>

</svg>'''


def render_scene(kind, variant, out_png, w=920, h=560):
    from home_scenes import HOME_KINDS, home_svg
    if kind in HOME_KINDS:
        svg = home_svg(kind, variant, w, h)
    elif kind == "park":
        svg = park_svg(variant, w, h)
    elif kind == "waterfall":
        svg = waterfall_svg(variant, w, h)
    elif kind == "lake":
        svg = lake_svg(variant, w, h)
    elif kind == "trail":
        svg = trail_svg(variant, w, h)
    elif kind == "mill":
        svg = mill_svg(variant, w, h)
    elif kind == "museum":
        svg = museum_svg(variant, w, h)
    elif kind == "chalets":
        svg = chalets_svg(variant, w, h)
    elif kind == "theater":
        svg = theater_svg(variant, w, h)
    elif kind == "train":
        svg = train_svg(variant, w, h)
    elif kind == "parking":
        svg = parking_svg(variant, w, h)
    elif kind == "highway":
        svg = highway_svg(variant, w, h)
    else:
        svg = storefront_svg(kind if kind in SIGN else "default", variant, w, h)
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=w * 2, output_height=h * 2)
    im = Image.open(io.BytesIO(png)).convert("RGB").resize((w, h), Image.LANCZOS)
    im.save(out_png)
    return out_png


if __name__ == "__main__":
    import sys
    render_scene(sys.argv[1], int(sys.argv[2]), sys.argv[3])
