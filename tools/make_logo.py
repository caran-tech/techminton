#!/usr/bin/env python3
"""태전테크민턴 로고 SVG 생성기.

공식 로고 구성
  · 마름모 TM 엠블럼 (공식 심볼)
  · TECHMINT★N 워드마크 (별이 O 자리)
  · 셔틀콕은 아래로 떨어지는 방향(코르크 아래, 깃털 위)으로 배치
"""
import math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'
f = TTFont(FONT)
gs = f.getGlyphSet(); cmap = f.getBestCmap(); hmtx = f['hmtx']
CAP = 1474.0
TRACK = -95


def gp(ch):
    pen = SVGPathPen(gs)
    gs[cmap[ord(ch)]].draw(pen)
    return pen.getCommands()


def star_path(cx, cy, R, r, skew=0.0, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        ang = rot + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        y = cy + rad * math.sin(ang)
        x = cx + rad * math.cos(ang) + skew * (y - cy)
        pts.append((x, y))
    return 'M ' + ' L '.join(f'{px:.1f},{py:.1f}' for px, py in pts) + ' Z'


def shuttlecock(cx, cy, size=1.0, tilt=20.0, feather='#FFFFFF', cork='#FFC53D'):
    """코르크가 아래, 깃털이 위를 향한(떨어지는) 셔틀콕."""
    s = size
    petal = (f'<path d="M 0 {-14*s:.1f} '
             f'C {-26*s:.1f} {-70*s:.1f} {-34*s:.1f} {-190*s:.1f} {-13*s:.1f} {-300*s:.1f} '
             f'L {13*s:.1f} {-300*s:.1f} '
             f'C {34*s:.1f} {-190*s:.1f} {26*s:.1f} {-70*s:.1f} 0 {-14*s:.1f} Z" '
             f'fill="{feather}" opacity="0.97"/>')
    feathers = ''.join(f'<g transform="rotate({a})">{petal}</g>' for a in (-34, -22, -11, 0, 11, 22, 34))
    return (f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({tilt})">'
            f'{feathers}'
            f'<path d="M {-16*s:.1f} {-8*s:.1f} q 0 {-22*s:.1f} {16*s:.1f} {-22*s:.1f} '
            f'q {16*s:.1f} 0 {16*s:.1f} {22*s:.1f} q 0 {26*s:.1f} {-16*s:.1f} {26*s:.1f} '
            f'q {-16*s:.1f} 0 {-16*s:.1f} {-26*s:.1f} Z" fill="{cork}"/>'
            f'</g>')


def diamond_path(x, y, w, h):
    cx = x + w / 2
    cy = y + h / 2
    return f'M {cx:.1f} {y:.1f} L {x + w:.1f} {cy:.1f} L {cx:.1f} {y + h:.1f} L {x:.1f} {cy:.1f} Z'


def emblem(x, y, h, color='#FFFFFF'):
    w = h * 0.84
    sw = h * 0.105
    cx, cy = x + w / 2, y + h / 2
    th = h * 0.30
    scale = th / CAP
    tw = hmtx['T'][0] * scale
    mw = hmtx['M'][0] * scale
    overlap = th * 0.30
    total = tw + mw - overlap
    tx = cx - total / 2
    baseline = cy + th * 0.5
    return (f'<g>'
            f'<path d="{diamond_path(x, y, w, h)}" fill="none" stroke="{color}" '
            f'stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
            f'<g transform="translate({tx:.1f},{baseline:.1f}) scale({scale:.5f},{-scale:.5f})" fill="{color}">'
            f'<path d="{gp("T")}"/>'
            f'<path d="{gp("M")}" transform="translate({(tw - overlap) / scale:.1f},0)"/>'
            f'</g>'
            f'</g>')


def build(ink='#FFFFFF', ink_bottom='#D5E2F0', emblem_color='#FFFFFF',
          gold=('#FFE39A', '#FFC53D', '#E9A00B'), feather='#FFFFFF', cork='#FFC53D'):
    seq = list('TECHMiNT')
    x = 0.0
    parts = []
    for ch in seq:
        parts.append((ch, x, gp(ch)))
        x += hmtx[ch][0] + TRACK

    star_w = 1880
    star_cx = x + star_w / 2 - 30
    after = star_cx + star_w / 2 - 110
    parts.append(('N', after, gp('N')))
    word_end = after + hmtx['N'][0]

    emb_h = CAP * 2.30
    emb_w = emb_h * 0.84
    off_x = emb_w + CAP * 0.40

    star_cy = -CAP / 2 - 30
    R = 1040
    star = star_path(star_cx + off_x, star_cy, R, R * 0.40, skew=0.18)
    star_inner = star_path(star_cx + off_x, star_cy, R * 0.60, R * 0.24, skew=0.18)

    letters = ''.join(f'<path transform="translate({xo + off_x:.1f},0)" d="{d}"/>' for ch, xo, d in parts)

    sh_cx = star_cx + off_x + R * 0.95
    sh_cy = star_cy - R * 1.22
    sh_size = 3.8
    top = min(-emb_h * 0.02, sh_cy - 300 * sh_size - 60)
    bottom = 150
    width = word_end + off_x + 40

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {top:.0f} {width:.0f} {bottom - top:.0f}" '
           'role="img" aria-label="TECHMINTON 태전테크민턴">',
           '<defs>'
           f'<linearGradient id="mt-gold" x1="0" y1="0" x2="0.25" y2="1">'
           f'<stop offset="0%" stop-color="{gold[0]}"/><stop offset="45%" stop-color="{gold[1]}"/>'
           f'<stop offset="100%" stop-color="{gold[2]}"/></linearGradient>'
           f'<linearGradient id="mt-ink" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0%" stop-color="{ink}"/><stop offset="62%" stop-color="{ink}"/>'
           f'<stop offset="100%" stop-color="{ink_bottom}"/></linearGradient>'
           '</defs>']

    out.append(emblem(0, top, emb_h, emblem_color))
    out.append(f'<g transform="scale(1,-1)"><g fill="url(#mt-ink)">{letters}</g></g>')
    out.append(f'<path d="{star} {star_inner}" fill="url(#mt-gold)" fill-rule="evenodd"/>')
    out.append(shuttlecock(sh_cx, sh_cy, size=sh_size, feather=feather, cork=cork))
    out.append('</svg>')
    return '\n'.join(out)


def emblem_only(h=1000.0, color='#FFFFFF'):
    w = h * 0.84
    pad = h * 0.07
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad:.0f} {-pad:.0f} {w + pad*2:.0f} {h + pad*2:.0f}" '
            'role="img" aria-label="TECHMINTON">'
            f'{emblem(0, 0, h, color)}</svg>')


def favicon_svg(bg=('#1A79F8', '#0B4FBF')):
    import re
    mark = emblem_only(h=1000.0, color='#FFFFFF')
    inner = mark[mark.index('>') + 1: mark.rindex('</svg>')]
    vb = re.search(r'viewBox="([-\d. ]+)"', mark).group(1).split()
    x0, y0, vw, vh = [float(v) for v in vb]
    size = 40.0
    sc = size / vw
    tx = (64 - vw * sc) / 2
    ty = (64 - vh * sc) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="태전테크민턴">'
            f'<defs><linearGradient id="fbg" x1="0" y1="0" x2="0.3" y2="1">'
            f'<stop offset="0%" stop-color="{bg[0]}"/><stop offset="100%" stop-color="{bg[1]}"/></linearGradient></defs>'
            f'<rect width="64" height="64" rx="14" fill="url(#fbg)"/>'
            f'<g transform="translate({-x0*sc+tx:.2f},{-y0*sc+ty:.2f}) scale({sc:.5f})">{inner}</g></svg>')


if __name__ == '__main__':
    base = 'work/homepage/assets/logo/'
    # 밝은 파랑 배경용 (흰 워드마크)
    open(base + 'logo.svg', 'w', encoding='utf-8').write(
        build(ink='#FFFFFF', ink_bottom='#E7F0FB', emblem_color='#FFFFFF'))
    # 흰 배경용 (네이비 워드마크)
    open(base + 'logo-dark.svg', 'w', encoding='utf-8').write(
        build(ink='#0B2A55', ink_bottom='#3E6293', emblem_color='#0B5FD1'))
    open(base + 'mark.svg', 'w', encoding='utf-8').write(emblem_only(color='#FFFFFF'))
    open(base + 'mark-blue.svg', 'w', encoding='utf-8').write(emblem_only(color='#0B5FD1'))
    open(base + 'favicon.svg', 'w', encoding='utf-8').write(favicon_svg())
    print('written')
