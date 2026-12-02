"""Printable 2D drawing sheets (A3 landscape) of the R52 chajja: steel, pillars and slab only.

Run: python3 -m scripts.chajja_print_sheets   -> output/chajja-construction-design/Chajja-Print-Sheets.html
All dimensions mm; geometry and bars come straight from scripts/chajja_construction_design.py.
"""
import io, contextlib
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
    from scripts import chajja_construction_design as D

OUT = D.OUT
COL = dict(M1='#c00000', MC='#e07000', D1='#0050c8', E1='#6a1b9a', BL='#0a7d6c', BS='#9a7400', BD='#0088cc', V1='#3a7d1e')
NAMES = dict(M1='M1  8 mm top main @150', MC='MC  8 mm column-anchored main', D1='D1  8 mm distribution @150', E1='E1  8 mm end/joint trimmer (150 into pillar)',
             BL='BL  16 mm band bar (4 per bay)', BS='BS  8 mm stirrup @150', BD='BD  10 mm column dowel (epoxy)', V1='V1  10 mm beam dowel @300 (epoxy)')
bars = D.bars
BAYS, COLS, LEN, JA, JB = D.BAYS, D.COLS, D.LEN, D.JA, D.JB
TIP, WALL, DPC, THK, COL_U, COL_W = D.TIP, D.WALL, D.DPC, D.THK, D.COL_U, D.COL_W
top, soff = D.top, D.soff
CNAME = ('P04', 'P08', 'P10')


class Sheet:
    def __init__(self, no, title, scale_txt):
        self.no, self.title, self.scale_txt, self.e = no, title, scale_txt, []

    def add(self, s): self.e.append(s)
    def line(self, x1, y1, x2, y2, w=.25, c='#000', dash=None):
        self.add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"%s/>' % (x1, y1, x2, y2, c, w, (' stroke-dasharray="%s"' % dash) if dash else ''))
    def poly(self, pts, fill='none', stroke='#000', w=.3, dash=None, close=True):
        tag = 'polygon' if close else 'polyline'
        self.add('<%s points="%s" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"%s/>' % (tag, ' '.join('%.2f,%.2f' % p for p in pts), fill, stroke, w, (' stroke-dasharray="%s"' % dash) if dash else ''))
    def circ(self, x, y, r, fill='#000', stroke='none'): self.add('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" stroke="%s" stroke-width=".15"/>' % (x, y, r, fill, stroke))
    def text(self, x, y, t, size=2.8, anchor='start', c='#000', bold=False, rot=0):
        tr = ' transform="rotate(%d %.2f %.2f)"' % (rot, x, y) if rot else ''
        self.add('<text x="%.2f" y="%.2f" font-size="%.1f" text-anchor="%s" fill="%s"%s%s>%s</text>' % (x, y, size, anchor, c, ' font-weight="bold"' if bold else '', tr, t))
    def dimh(self, x1, x2, y, t, size=2.6):
        self.line(x1, y, x2, y, .18); [self.line(x - .9, y + .9, x + .9, y - .9, .22) for x in (x1, x2)]
        self.line(x1, y - 2, x1, y + 2, .15, '#555'); self.line(x2, y - 2, x2, y + 2, .15, '#555')
        self.text((x1 + x2) / 2, y - 1, t, size, 'middle')
    def dimv(self, y1, y2, x, t, size=2.6):
        self.line(x, y1, x, y2, .18); [self.line(x - .9, y + .9, x + .9, y - .9, .22) for y in (y1, y2)]
        self.line(x - 2, y1, x + 2, y1, .15, '#555'); self.line(x - 2, y2, x + 2, y2, .15, '#555')
        self.text(x - 1.2, (y1 + y2) / 2, t, size, 'middle', rot=-90)
    def leader(self, x1, y1, x2, y2, t, size=2.6, anchor='start', c='#000'):
        self.line(x1, y1, x2, y2, .18, c); self.circ(x1, y1, .45, c)
        self.text(x2 + (1 if anchor == 'start' else -1), y2 + .9, t, size, anchor, c)
    def svg(self):
        b = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" width="420mm" height="297mm" font-family="Helvetica,Arial,sans-serif">',
             '<defs><pattern id="h" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="2.2" stroke="#999" stroke-width=".18"/></pattern></defs>',
             '<rect x="0" y="0" width="420" height="297" fill="#fff"/>', '<rect x="8" y="8" width="404" height="281" fill="none" stroke="#000" stroke-width=".6"/>']
        b += self.e
        b += ['<rect x="8" y="268" width="404" height="21" fill="#fff" stroke="#000" stroke-width=".5"/>',
              '<line x1="250" y1="268" x2="250" y2="289" stroke="#000" stroke-width=".3"/><line x1="330" y1="268" x2="330" y2="289" stroke="#000" stroke-width=".3"/><line x1="378" y1="268" x2="378" y2="289" stroke="#000" stroke-width=".3"/>',
              '<text x="12" y="275" font-size="3.2" font-weight="bold">R52 EAST CHAJJA (P04 - P08 - P10): REINFORCEMENT DRAWINGS</text>',
              '<text x="12" y="281" font-size="4.2" font-weight="bold">%s</text>' % self.title,
              '<text x="12" y="286.3" font-size="2.3" fill="#a33">Detailing proposal on an assumed existing structure. To be verified and approved by a structural engineer before work. Dimensions in mm.</text>',
              '<text x="254" y="274.5" font-size="2.2" fill="#555">SCALE</text><text x="254" y="282" font-size="3.6" font-weight="bold">%s</text>' % self.scale_txt,
              '<text x="334" y="274.5" font-size="2.2" fill="#555">DATE</text><text x="334" y="282" font-size="3.2">02-12-2026</text>',
              '<text x="382" y="274.5" font-size="2.2" fill="#555">SHEET</text><text x="382" y="283" font-size="5" font-weight="bold">%s / 6</text>' % self.no,
              '</svg>']
        return ''.join(b)


def bw(dia, s): return max(dia * s, 0.35)


def legend(sh, x, y, marks):
    sh.text(x, y, 'KEY', 2.6, bold=True)
    for i, m in enumerate(marks):
        sh.line(x, y + 4.5 + i * 4.2, x + 9, y + 4.5 + i * 4.2, .9, COL[m]); sh.text(x + 11, y + 5.4 + i * 4.2, NAMES[m], 2.4)


def conc_section(sh, X, Y, s, with_column=False, col_top=800, beam=True):
    """Section outlines in the (u,v) plane: east (u<0) to the left. X(u), Y(v) mm->sheet."""
    # existing beam / slab edge and column outline (pillar)
    if with_column:
        sh.poly([(X(0), Y(-450)), (X(COL_U), Y(-450)), (X(COL_U), Y(col_top)), (X(0), Y(col_top))], 'url(#h)', '#000', .45)
        sh.text(X(COL_U), Y(col_top) - 3, 'PILLAR (existing, assumed 230 x 450), continues up', 2.6, 'end')
    else:
        sh.poly([(X(0), Y(-450)), (X(COL_U), Y(-450)), (X(COL_U), Y(0)), (X(0), Y(0))], 'url(#h)', '#000', .4)
        sh.poly([(X(COL_U), Y(-150)), (X(COL_U + 330), Y(-150)), (X(COL_U + 330), Y(0)), (X(COL_U), Y(0))], 'url(#h)', '#000', .4)
        sh.text(X(COL_U) + 2, Y(-300), 'EDGE BEAM (existing, assumed 230 x 450)', 2.6)
        sh.text(X(COL_U + 20), Y(-80), 'FIRST-FLOOR SLAB', 2.4)
    # new slab and band (outline)
    sh.poly([(X(TIP), Y(soff(TIP))), (X(0), Y(soff(0))), (X(0), Y(top(0))), (X(TIP), Y(top(TIP)))], '#eee', '#000', .5)
    if not with_column:
        sh.poly([(X(0), Y(DPC)), (X(WALL), Y(DPC)), (X(WALL), Y(DPC + 150)), (X(0), Y(DPC + 150))], '#eee', '#000', .5)
        sh.line(X(0), Y(0), X(COL_U), Y(0), .5)
        sh.line(X(0), Y(DPC), X(COL_U), Y(DPC), .2, '#666', '1 .8')      # DPC level only (reference)
        sh.text(X(COL_U) + 2, Y(DPC / 2) + 1, 'DPC level (ref.)', 2.1, c='#666')
    sh.text(X(TIP), Y(top(0)) - 4, 'CHAJJA SLAB 100 AT WALL -> 75 AT TIP', 2.6, bold=True)


def draw_rows_dots(sh, X, Y, s):
    for u in D.D1_U:
        sh.circ(X(u), Y(top(u) - 42), bw(8, s) / 2, COL['D1'])


# ---------------------------------------------------------------- SHEET 1: plan
sh1 = Sheet(1, 'PLAN - REINFORCEMENT (1:20) AND ENLARGED PLAN AT P04 END (1:10)', '1:20 and 1:10')
s = .05
X = lambda w: 25 + (w + 225) * s
Y = lambda u: 42 + (u - TIP) * s
for c, n in zip(COLS, CNAME):
    sh1.poly([(X(c - COL_W / 2), Y(0)), (X(c + COL_W / 2), Y(0)), (X(c + COL_W / 2), Y(COL_U)), (X(c - COL_W / 2), Y(COL_U))], 'url(#h)', '#000', .35)
    sh1.text(X(c), Y(COL_U) + 4.5, n + (' (centre line)' if n != 'P08' else ''), 2.6, 'middle', bold=True)
sh1.poly([(X(-225), Y(0)), (X(LEN + 225), Y(0)), (X(LEN + 225), Y(COL_U)), (X(-225), Y(COL_U))], 'none', '#000', .25, dash='1.2 .8')
for (w0, w1) in (JA, JB):
    sh1.poly([(X(w0), Y(TIP)), (X(w1), Y(TIP)), (X(w1), Y(0)), (X(w0), Y(0))], '#f6f6f6', '#000', .45)
for (w0, w1) in BAYS:
    sh1.poly([(X(w0), Y(0)), (X(w1), Y(0)), (X(w1), Y(WALL)), (X(w0), Y(WALL))], '#eee', '#000', .4)
for (mark, g, name, dia, pts, desc) in bars:
    c = COL[mark]
    if mark in ('M1', 'E1', 'MC'): sh1.line(X(pts[0][2]), Y(pts[0][0]), X(pts[0][2]), Y(pts[-1][0]), bw(dia, s) * .9, c)
    elif mark == 'D1': sh1.line(X(pts[0][2]), Y(pts[0][0]), X(pts[1][2]), Y(pts[1][0]), bw(dia, s), c)
    elif mark in ('BL', 'BD'): sh1.line(X(pts[0][2]), Y(pts[0][0]), X(pts[1][2]), Y(pts[1][0]), bw(dia, s), c)
    elif mark == 'BS': sh1.line(X(pts[0][2]), Y(34), X(pts[0][2]), Y(169.2), .3, c)
    elif mark == 'V1': sh1.circ(X(pts[0][2]), Y(100), .55, c)
sh1.dimh(X(0), X(LEN), Y(TIP) - 14, '7217 (P04 centre to P10 centre)')
sh1.dimh(X(0), X(D.W_P08), Y(TIP) - 8, '3817'); sh1.dimh(X(D.W_P08), X(LEN), Y(TIP) - 8, '3400')
sh1.text(X(D.W_P08), Y(TIP) - 1.5, '12 mm MOVEMENT JOINT', 2.4, 'middle', '#a33')
sh1.dimv(Y(TIP), Y(0), X(-225) - 3, '651.6')
sh1.leader(X(1425), Y(-300), X(1700), Y(-420) + 0, 'M1 8 mm @150 (top main)', c=COL['M1'])
sh1.leader(X(2050), Y(-475), X(2300), Y(-560), 'D1 8 mm @150 (5 rows, under M1)', c=COL['D1'])
sh1.leader(X(75), Y(-200), X(430), Y(-300), 'MC 8 mm (into pillar)', c=COL['MC'])
# enlarged plan at P04 end, 1:5
s = .1
X2 = lambda w: 28 + (w + 260) * s
Y2 = lambda u: 134 + (u - TIP) * s
W0, W1 = -260, 2400
sh1.text(28, 116, 'ENLARGED PLAN AT P04 END (1:10)', 3, bold=True)
sh1.poly([(X2(-225), Y2(0)), (X2(225), Y2(0)), (X2(225), Y2(COL_U)), (X2(-225), Y2(COL_U))], 'url(#h)', '#000', .5)
sh1.text(X2(0), Y2(COL_U) + 5, 'P04', 3, 'middle', bold=True)
sh1.poly([(X2(0), Y2(TIP)), (X2(W1), Y2(TIP)), (X2(W1), Y2(0)), (X2(0), Y2(0))], '#f6f6f6', '#000', .6)
sh1.poly([(X2(225), Y2(0)), (X2(W1), Y2(0)), (X2(W1), Y2(WALL)), (X2(225), Y2(WALL))], '#eee', '#000', .5)
for (mark, g, name, dia, pts, desc) in bars:
    c = COL[mark]; w = pts[0][2]
    if mark in ('M1', 'E1', 'MC') and -50 <= w <= W1: sh2 = sh1.line(X2(w), Y2(pts[0][0]), X2(w), Y2(pts[-1][0]), bw(dia, s) * .8, c)
    elif mark == 'D1' and pts[0][2] < W1: sh1.line(X2(pts[0][2]), Y2(pts[0][0]), X2(min(pts[1][2], W1)), Y2(pts[0][0]), bw(dia, s), c)
    elif mark == 'BL' and pts[0][2] < W1: sh1.line(X2(pts[0][2]), Y2(pts[0][0]), X2(W1), Y2(pts[0][0]), bw(dia, s), c)
    elif mark == 'BD' and abs(pts[0][2] - 75) < 1: sh1.line(X2(pts[0][2]), Y2(pts[0][0]), X2(min(pts[1][2], W1)), Y2(pts[0][0]), bw(dia, s), c)
    elif mark == 'BS' and w < W1: sh1.line(X2(w), Y2(34), X2(w), Y2(169.2), .6, c)
    elif mark == 'V1' and w < W1: sh1.circ(X2(w), Y2(100), 1.0, c)
sh1.dimh(X2(75), X2(225), Y2(TIP) - 4, '150'); sh1.dimh(X2(225), X2(375), Y2(TIP) - 4, '150'); sh1.dimh(X2(375), X2(525), Y2(TIP) - 4, '150')
sh1.dimh(X2(0), X2(75), Y2(TIP) - 9, '75 from P04 CL')
sh1.dimv(Y2(TIP), Y2(0), X2(0) - 8, '651.6'); sh1.dimv(Y2(0), Y2(WALL), X2(W1) + 8, '203.2 band')
sh1.text(X2(W1) - 2, Y2(-300), 'SLAB A', 3, 'end', bold=True)
sh1.leader(X2(1100), Y2(100), X2(1250), Y2(260), 'WALL BAND (M25) 203.2 x 150', c='#000')
sh1.leader(X2(75), Y2(88), X2(300), Y2(300), 'MC 8 mm: 150 mm epoxy into P04', c=COL['MC'])
sh1.leader(X2(450), Y2(60), X2(560), Y2(330), 'BD 10 mm dowels: 150 in pillar + 400 lap', c=COL['BD'])
legend(sh1, 320, 112, list(COL))
sh1.text(320, 160, 'D1 rows at u = -616.6 / -475 / -325 / -175 / -25', 2.2)
sh1.text(320, 164, '(measured from the wall block face)', 2.2)

# ---------------------------------------------------------------- SHEET 2: sections A-A and B-B (1:5)
sh2 = Sheet(2, 'SECTION A-A (THROUGH A WALL BAY) AND SECTION B-B (THROUGH PILLAR ZONE)', '1:5')
s = .2


def mk(ox, oy):
    return (lambda u: ox + (u - TIP) * s), (lambda v: oy - v * s)


# A-A at w = 1500
Xa, Ya = mk(18, 160)
conc_section(sh2, Xa, Ya, s)
for (mark, g, name, dia, pts, desc) in bars:
    c = COL[mark]
    if mark == 'M1' and abs(pts[0][2] - 1575) < 1: sh2.poly([(Xa(p[0]), Ya(p[1])) for p in pts], 'none', c, bw(8, s), close=False)
    if mark == 'BS' and abs(pts[0][2] - 1500) < 1: sh2.poly([(Xa(p[0]), Ya(p[1])) for p in pts[:4]], 'none', c, bw(8, s))
    if mark == 'V1' and abs(pts[0][2] - 1520) < 1: sh2.line(Xa(100), Ya(pts[0][1]), Xa(100), Ya(pts[1][1]), bw(10, s), c)
for (u, v) in D.BL_UV: sh2.circ(Xa(u), Ya(v), 8 * s, COL['BL'])
draw_rows_dots(sh2, Xa, Ya, s)
sh2.text(18, 30, 'SECTION A-A (at w = 1500, mid bay; viewed north)', 3.2, bold=True)
sh2.dimh(Xa(TIP), Xa(0), Ya(top(0)) - 38, '651.6 from block face'); sh2.dimh(Xa(0), Xa(WALL), Ya(DPC + 150) - 38, '203.2')
sh2.dimv(Ya(soff(0)), Ya(top(0)), Xa(0) - 6, '100'); sh2.dimv(Ya(soff(TIP)), Ya(top(TIP)), Xa(TIP) - 4, '75'); sh2.dimv(Ya(DPC), Ya(DPC + 150), Xa(WALL) + 12, '150')
sh2.leader(Xa(-560), Ya(top(-560) - 34), Xa(-440), Ya(top(-560)) - 22, 'M1  8 mm @150, cover 30 top', c=COL['M1'])
sh2.leader(Xa(-475), Ya(top(-475) - 42), Xa(-470), Ya(soff(-475)) + 18, 'D1  8 mm @150 (5 rows), cover 30 below', c=COL['D1'])
sh2.leader(Xa(60), Ya(150), Xa(240), Ya(DPC + 150) - 24, 'M1 kinks up to mid band (v = 150)', c=COL['M1'])
sh2.leader(Xa(157.2), Ya(180.2), Xa(WALL + 30), Ya(DPC + 150) - 8, 'BL  4 x 16 mm', c=COL['BL'])
sh2.leader(Xa(169.2), Ya(120), Xa(WALL + 30), Ya(120) + 6, 'BS  8 mm stirrup @150', c=COL['BS'])
sh2.leader(Xa(100), Ya(-60), Xa(COL_U + 40), Ya(-110), 'V1  10 mm dowel, 150 epoxy into beam', c=COL['V1'])
sh2.text(Xa(TIP), Ya(soff(TIP)) + 8, 'Drip groove 10 x 10 at 20 from tip (on soffit)', 2.3)
# B-B at w = 3975
Xb, Yb = mk(222, 170)
conc_section(sh2, Xb, Yb, s, with_column=True, col_top=520)
for (mark, g, name, dia, pts, desc) in bars:
    if mark == 'MC' and abs(pts[0][2] - 3975) < 1: sh2.poly([(Xb(p[0]), Yb(p[1])) for p in pts], 'none', COL['MC'], bw(8, s), close=False)
for (u, v) in D.BD_UV: sh2.circ(Xb(u), Yb(v), 5 * s, COL['BD'])
draw_rows_dots(sh2, Xb, Yb, s)
sh2.text(222, 30, 'SECTION B-B (at w = 3975, P08 pillar zone; viewed north)', 3.2, bold=True)
sh2.leader(Xb(100), Yb(150), Xb(-450), Yb(330), 'MC 8 mm, 150 mm epoxy-anchored, hole 12', c=COL['MC'])
sh2.leader(Xb(143.2), Yb(180.2), Xb(-450), Yb(420), 'BD 10 mm dowels (4), in 14 holes', c=COL['BD'])
sh2.dimh(Xb(0), Xb(150), Yb(150) + 28, '150 embed', 2.4)
legend(sh2, 20, 215, ['M1', 'D1', 'BL', 'BS', 'V1']); legend(sh2, 300, 215, ['MC', 'D1', 'BD'])

# ---------------------------------------------------------------- SHEET 3: longitudinal section C-C
sh3 = Sheet(3, 'SECTION C-C - LONGITUDINAL THROUGH WALL BAND (LOOKING WEST)', '1:12')
s = 1 / 12.


def long_strip(sh, ox, oy, w0, w1, bay, title):
    Xw = lambda w: ox + (w - w0) * s
    Yv = lambda v: oy - v * s
    sh.text(ox, oy - 62, title, 3, bold=True)
    for c in COLS:
        if c + COL_W / 2 >= w0 and c - COL_W / 2 <= w1:
            a, b = max(c - COL_W / 2, w0), min(c + COL_W / 2, w1)
            sh.poly([(Xw(a), Yv(-450)), (Xw(b), Yv(-450)), (Xw(b), Yv(330)), (Xw(a), Yv(330))], 'url(#h)', '#000', .45)
    sh.poly([(Xw(w0), Yv(-450)), (Xw(w1), Yv(-450)), (Xw(w1), Yv(0)), (Xw(w0), Yv(0))], 'none', '#000', .35)
    sh.line(Xw(w0), Yv(0), Xw(w1), Yv(0), .5)
    b0, b1 = BAYS[bay]
    sh.poly([(Xw(b0), Yv(DPC)), (Xw(b1), Yv(DPC)), (Xw(b1), Yv(DPC + 150)), (Xw(b0), Yv(DPC + 150))], '#eee', '#000', .5)
    for (mark, g, name, dia, pts, desc) in bars:
        c = COL[mark]
        if mark == 'BL' and b0 < pts[0][2] < b1 + 1 and abs(pts[0][2] - (b0 + 25)) < 1: sh.line(Xw(pts[0][2]), Yv(pts[0][1]), Xw(pts[1][2]), Yv(pts[1][1]), bw(16, s), c)
        if mark == 'BD' and (b0 - 160 <= pts[0][2] <= b1 + 160) and pts[0][0] in (D.BD_UV[0][0],):
            sh.line(Xw(pts[0][2]), Yv(pts[0][1]), Xw(pts[1][2]), Yv(pts[1][1]), bw(10, s), c)
        if mark == 'BS' and b0 < pts[0][2] < b1: sh.line(Xw(pts[0][2]), Yv(110.2), Xw(pts[0][2]), Yv(192.2), .3, c)
        if mark == 'V1' and b0 < pts[0][2] < b1: sh.line(Xw(pts[0][2]), Yv(-150), Xw(pts[0][2]), Yv(200), .35, c)
        if mark in ('M1',) and b0 < pts[0][2] < b1: sh.circ(Xw(pts[0][2]), Yv(D.KINK_V), .4, c)
    for c, n in zip(COLS, CNAME):
        if w0 <= c <= w1: sh.text(Xw(c), Yv(330) - 2, n, 3, 'middle', bold=True)
    sh.dimh(Xw(b0), Xw(b1), Yv(330) + 6 if False else Yv(-450) + 12, '%.0f clear between pillar faces (band)' % (b1 - b0))
    sh.dimh(Xw(b0), Xw(b0 + 400), Yv(260), '400 lap', 2.2)
    sh.dimh(Xw(b1 - 400), Xw(b1), Yv(260), '400 lap', 2.2)
    sh.dimh(Xw(b0 - 150), Xw(b0), Yv(-300), '150 in', 2.2)
    sh.dimh(Xw(b1), Xw(b1 + 150), Yv(-300), '150 in', 2.2)
    sh.text(Xw(b0 + 40), Yv(214) - 1, 'BL 16 mm top/bottom (lines)  +  BD 10 mm dowels', 2.2, c=COL['BL'])
    return Xw, Yv


Xw, Yv = long_strip(sh3, 20, 105, -225, 4042, 0, 'BAY 1 - P04 TO P08')
Xw2, Yv2 = long_strip(sh3, 20, 215, 3592, 7442, 1, 'BAY 2 - P08 TO P10')
sh3.text(20, 238, 'BS 8 mm stirrups @150 (vertical ticks).  V1 10 mm dowels @300 (long ticks into the beam).  M1 bars seen end-on as dots at v = 150.', 2.4)
sh3.text(20, 243, 'BD and the pillar-face bars MC/E1: 150 mm epoxy-anchored into the pillar face, 400 mm lap with BL.  Beam shown as outline below slab level (existing, assumed).', 2.4)
legend(sh3, 300, 224, ['BL', 'BD', 'BS', 'V1', 'M1'])

# ---------------------------------------------------------------- SHEET 4: elevation + end view
sh4 = Sheet(4, 'ELEVATION FROM EAST (1:20) AND END VIEW FROM NORTH AT P10 (1:10)', '1:20 and 1:10')
s = .05
Xe = lambda w: 25 + (w + 225) * s
Ye = lambda v: 85 - v * s
sh4.text(25, 30, 'ELEVATION FROM EAST (steel hidden inside the slab shown dashed)', 3, bold=True)
for c, n in zip(COLS, CNAME):
    sh4.poly([(Xe(c - COL_W / 2), Ye(-450)), (Xe(c + COL_W / 2), Ye(-450)), (Xe(c + COL_W / 2), Ye(700)), (Xe(c - COL_W / 2), Ye(700))], 'url(#h)', '#000', .35)
    sh4.text(Xe(c), Ye(700) - 2, n, 2.8, 'middle', bold=True)
sh4.poly([(Xe(-225), Ye(-450)), (Xe(LEN + 225), Ye(-450)), (Xe(LEN + 225), Ye(0)), (Xe(-225), Ye(0))], 'none', '#000', .3, dash='1 .8')
for (w0, w1) in BAYS:
    sh4.poly([(Xe(w0), Ye(DPC)), (Xe(w1), Ye(DPC)), (Xe(w1), Ye(DPC + 150)), (Xe(w0), Ye(DPC + 150))], '#f4f4f4', '#000', .3, dash='1 .6')
for (w0, w1) in (JA, JB):
    sh4.poly([(Xe(w0), Ye(soff(TIP))), (Xe(w1), Ye(soff(TIP))), (Xe(w1), Ye(top(TIP))), (Xe(w0), Ye(top(TIP)))], '#e6e6e6', '#000', .5)
sh4.text(Xe(1900), Ye(top(TIP)) - 3, 'CHAJJA SLAB EDGE (75 thick)', 2.6, bold=True)
for (mark, g, name, dia, pts, desc) in bars:
    c = COL[mark]
    if mark in ('M1', 'MC', 'E1'): sh4.circ(Xe(pts[0][2]), Ye(pts[0][1]), .45, c)
    if mark == 'D1' and pts[0][0] == D.U_END: sh4.line(Xe(pts[0][2]), Ye(pts[0][1]), Xe(pts[1][2]), Ye(pts[1][1]), .35, c, '1 .6')
    if mark == 'BL' and abs(pts[0][2] - (BAYS[0][0] + 25)) < 1 or mark == 'BL' and abs(pts[0][2] - (BAYS[1][0] + 25)) < 1: sh4.line(Xe(pts[0][2]), Ye(pts[0][1]), Xe(pts[1][2]), Ye(pts[1][1]), .5, c, '1.4 .6')
sh4.dimh(Xe(0), Xe(LEN), Ye(700) - 12, '7217'); sh4.dimh(Xe(0), Xe(D.W_P08), Ye(700) - 7, '3817'); sh4.dimh(Xe(D.W_P08), Xe(LEN), Ye(700) - 7, '3400')
sh4.text(Xe(D.W_P08), Ye(top(TIP)) + 7, '12 mm joint', 2.4, 'middle', '#a33')
sh4.line(Xe(D.W_P08), Ye(top(TIP)) - 1, Xe(D.W_P08), Ye(soff(TIP)) + 1, .6, '#a33')
sh4.text(25, Ye(-450) + 9, 'Dots = ends of M1 / MC / E1 bars (25 mm in from the free edge).  Blue dashed = D1 tip bar.  Teal dashed = band bars BL behind the slab.', 2.4)
# end view from north at P10 (u horizontal, east left)
s = .1
Xn = lambda u: 48 + (u - TIP) * s
Yn = lambda v: 218 - v * s
sh4.text(25, 128, 'END VIEW FROM NORTH AT P10 (slab end at pillar centre line)', 3, bold=True)
sh4.poly([(Xn(0), Yn(-450)), (Xn(COL_U), Yn(-450)), (Xn(COL_U), Yn(700)), (Xn(0), Yn(700))], 'url(#h)', '#000', .45)
sh4.text(Xn(COL_U) + 2, Yn(700) + 5, 'P10', 3, bold=True)
sh4.poly([(Xn(TIP), Yn(soff(TIP))), (Xn(0), Yn(soff(0))), (Xn(0), Yn(top(0))), (Xn(TIP), Yn(top(TIP)))], '#eee', '#000', .5)
for (mark, g, name, dia, pts, desc) in bars:
    if mark in ('E1',) and abs(pts[0][2] - (LEN - 25)) < 1: sh4.poly([(Xn(p[0]), Yn(p[1])) for p in pts], 'none', COL['E1'], bw(8, s), close=False)
    if mark == 'MC' and abs(pts[0][2] - 7125) < 1: sh4.poly([(Xn(p[0]), Yn(p[1])) for p in pts], 'none', COL['MC'], bw(8, s), close=False, dash='1.4 .8')
for u in D.D1_U: sh4.circ(Xn(u), Yn(top(u) - 42), bw(8, s) / 2, COL['D1'])
sh4.leader(Xn(-300), Yn(top(-300) - 34), Xn(-560), Yn(top(-560)) - 22, 'E1 8 mm end trimmer, 150 epoxy into P10', c=COL['E1'])
sh4.leader(Xn(100), Yn(150), Xn(260), Yn(330), 'MC 8 mm, 150 into pillar (dashed: behind)', c=COL['MC'])
sh4.leader(Xn(-475), Yn(top(-475) - 42), Xn(-470), Yn(soff(-475)) + 16, 'D1 8 mm rows seen end-on', c=COL['D1'])
sh4.dimh(Xn(TIP), Xn(0), Yn(top(0)) - 34, '651.6')
legend(sh4, 270, 140, ['M1', 'MC', 'D1', 'E1', 'BL'])

# ---------------------------------------------------------------- SHEET 5: anchorage details
sh5 = Sheet(5, 'ANCHORAGE DETAILS AT P08: SECTION THROUGH PILLAR FACE (1:8) AND PLAN OF MOVEMENT JOINT (1:8)', '1:8')
s = .125
Xa5 = lambda w: 18 + (w - 3150) * s
Ya5 = lambda v: 110 - v * s
sh5.text(18, 30, 'DETAIL 1 - SECTION AT P08 (looking west), band and dowels', 3.2, bold=True)
sh5.poly([(Xa5(3592), Ya5(-450)), (Xa5(4042), Ya5(-450)), (Xa5(4042), Ya5(330)), (Xa5(3592), Ya5(330))], 'url(#h)', '#000', .5)
sh5.text(Xa5(3817), Ya5(330) + 5, 'P08 PILLAR (450 wide)', 2.8, 'middle', bold=True)
sh5.poly([(Xa5(3150), Ya5(-450)), (Xa5(4300), Ya5(-450)), (Xa5(4300), Ya5(0)), (Xa5(3150), Ya5(0))], 'none', '#000', .4)
for (w0, w1) in BAYS:
    a, b = max(w0, 3150), min(w1, 4300)
    if b > a: sh5.poly([(Xa5(a), Ya5(DPC)), (Xa5(b), Ya5(DPC)), (Xa5(b), Ya5(DPC + 150)), (Xa5(a), Ya5(DPC + 150))], '#eee', '#000', .5)
for (mark, g, name, dia, pts, desc) in bars:
    c = COL[mark]
    if mark == 'BL' and (3150 < pts[1][2] < 3700 or 3900 < pts[0][2] < 4300) and pts[0][0] == 46:
        a, b = max(pts[0][2], 3150), min(pts[1][2], 4300)
        sh5.line(Xa5(a), Ya5(pts[0][1]), Xa5(b), Ya5(pts[0][1]), bw(16, s), c)
    if mark == 'BD' and pts[0][0] == 60 and (3150 < min(pts[0][2], pts[1][2]) < 4300) and (3592 - 160 < pts[0][2] < 4042 + 160):
        a, b = max(min(pts[0][2], pts[1][2]), 3150), min(max(pts[0][2], pts[1][2]), 4300)
        sh5.line(Xa5(a), Ya5(pts[0][1]), Xa5(b), Ya5(pts[0][1]), bw(10, s), c)
    if mark == 'BS' and (3150 < pts[0][2] < 3592 or 4042 < pts[0][2] < 4300): sh5.line(Xa5(pts[0][2]), Ya5(110.2), Xa5(pts[0][2]), Ya5(192.2), bw(8, s), c)
    if mark == 'V1' and (3150 < pts[0][2] < 3592 or 4042 < pts[0][2] < 4300): sh5.line(Xa5(pts[0][2]), Ya5(-150), Xa5(pts[0][2]), Ya5(200), bw(10, s), c)
sh5.dimh(Xa5(3592), Xa5(3742), Ya5(-450) + 8, '150 epoxy embed (in pillar)')
sh5.dimh(Xa5(3592 - 400), Xa5(3592), Ya5(330) - 8, '400 = lap with BL (40 x 10)'); sh5.dimh(Xa5(4042), Xa5(4042 + 400), Ya5(330) - 8, '400 lap')
sh5.dimv(Ya5(122.2), Ya5(180.2), Xa5(3150) + 6, '58')
sh5.leader(Xa5(3300), Ya5(180.2), Xa5(3200), Ya5(300), 'BL 16 mm (top)', c=COL['BL'])
sh5.leader(Xa5(3300), Ya5(122.2), Xa5(3200), Ya5(30), 'BL 16 mm (bottom)', c=COL['BL'])
sh5.leader(Xa5(3680), Ya5(180.2), Xa5(3640), Ya5(250), 'BD 10 mm, hole 14, edge dist. 60', c=COL['BD'])
sh5.leader(Xa5(3480), Ya5(-100), Xa5(3300), Ya5(-250), 'V1 10 mm, 150 into beam (hole 14)', c=COL['V1'])
sh5.text(18, 240, 'Drill by rotary hammer, clean (blow-brush-blow x2), inject epoxy from the bottom, twist the bar in. Scan the pillar for bars first; move a hole up to 25 mm rather than cut a bar.', 2.3)
sh5.text(18, 245, 'Minimum: edge distance 60 (6 d), spacing of dowels 58 (5.8 d). Check against the adhesive product data and pull-test 3 anchors on site.', 2.3)
# joint plan detail
Xj = lambda w: 236 + (w - 3317) * s
Yj = lambda u: 58 + (u - TIP) * s
sh5.text(236, 30, 'DETAIL 2 - PLAN AT P08: 12 mm MOVEMENT JOINT', 3.2, bold=True)
sh5.poly([(Xj(3592), Yj(0)), (Xj(4042), Yj(0)), (Xj(4042), Yj(COL_U)), (Xj(3592), Yj(COL_U))], 'url(#h)', '#000', .5)
sh5.text(Xj(3817), Yj(COL_U) + 5, 'P08', 3, 'middle', bold=True)
for (w0, w1) in (JA, JB):
    a, b = max(w0, 3317), min(w1, 4317)
    sh5.poly([(Xj(a), Yj(TIP)), (Xj(b), Yj(TIP)), (Xj(b), Yj(0)), (Xj(a), Yj(0))], '#f6f6f6', '#000', .55)
sh5.poly([(Xj(3811), Yj(TIP)), (Xj(3823), Yj(TIP)), (Xj(3823), Yj(0)), (Xj(3811), Yj(0))], '#f48c06', '#000', .3)
for (mark, g, name, dia, pts, desc) in bars:
    c = COL[mark]; w = pts[0][2]
    if mark in ('M1', 'MC', 'E1') and 3317 < w < 4317: sh5.line(Xj(w), Yj(pts[0][0]), Xj(w), Yj(pts[-1][0]), bw(8, s), c)
    elif mark == 'D1':
        a, b = max(pts[0][2], 3317), min(pts[1][2], 4317)
        if b > a: sh5.line(Xj(a), Yj(pts[0][0]), Xj(b), Yj(pts[0][0]), bw(8, s), c)
    elif mark == 'BD' and abs(pts[0][0] - 60) < 1:
        a, b = max(min(pts[0][2], pts[1][2]), 3317), min(max(pts[0][2], pts[1][2]), 4317)
        if b > a: sh5.line(Xj(a), Yj(60), Xj(b), Yj(60), bw(10, s), c)
sh5.dimh(Xj(3811), Xj(3823), Yj(TIP) - 8, '12'); sh5.dimh(Xj(3786 - 0), Xj(3811), Yj(TIP) - 14, '25', 2.2); sh5.dimh(Xj(3823), Xj(3848), Yj(TIP) - 14, '25', 2.2)
sh5.leader(Xj(3817), Yj(-100), Xj(4330), Yj(-560), 'Joint: filler board', c='#a33')
sh5.text(Xj(4330) + 1, Yj(-560) + 4.5, '+ 12 x 12 sealant', 2.4, c='#a33')
sh5.leader(Xj(3675), Yj(-200), Xj(4330), Yj(-420), 'MC 8 mm into P08 (A)', c=COL['MC'])
sh5.leader(Xj(3975), Yj(-250), Xj(4330), Yj(-300), 'MC 8 mm into P08 (B)', c=COL['MC'])
sh5.leader(Xj(3786), Yj(-540), Xj(4330), Yj(-180), 'E1 8 mm, 25 from joint', c=COL['E1'])
sh5.dimv(Yj(TIP), Yj(0), Xj(3317) - 3, '651.6')

# ---------------------------------------------------------------- SHEET 6: bar shapes, schedule, notes
sh6 = Sheet(6, 'BAR SHAPES, BAR BENDING SCHEDULE AND GENERAL NOTES', 'as noted')
sh6.text(18, 22, 'BAR SHAPES (cut lengths in mm; M1, BS, V1 at 1:5; long straight bars drawn short, not to scale)', 3.2, bold=True)
s = .2
# M1 profile
m1 = next(b for b in bars if b[0] == 'M1')
pts = m1[4]
ox, oy = 20, 54
sh6.poly([(ox + (p[0] - TIP) * s, oy - (p[1] - 100) * s * 2) for p in pts], 'none', COL['M1'], 1.0, close=False)
sh6.text(ox, oy - 12, 'M1 / E1 / MC   8 mm Fe500D   (M1 810; E1 and MC 787)', 2.6, bold=True)
sh6.text(ox, oy + 8, 'tip 25 in; follows the top surface (about 1:18) to the wall face, kinks up 8 mm over 45 mm to v = 150, runs 128 more into the band (E1 and MC: 105 more, into the pillar).', 2.3)
sh6.text(ox, oy + 12, '(vertical scale x2 for the kink)', 2.1, c='#666')
# stirrup
sh6.text(230, 42, 'BS stirrup 8 mm  (cut 594)', 2.6, bold=True)
sh6.poly([(232, 48), (232 + 135.2 * s, 48), (232 + 135.2 * s, 48 + 82 * s), (232, 48 + 82 * s)], 'none', COL['BS'], 1.0)
sh6.text(232 + 135.2 * s / 2, 48 - 1.5, '135.2', 2.2, 'middle'); sh6.text(232 - 1.5, 48 + 82 * s / 2, '82', 2.2, 'end')
sh6.text(262, 52, 'centre-line size; hooks 80 at 135 deg', 2.1); sh6.text(262, 56, 'outer size 143.2 x 90, cover 30', 2.1)
# V1/BD
sh6.line(310, 38, 310, 38 + 350 * s, 1.0, COL['V1']); sh6.text(314, 52, 'V1 10 mm  350 (straight)', 2.4, c=COL['V1'])
sh6.line(310, 100 - 40, 310 + 0, 100 - 40, .1)
sh6.line(310, 112, 340, 112, 1.0, COL['BD']); sh6.text(312, 108, 'BD 10 mm  550 straight (150 in + 400 lap)', 2.4, c=COL['BD'])
sh6.line(310, 122, 340, 122, 1.0, COL['BL']); sh6.text(312, 126, 'BL 16 mm  3317 (bay 1) / 2900 (bay 2), straight', 2.4, c=COL['BL'])
sh6.line(310, 134, 340, 134, 1.0, COL['D1']); sh6.text(312, 138, 'D1 8 mm  3761 (slab A) / 3344 (slab B), straight', 2.4, c=COL['D1'])
# schedule table
y0 = 150
sh6.text(18, y0 - 3, 'BAR BENDING SCHEDULE (all Fe500D TMT)', 3.2, bold=True)
cols = [('Mark', 18), ('Description', 36), ('Dia', 112), ('No.', 128), ('Cut mm', 144), ('Total m', 164), ('kg', 184), ('Shape', 196)]
for t, x in cols: sh6.text(x, y0 + 2, t, 2.5, bold=True)
sh6.line(18, y0 + 3.5, 330, y0 + 3.5, .3)
for i, r in enumerate(D.rows):
    y = y0 + 8 + i * 4.6
    for (t, x), val in zip(cols, [r['mark'], r['what'], r['dia'], r['n'], r['cut'], r['total_m'], r['kg'], r['shape']]): sh6.text(x, y, str(val), 2.4)
y = y0 + 8 + len(D.rows) * 4.6
sh6.line(18, y - 3.2, 330, y - 3.2, .3)
sh6.text(36, y + .6, 'TOTAL', 2.5, bold=True); sh6.text(184, y + .6, '%s kg' % D.total_kg, 2.5, bold=True)
# notes
notes = ['GENERAL NOTES',
         '1. Concrete M25, 10 mm max aggregate, slump 100 +/- 20. Steel Fe500D TMT (IS 1786). Only 8, 10 and 16 mm bars.',
         '2. Cover: top 30 (governs), soffit 30 min to D1, band 30. Blocks/chairs under D1: about 36 mm outer row, 47 mm inner row.',
         '3. Slab and wall band cast together in one pour. Movement joint 12 mm at P08 centre line: filler board + sealant.',
         '4. All dowels (MC, E1, BD, V1) epoxy-anchored 150 mm into existing concrete after scanning for existing bars; pull-test 3.',
         '5. Lap of BL 16 with BD 10 = 400 (40 x 10). Stirrups 135 deg hooks. Tie every crossing.',
         '6. Props for at least 14 days and until cube strength is 70 %. Wet-cure 14 days.',
         '7. Existing beam 230 x 450, slab 150 and pillars 230 x 450 are ASSUMED: confirm from structural drawings.',
         '8. Chajja: 7217 long, 651.6 from block face, 100 thick at wall -> 75 at tip, soffit 1:50 (underside +3.9462 m at wall).']
for i, t in enumerate(notes): sh6.text(18, 218 + i * 5.2, t, 2.6, bold=(i == 0))

sheets = [sh1, sh2, sh3, sh4, sh5, sh6]
html = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>R52 Chajja - print sheets</title><style>',
        '@page{size:A3 landscape;margin:0}html,body{margin:0;background:#888}.sheet{width:420mm;height:297mm;margin:6mm auto;background:#fff;page-break-after:always;break-after:page;box-shadow:0 0 4px #0008}',
        '.sheet svg{display:block}@media print{html,body{background:#fff}.sheet{margin:0;box-shadow:none}.bar{display:none}}',
        '.bar{position:sticky;top:0;background:#222;color:#fff;padding:6px 12px;font:13px sans-serif;z-index:5}.bar button{margin-left:10px;padding:3px 10px}',
        '</style></head><body><div class="bar">R52 chajja - 6 A3 sheets. Print: landscape, A3, margins none, scale 100 %, background graphics on.<button onclick="window.print()">Print</button></div>']
for sh in sheets: html.append('<div class="sheet">%s</div>' % sh.svg())
html.append('</body></html>')
(OUT / 'Chajja-Print-Sheets.html').write_text(''.join(html))
print('sheets', len(sheets))

# ---- per-sheet images for the engineer (SVG + PNG via rsvg-convert when available) ----
import re, shutil, subprocess
IMG = OUT / 'images'
IMG.mkdir(exist_ok=True)
SLUGS = ['plan', 'sections-A-A-and-B-B', 'long-section-C-C', 'east-elevation-and-end-view', 'anchorage-and-joint-details', 'bar-shapes-and-schedule']
made = []
for sh, slug in zip(sheets, SLUGS):
    svg_path = IMG / ('chajja-sheet-%d-%s.svg' % (sh.no, slug))
    svg_path.write_text(sh.svg())
    if shutil.which('rsvg-convert'):
        png = svg_path.with_suffix('.png')
        subprocess.run(['rsvg-convert', '--dpi-x', '200', '--dpi-y', '200', '-b', 'white', '-o', str(png), str(svg_path)], check=True)
        made.append(png.name)
print('images', len(made))

# ---- combined vector PDF (one A3 landscape page per sheet) ----
if shutil.which('rsvg-convert'):
    svgs = [str(IMG / ('chajja-sheet-%d-%s.svg' % (sh.no, slug))) for sh, slug in zip(sheets, SLUGS)]
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-b', 'white', '-o', str(OUT / 'Chajja-Reinforcement-Drawings.pdf')] + svgs, check=True)
    print('pdf', OUT / 'Chajja-Reinforcement-Drawings.pdf')
