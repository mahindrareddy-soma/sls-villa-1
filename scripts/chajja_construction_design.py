"""Mason-ready construction model of the R52 east chajja (P04-P08-P10).

Standalone: reads nothing from the villa model except the agreed geometry (copied as constants below)
and writes output/chajja-construction-design/ (HTML viewer, JSON data, validation JSON).
Coordinates (mm): u = outward/east from the first-floor east wall block face, v = up from first-floor slab top (+3.870 m),
w = north from the P04 centreline. Scene mapping: x=u, y=v, z=-w.
All reinforcement sizes/anchorages are a DETAILING PROPOSAL on assumed existing structure; engineer verification required.
"""
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/chajja-construction-design'

# ---- agreed geometry (R52, unchanged) -------------------------------------------------------------------------
LEN = 7217.0            # P04 centre -> P10 centre
W_P08 = 3817.0          # P08 centre
TIP = -651.6            # free edge (600 mm from finish line + 51.6 mm finish zone)
WALL = 203.2            # first-floor east masonry thickness (u 0..203.2)
DPC = 76.2              # 3 in DPC on slab/beam top
THK = 75.0              # at the free edge (tip)
THK_ROOT = 100.0        # at the wall face: owner-approved taper 2 Dec 2026 (soffit unchanged, top raised)
FALL = 0.02             # 1:50 outward
COL_U, COL_W = 230.0, 450.0
JOINT = 12.0
FY, FCK = 500.0, 25.0   # Fe500D, M25
COVER = 30.0


def thk(u): return THK_ROOT if u >= 0 else THK + (THK_ROOT - THK) * (u - TIP) / (-TIP)
def soff(u): return DPC + FALL * min(u, 0.0)                 # soffit: on the DPC at the wall, 1:50 outward (unchanged)
def top(u): return soff(u) + thk(u)                          # top: 100 at wall to 75 at tip


# ---- reinforcement layout ---------------------------------------------------------------------------------------
JA = (0.0, W_P08 - JOINT / 2)                   # slab A
JB = (W_P08 + JOINT / 2, LEN)                   # slab B
COLS = [0.0, W_P08, LEN]                        # column centrelines (w)
BAYS = [(COL_W / 2, W_P08 - COL_W / 2), (W_P08 + COL_W / 2, LEN - COL_W / 2)]   # band bays between column faces
U_END = TIP + 25.0                              # bars stop 25 mm from the free edge
U_IN = 173.0                                    # main bars stop 30 mm from back of band

# main bars M1 / MC at 150 c/c
def in_col_zone(w):
    return any(abs(w - c) <= COL_W / 2 - 40 for c in COLS)

m_pos = [75.0 + 150 * i for i in range(25) if 75.0 + 150 * i <= JA[1] - 75] + \
        [3975.0 + 150 * i for i in range(22)]
M1_W = [w for w in m_pos if not in_col_zone(w)]
MC_W = [w for w in m_pos if in_col_zone(w)]
D1_U = [TIP + 35.0, -475.0, -325.0, -175.0, -25.0]            # distribution rows (8 mm)
E1_W = [JA[0] + 25, JA[1] - 25, JB[0] + 25, JB[1] - 25]  # end trimmers (8 mm)
BS_W = [[300.0 + 150 * j for j in range(22)], [4200.0 + 150 * j for j in range(19)]]   # stirrups per bay
V1_W = [[320.0 + 300 * k for k in range(11)], [4220.0 + 300 * k for k in range(10)]]  # vertical dowels per bay
KINK_V = 150.0          # main bars rise to here inside the band, between the 16 mm bottom and top band bars
BL_UV = [(46.0, 122.2), (157.2, 122.2), (46.0, 180.2), (157.2, 180.2)]     # 16 mm band bars
BD_UV = [(60.0, 122.2), (143.2, 122.2), (60.0, 180.2), (143.2, 180.2)]     # 10 mm column dowels, 14 mm inboard of BL
EMB = 150.0             # post-installed embedment (column / beam)
LAP = 400.0             # 40 d lap of the smaller (10 mm) bar


def bar_len(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


bars = []   # (mark, group, name, diameter, points[[u,v,w]...], description)

for w in M1_W:
    pts = [[U_END, top(U_END) - 34, w], [0, top(0) - 34, w], [45, KINK_V, w], [U_IN, KINK_V, w]]
    bars.append(('M1', 'm1', 'M1 main top bar 8 mm @150', 8, pts, 'Fe500D 8 mm top main bar, 30 mm cover, runs 173 mm into the wall band; kinks up to mid-depth of the band between the 16 mm bottom and top band bars.'))
for w in MC_W:
    pts = [[U_END, top(U_END) - 34, w], [0, top(0) - 34, w], [45, KINK_V, w], [EMB, KINK_V, w]]
    bars.append(('MC', 'mc', 'MC column-anchored main bar 8 mm', 8, pts, 'Fe500D 8 mm, same as M1 but where the slab meets a column: 150 mm epoxy-anchored into the column face (hole 12 mm).'))
for slab, (w0, w1) in (('A', JA), ('B', JB)):
    for u in D1_U:
        bars.append(('D1', 'd1', 'D1 distribution bar 8 mm @150', 8, [[u, top(u) - 42, w0 + 25], [u, top(u) - 42, w1 - 25]], 'Fe500D 8 mm, under main bars, slab %s; lap not needed (single length).' % slab))
for w in E1_W:
    assert in_col_zone(w)   # every slab end / joint edge sits in front of a pillar
    pts = [[U_END, top(U_END) - 34, w], [0, top(0) - 34, w], [45, KINK_V, w], [EMB, KINK_V, w]]
    bars.append(('E1', 'e1', 'E1 end/joint trimmer 8 mm', 8, pts, 'Fe500D 8 mm trimmer 25 mm from each slab end/movement joint; these ends sit in front of P04/P08/P10, so 150 mm epoxy-anchored into the pillar (hole 12 mm).'))
for b, (w0, w1) in enumerate(BAYS):
    for (u, v) in BL_UV:
        bars.append(('BL', 'bl', 'BL band longitudinal 16 mm', 16, [[u, v, w0 + 25], [u, v, w1 - 25]], 'Fe500D 16 mm, 4 per bay, lapped 400 mm with the 10 mm column dowels BD (lap of the smaller bar).'))
    for w in BS_W[b]:
        pts = [[34, 110.2, w], [169.2, 110.2, w], [169.2, 192.2, w], [34, 192.2, w], [34, 110.2, w]]
        bars.append(('BS', 'bs', 'BS stirrup 8 mm @150', 8, pts, 'Fe500D 8 mm closed stirrup 143.2 x 90 mm (outer), 135 deg hooks 80 mm.'))
    for w in V1_W[b]:
        bars.append(('V1', 'v1', 'V1 beam dowel 10 mm @300', 10, [[100, -EMB, w], [100, 200, w]], 'Fe500D 10 mm straight dowel, 150 mm epoxy-anchored into the existing edge beam top (hole 14 mm), through the DPC, 124 mm into the band.'))
FACES = [(COL_W / 2, +1), (W_P08 - COL_W / 2, -1), (W_P08 + COL_W / 2, +1), (LEN - COL_W / 2, -1)]
for (wf, d) in FACES:
    for (u, v) in BD_UV:
        bars.append(('BD', 'bd', 'BD column dowel 10 mm', 10, [[u, v, wf - d * EMB], [u, v, wf + d * LAP]], 'Fe500D 10 mm, 150 mm epoxy-anchored into column face (hole 14 mm), 400 mm lap with BL.'))


def kg(dia, length_mm): return dia * dia / 162.0 * length_mm / 1000.0


# bar schedule
sched = {}
for (mark, g, name, dia, pts, desc) in bars:
    L = bar_len(pts)
    if mark == 'BS':
        L = 2 * (135.2 + 82.0) + 2 * 80.0
    s = sched.setdefault((mark, round(L)), dict(mark=mark, dia=dia, n=0, L=round(L), name=name, desc=desc))
    s['n'] += 1
SHAPES = dict(M1='Straight, kinked up at the wall face', MC='Straight, kinked up at the wall face', D1='Straight', E1='Straight, kinked up at the wall face',
              BL='Straight', BS='Closed rectangle 143 x 90 outer, 135 deg hooks', V1='Straight vertical', BD='Straight')
rows = []
for s in sorted(sched.values(), key=lambda r: ('M1 MC D1 E1 BL BS V1 BD'.split().index(r['mark']), r['L'])):
    tl = s['n'] * s['L'] / 1000.0
    rows.append(dict(mark=s['mark'], what=s['name'], dia=s['dia'], grade='Fe500D', shape=SHAPES[s['mark']], n=s['n'], cut=s['L'], total_m=round(tl, 2), kg=round(kg(s['dia'], s['n'] * s['L']), 1)))
total_kg = round(sum(r['kg'] for r in rows), 1)

# ---- design basis (computed) ---------------------------------------------------------------------------------------
L_c = -TIP / 1000.0
dead = THK_ROOT / 1000 * 25 + 0.15   # conservative: root thickness over the whole projection
live = 0.75
wu = 1.5 * (dead + live)
tipP = 0.5
Mu = wu * L_c ** 2 / 2 + 1.5 * tipP * L_c
Vu = wu * L_c + 1.5 * tipP
d_eff = THK_ROOT - COVER - 8 / 2   # main 8 mm top layer; 8 mm distribution beneath it
Ast_prov = math.pi / 4 * 64 * 1000 / 150
Ast_min = 0.0012 * 1000 * THK_ROOT
Mcap = 0.87 * FY * Ast_prov * d_eff * (1 - Ast_prov * FY / (1000 * d_eff * FCK)) / 1e6
# required steel by solving the quadratic
Ast_req = None
for A in range(10, 400):
    if 0.87 * FY * A * d_eff * (1 - A * FY / (1000 * d_eff * FCK)) / 1e6 >= Mu: Ast_req = A; break
tau_v = Vu * 1000 / (1000 * d_eff)
service = dead + live
E = 5000 * math.sqrt(FCK)
I = 1000 * THK ** 3 / 12   # tip thickness: conservative
delta = (service * 1e-3 * 1000) * (-TIP) ** 4 / (8 * E * I)      # per m width, uncracked, mm
delta_long = delta * 3 * 3
fs = 0.58 * FY * min(1.0, max(Ast_req, Ast_min) / Ast_prov)
mf = min(2.0, 1 / (0.225 + 0.00322 * fs - 0.625 * math.log10(1)))
sigma_s = (Mu * 1e6 / (0.9 * d_eff)) / Ast_prov                    # design stress in bars (N/mm2)
tau_bd = 1.4 * 1.6
ld_need = 8 * sigma_s / (4 * tau_bd)
ld_full = 8 * 0.87 * FY / (4 * tau_bd)
M_service = (dead + live) * L_c ** 2 / 2 + tipP * L_c
T_uplift = 1.5 * M_service / 0.18                                   # kN/m at 180 mm lever arm (band)
T_per_V1 = T_uplift * 0.3
bond_ep = 7.0                                                        # MPa, typical characteristic cracked-concrete epoxy value (to be replaced by product ETA)
cap_V1 = math.pi * 10 * EMB * bond_ep / 1000
T_per_MC = 1.5 * M_service / 0.037 * 0.15
cap_MC = math.pi * 8 * EMB * bond_ep / 1000
LD = (8 * sigma_s) / (4 * tau_bd)
basis = [
    ('Concrete / steel', 'M25 (design mix, 10 mm max aggregate); Fe500D TMT (IS 1786)', 'Moderate exposure (IS 456 Table 16/5): cover 30 mm, M25 minimum.'),
    ('Geometry', 'Projection 651.6 mm from block face (600 from finish line); 100 mm thick at the wall tapering to 75 mm at the tip; soffit 1:50 outward on the DPC (unchanged), top falls about 1:18', 'Root thickened 75 -> 100 mm with owner approval (2 Dec 2026); length, projection and underside level unchanged.'),
    ('Loads (service)', 'Self weight %.2f + finish/waterproofing 0.15 + live 0.75 = %.2f kN/m2; tip line load 0.5 kN/m' % (THK_ROOT / 1000 * 25, service), 'Inaccessible roof live load assumed (IS 875-2). No planters, no people.'),
    ('Design moment at wall face', 'Mu = %.2f kNm/m; Vu = %.2f kN/m' % (Mu, Vu), '1.5 x (DL + LL) + 1.5 x tip load.'),
    ('Effective depth', 'd = %.0f mm at the wall (100 - 30 cover - 4)' % d_eff, 'Main bar is the top layer; 8 mm distribution bars lie beneath it. Covers: 30 mm top and at least 30 mm to the soffit at every distribution row (first row 35 mm in from the tip).'),
    ('Main steel', 'Required about %d mm2/m (minimum 0.12%% = %.0f); provided 8 mm @150 = %.0f mm2/m' % (Ast_req, Ast_min, Ast_prov), 'Moment capacity %.1f kNm/m vs demand %.2f: OK (min-steel / robustness governs).' % (Mcap, Mu)),
    ('Shear', 'tau_v = %.2f MPa vs tau_c about 0.3-0.4 MPa for this steel ratio' % tau_v, 'OK for slab without shear steel.'),
    ('Deflection - direct', 'Uncracked %.2f mm; x9 for cracking + creep = %.2f mm (limit L/250 = %.1f mm)' % (delta, delta_long, -TIP / 250), 'OK.'),
    ('Deflection - span/depth rule', 'Cantilever limit 7 x mf(about 2.0) = 14 vs actual L/d = %.1f' % (-TIP / d_eff), 'OK with the 100 mm root (it was 15.9 at 75 mm uniform).'),
    ('Development at wall', 'Needed %.0f mm at design stress (%.0f MPa), %.0f mm at full yield; provided 173 mm straight' % (ld_need, sigma_s, ld_full), 'Adequate for design stress; hold-down comes from the band + dowels, not wall weight above (sill zones only 0.9 m high).'),
    ('Uplift / overturning', 'Factored root tension %.1f kN/m -> %.1f kN per V1 dowel (10 mm @300); epoxy capacity about %.0f kN (150 mm, %.0f MPa bond)' % (T_uplift, T_per_V1, cap_V1, bond_ep), 'Bond value is generic; use the adhesive manufacturer data/approval for the actual product.'),
    ('Column-anchored bars', '%.1f kN per MC bar vs epoxy capacity about %.0f kN (150 mm embed)' % (T_per_MC, cap_MC), 'Scan reinforcement before drilling; pull-out test on site.'),
    ('Wind uplift', 'Not calculated here', 'An open 650 mm chajja can see net upward wind pressure comparable to its self weight (about 2 kN/m2). Engineer to check IS 875-3 and the reverse-moment case; the 8 mm distribution layer and trimmers give only nominal resistance.'),
]

# material takeoff
slab_len = (JA[1] - JA[0]) + (JB[1] - JB[0])
vol_slab = -TIP * (THK + THK_ROOT) / 2 * slab_len / 1e9
vol_band = sum((b1 - b0) * 150 * WALL / 1e9 for b0, b1 in BAYS)
holes = [(('MC', 8, EMB), len(MC_W)), (('E1', 8, EMB), len(E1_W)), (('BD', 10, EMB), 16), (('V1', 10, EMB), sum(len(x) for x in V1_W))]
epoxy_cm3 = sum(n * math.pi / 4 * ((dia + 4) ** 2 - dia ** 2) * d / 1000 for (m, dia, d), n in holes)
n_holes = sum(n for _, n in holes)
CB_W = [300.0 + 600 * k for k in range(7) if 300.0 + 600 * k < JA[1] - 100] + [JB[0] + 300 + 600 * k for k in range(6) if JB[0] + 300 + 600 * k < JB[1] - 100]
takeoff = [
    ('Concrete M25 (net)', '%.2f m3 slab + %.2f m3 band = %.2f m3' % (vol_slab, vol_band, vol_slab + vol_band), 'Order about %.2f m3 with 10%% wastage; pour slab and band in one go.' % ((vol_slab + vol_band) * 1.1)),
    ('Reinforcement Fe500D', '%.1f kg net' % total_kg, 'Order about %.0f kg (5%% wastage). Only 8, 10 and 16 mm bars used.' % (total_kg * 1.05)),
    ('Post-installed anchors', '%d holes (14 mm x 150 deep: %d; 12 mm x 150 deep: %d)' % (n_holes, 16 + sum(len(x) for x in V1_W), len(MC_W) + len(E1_W)), 'Epoxy about %.0f cm3 net; buy 3 x 300 ml cartridges (waste/priming). Proof-test 3 anchors.' % epoxy_cm3),
    ('Cover blocks / bar chairs', '%d no. (two rows, about 600 c/c): %.0f mm high at the outer row, %.0f mm at the inner row' % (2 * len(CB_W), top(-475) - 46 - soff(-475), top(-175) - 46 - soff(-175)), 'Height grows toward the wall because the slab thickens; they set M1 at 30 mm top cover. Cement-sand 1:2 blocks or steel bar chairs.'),
    ('Movement joint', '12 mm at P08 centreline, full depth of slab', 'Closed-cell filler board, then polysulphide/PU sealant 12 x 12 mm.'),
    ('Formwork', 'Soffit ply 12 mm on 50 x 100 runners, tip board, 12 props at about 1.2 m', 'Props to the east deck at +0.624 m; soffit sloped 1:50 outward.'),
]

steps = [
    ('0. Before anything', 'Get the structural drawings of the first-floor edge beam and P04/P08/P10. Scan the concrete (cover meter / ferroscan) where holes are marked. Confirm slab top level +3.870 m, DPC thickness 76.2 mm and column faces. Do not cut any existing bar - move a hole by up to 25 mm instead.'),
    ('1. Set out', 'Mark the band (203.2 mm wide, 150 mm high) on the DPC between the columns, hole positions on the beam top and column faces, the P08 joint line and the free edge (651.6 mm from block face). Check against the drawing.'),
    ('2. Drill and fix dowels', 'Drill the holes with a rotary-hammer: 14 mm for 10 mm bars (BD), 12 mm for the 8 mm MC and E1 bars, 150 mm deep (V1 is 10 mm: 14 mm hole). Clean: blow, brush, blow (twice). Inject epoxy from the bottom, twist the bar in, leave to cure per product data. Seal around V1 dowels where they pass through the DPC.'),
    ('3. Roughen', 'Roughen the concrete faces that touch new concrete (column faces at the band, top of beam under the band) to about 5 mm amplitude. Wet, no standing water.'),
    ('4. Formwork', 'Build soffit shuttering sloping 1:50 outward, tip board, 12 mm joint board at the P08 centreline. Prop from the east deck at about 1.2 m. Hang the 10 x 10 mm drip-groove beading 20 mm in from the tip.'),
    ('5. Band steel', 'Tie 4 BL bars lapped 400 mm with the column dowels BD, stirrups BS at 150 (offset from M1 bars), V1 dowels beside every second stirrup. Cover 30 mm to the stirrups.'),
    ('6. Slab steel', 'Place D1 (8 mm) rows on cover blocks/chairs sized so M1 sits at 30 mm top cover (about 36 mm outer row, 47 mm inner row), then M1 and MC (both 8 mm) on top at 150 c/c running into the band; E1 trimmers 25 mm from the ends and the joint. Tie every crossing. Check top cover 30 mm with a cover gauge.'),
    ('7. Pre-pour check', 'Bar size, spacing, laps, kink at the wall face, cover, anchors cured, joint board, drip beading, levels. Photograph and sign off before pouring.'),
    ('8. Concrete', 'M25, 10 mm aggregate, slump 100 +/- 20 mm. Pour band and slab together without a cold joint. Compact with a 25 mm needle vibrator, not touching the steel. Finish the top to the drawn fall (100 at the wall to 75 at the tip, about 1:18); keep the soffit at 1:50 fall with a steel trowel; round the tip arris 5 mm. Make 3 cubes.'),
    ('9. Curing', 'Cover with wet jute and keep wet for 14 days. No loading. Props stay at least 14 days and until cubes reach 70% strength; remove props from the tip end back to the wall.'),
    ('10. Waterproofing and finish', 'After 28 days: 50 x 50 mm cove at the wall, polymer-modified waterproof coat turned up 50 mm on the band face and onto the wall, flashing chase 25 x 25 mm cut in the wall at about 150 mm above the chajja top with PU sealant, joint sealant at P08, 150 mm wide galvanised mesh strip over the band/brick junction before plastering, exterior paint.'),
]

missed = [
    ('Engineer sign-off', 'Everything here is a detailing proposal on an assumed existing structure (edge beam 230 x 450 mm, slab 150 mm). A structural engineer must check the existing beam/columns for the new load and approve the epoxy anchors before work starts.'),
    ('Thickness', 'Root thickened to 100 mm (owner approved 2 Dec 2026), tapering to 75 mm at the tip; soffit and underside level unchanged, so the top now falls about 1:18. The main villa model follows.'),
    ('Chajja ends', 'The R52 length stops at the centreline of P04 and P10, i.e. in the middle of those columns. Consider ending at the column faces or wrapping the end; it is shown as modelled.'),
    ('Movement joint', 'A 12 mm joint at P08 is added so each slab is only about 3.4-3.8 m long. This is new; remove it only on engineer advice.'),
    ('Existing plates', 'The main villa model still shows the earlier indicative anchor plates. This design uses epoxy rebar dowels instead; the main model should be updated if you accept it.'),
    ('Rainwater', 'Water sheds outward over the free edge onto the east deck roof 0.5 m below. Check splash/staining; a small gutter is not included.'),
    ('Loads', 'Not for standing, planters or fixings. Light fittings or cables need their own sleeves before pouring.'),
    ('Drilling risk', 'Column and beam bars are unknown. Scan first; hit a bar and the hole moves.'),
    ('DPC', 'Existing 3 in DPC is not modelled in the main model. Dowels pierce it; seal each hole. At the columns the DPC is assumed interrupted.'),
    ('Tolerances', 'Level +/- 5 mm, cover +10/-0 mm, bar spacing +/- 10 mm, tip fall 1:50 +/- 2 mm over the projection.'),
]

# ---- groups and 3D objects ---------------------------------------------------------------------------------------------
groups = [
    dict(id='concrete', label='Chajja concrete (new)', color='#e9e1c4', on=True, op=.45, desc='New M25 slab (100 mm at wall to 75 mm at tip) and wall band (203 x 150 mm). Switch off to see only the steel.'),
    dict(id='m1', label='M1 main top bars 8 mm @150', color='#d62828', on=True, desc='%d bars.' % len(M1_W)),
    dict(id='mc', label='MC column-anchored bars 8 mm', color='#ff8c00', on=True, desc='Into P04/P08/P10 faces.'),
    dict(id='d1', label='D1 distribution 8 mm @150', color='#1d6fd8', on=True, desc='5 rows per slab.'),
    dict(id='e1', label='E1 end/joint trimmers 8 mm', color='#7b2cbf', on=True, desc='4 bars, epoxy-anchored into the pillars.'),
    dict(id='bl', label='BL band bars 16 mm (4 per bay)', color='#168f7c', on=True, desc='Longitudinal band steel.'),
    dict(id='bs', label='BS stirrups 8 mm @150', color='#e3b505', on=True, desc='Closed stirrups 143 x 90.'),
    dict(id='bd', label='BD column dowels 10 mm', color='#00a8e8', on=True, desc='16 epoxy dowels into columns.'),
    dict(id='v1', label='V1 beam dowels 10 mm @300', color='#4f9d2d', on=True, desc='Straight dowels into the edge beam through the DPC.'),
    dict(id='holes', label='Drilled holes + epoxy', color='#ff3d9a', on=True, op=.55, desc='14/12 mm holes, 150 mm deep.'),
    dict(id='cover', label='Cover blocks / chairs', color='#8d99ae', on=True, desc='Under the distribution bars.'),
    dict(id='existing', label='Existing columns, beam, slab', color='#9aa1ab', on=True, op=.35, desc='Assumed sizes; verify. Solid by default; use See-through to see dowels inside.'),
    dict(id='wall', label='Masonry wall above band', color='#b9674a', on=True, op=.35, desc='First-floor east wall.'),
    dict(id='dpc', label='DPC 76.2 mm', color='#4a4e57', on=True, desc='Existing 3 in DPC.'),
    dict(id='joint', label='Movement joint at P08', color='#f48c06', on=True, desc='12 mm filler + sealant.'),
    dict(id='form', label='Formwork and props', color='#b08968', on=False, op=.9, desc='Soffit ply, tip board, runners, props.'),
    dict(id='wp', label='Waterproofing, cove, flashing', color='#2b9ed8', on=True, desc='Coat, 50x50 cove, 25x25 chase.'),
    dict(id='drip', label='Drip groove 10 x 10', color='#222222', on=True, desc='20 mm in from the tip.'),
    dict(id='labels', label='Dimension labels', color='#444444', on=True, desc='Key sizes.'),
]
objs = []


def box(g, n, d, u0, u1, v0, v1, w0, w1):
    objs.append(dict(t='box', g=g, n=n, d=d, c=[(u0 + u1) / 2, (v0 + v1) / 2, (w0 + w1) / 2], s=[u1 - u0, v1 - v0, w1 - w0]))


def prism(g, n, d, poly, w0, w1):
    objs.append(dict(t='prism', g=g, n=n, d=d, poly=poly, w=[w0, w1]))


def cyl(g, n, d, a, b, r):
    objs.append(dict(t='bar', g=g, n=n, d=d, pts=[a, b], r=r))


slab_poly = [[TIP, soff(TIP)], [0, soff(0)], [0, top(0)], [TIP, top(TIP)]]
for nm, (w0, w1) in (('slab A', JA), ('slab B', JB)):
    prism('concrete', 'Chajja ' + nm + ' (M25, 100 -> 75 mm)', '100 mm at the wall, 75 mm at the tip; soffit 1:50 outward, w %.0f-%.0f mm from P04 centre.' % (w0, w1), slab_poly, w0, w1)
for i, (w0, w1) in enumerate(BAYS):
    box('concrete', 'Wall band %d (M25)' % (i + 1), '203.2 x 150 mm RCC band replacing the first masonry course, on the DPC, between column faces. Top 50 mm above the chajja top at the wall.', 0, WALL, DPC, DPC + 150, w0, w1)

for (mark, g, name, dia, pts, desc) in bars:
    objs.append(dict(t='bar', g=g, n=name, d=desc, pts=pts, r=dia / 2.0))
# holes
for (mark, g, name, dia, pts, desc) in bars:
    if mark in ('MC', 'E1'):
        w = pts[0][2]; v = pts[3][1]
        cyl('holes', 'Drilled hole 12 mm x 150 (column)', 'Rotary-hammer, clean blow-brush-blow, epoxy injected.', [0, v, w], [EMB, v, w], 6)
    if mark == 'BD':
        a, b = pts
        wf = a[2] + (EMB if b[2] > a[2] else -EMB)
        cyl('holes', 'Drilled hole 14 mm x 150 (column)', 'Column-face dowel hole.', [a[0], a[1], a[2]], [a[0], a[1], wf], 7)
    if mark == 'V1':
        cyl('holes', 'Drilled hole 14 mm x 150 (beam)', 'Beam-top dowel hole, sealed through the DPC.', pts[0], [pts[0][0], 0, pts[0][2]], 7)

# existing concrete
for c, nm in zip(COLS, ('P04', 'P08', 'P10')):
    box('existing', nm + ' column 230 x 450 (assumed)', 'Existing RCC column; face at u = 0.', 0, COL_U, -450, 900, c - COL_W / 2, c + COL_W / 2)
box('existing', 'Edge beam 230 x 450 (assumed)', 'Existing first-floor edge beam; verify size.', 0, COL_U, -450, 0, -COL_W / 2, LEN + COL_W / 2)
box('existing', 'First-floor slab 150 (assumed)', 'Existing slab, top +3.870 m.', COL_U, 1000, -150, 0, -COL_W / 2, LEN + COL_W / 2)
for i, (w0, w1) in enumerate(BAYS):
    box('dpc', 'DPC 76.2 mm (bay %d)' % (i + 1), 'Existing 3 in DPC on the beam/slab top between columns.', 0, COL_U, 0, DPC, w0, w1)
    box('wall', 'Masonry above band %d' % (i + 1), 'First-floor east wall, 203.2 mm.', 0, WALL, DPC + 150, 900, w0, w1)
    box('wp', 'Flashing chase 25 x 25 (bay %d)' % (i + 1), 'Cut in the wall about 150 mm above the chajja top; polymer termination + PU sealant.', -2, 25, 301, 326, w0, w1)
    box('wp', 'Cove 50 x 50 (bay %d)' % (i + 1), '', -50, 0, top(0), top(0) + 50, w0, w1)
box('joint', 'Movement joint 12 mm', 'Full-depth filler board + 12 x 12 sealant, at the P08 centreline.', TIP, 0, soff(TIP), top(0) + 4, W_P08 - JOINT / 2, W_P08 + JOINT / 2)
box('drip', 'Drip groove 10 x 10', 'Formed with beading 20 mm in from the free edge on the soffit.', TIP + 15, TIP + 25, soff(TIP) - 1, soff(TIP) + 10, 0, LEN)
prism('wp', 'Waterproof coat 3 mm', 'Polymer-modified cementitious coat + 2 coats acrylic, turned up 50 mm on the band.', [[TIP, top(TIP)], [0, top(0)], [0, top(0) + 3], [TIP, top(TIP) + 3]], 0, LEN)
box('wp', 'Coat upturn', '', -3, 0, top(0), DPC + 150, 0, LEN)
for u in (-475.0, -175.0):
    for w in CB_W:
        box('cover', 'Cover block %.0f mm' % (top(u) - 46 - soff(u)), 'Cement-sand 1:2 block (or bar chair) under D1; sets M1 at 30 mm top cover.', u - 15, u + 15, soff(u), top(u) - 46, w - 15, w + 15)
# formwork
prism('form', 'Soffit plywood 12 mm', 'Sloped 1:50, supported on runners.', [[TIP, soff(TIP) - 12], [0, soff(0) - 12], [0, soff(0)], [TIP, soff(TIP)]], 0, LEN)
prism('form', 'Tip board 18 mm', 'Defines the free edge, top at slab top level.', [[TIP - 18, soff(TIP) - 12], [TIP, soff(TIP) - 12], [TIP, top(TIP)], [TIP - 18, top(TIP)]], 0, LEN)
DECK = 624 - 3870
for u in (-100.0, -550.0):
    box('form', 'Runner 50 x 100', 'Timber runner under the soffit.', u - 25, u + 25, soff(u) - 112, soff(u) - 12, 0, LEN)
    for w in [300.0 + 1200 * k for k in range(6)]:
        cyl('form', 'Adjustable steel prop', 'At about 1.2 m c/c, bearing on the east deck at +0.624 m; strip after 14 days.', [u, DECK, w], [u, soff(u) - 112, w], 24)
# labels
labels = [('651.6 projection (600 from finish line)', [TIP / 2, top(TIP / 2) + 120, 40]), ('100 at wall -> 75 at tip', [-200, soff(-200) - 100, 40]),
          ('Band 203.2 x 150', [WALL + 90, DPC + 75, BAYS[0][0] + 380]), ('M1 8 mm @150 top', [-330, top(-330) + 70, 1500]),
          ('D1 8 mm @150 under M1', [-400, soff(-400) - 95, 2300]), ('DPC 76.2', [COL_U + 120, DPC / 2, BAYS[0][0] + 140]),
          ('Movement joint 12 mm', [TIP / 2, top(0) + 150, W_P08]), ('P04', [COL_U + 140, 500, 0]), ('P08', [COL_U + 140, 500, W_P08]), ('P10', [COL_U + 140, 500, LEN])]
for txt, p in labels:
    objs.append(dict(t='label', g='labels', n=txt, d='', p=p))

# ---- clash validation ------------------------------------------------------------------------------------------------
def seg_dist(p1, q1, p2, q2):
    d1 = [q1[i] - p1[i] for i in range(3)]; d2 = [q2[i] - p2[i] for i in range(3)]; r = [p1[i] - p2[i] for i in range(3)]
    a = sum(x * x for x in d1); e = sum(x * x for x in d2); f = sum(d2[i] * r[i] for i in range(3))
    c = sum(d1[i] * r[i] for i in range(3)); b = sum(d1[i] * d2[i] for i in range(3)); den = a * e - b * b
    s = min(1, max(0, (b * f - c * e) / den)) if den > 1e-12 else 0.0
    t = (b * s + f) / e if e > 1e-12 else 0.0
    if t < 0: t = 0; s = min(1, max(0, -c / a)) if a > 1e-12 else 0
    elif t > 1: t = 1; s = min(1, max(0, (b - c) / a)) if a > 1e-12 else 0
    return math.dist([p1[i] + d1[i] * s for i in range(3)], [p2[i] + d2[i] * t for i in range(3)])


segs = []
for k, (mark, g, name, dia, pts, desc) in enumerate(bars):
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        segs.append((k, a, b, dia / 2, [min(a[j], b[j]) - dia / 2 for j in range(3)], [max(a[j], b[j]) + dia / 2 for j in range(3)]))
clashes = []
for i in range(len(segs)):
    ki, a1, b1, r1, lo1, hi1 = segs[i]
    for j in range(i + 1, len(segs)):
        kj, a2, b2, r2, lo2, hi2 = segs[j]
        if ki == kj or any(lo1[x] > hi2[x] or lo2[x] > hi1[x] for x in range(3)): continue
        dd = seg_dist(a1, b1, a2, b2)
        if dd < r1 + r2 - 0.05: clashes.append((bars[ki][0], bars[kj][0], round(dd, 2), round(r1 + r2, 2), [round(x) for x in a1]))
# containment: every bar must keep its cover inside the concrete envelope
cover_viol = []
for (mark, g, name, dia, pts, desc) in bars:
    for p in pts:
        u, v, w = p
        if mark in ('M1', 'MC', 'E1', 'D1'):
            if u < 0 and not (v - dia / 2 >= soff(u) + COVER - 1e-6 and v + dia / 2 <= top(u) - COVER + 1e-6): cover_viol.append((mark, [round(x, 1) for x in p]))
        if mark in ('BL', 'BS'):
            if not (v - dia / 2 >= DPC + COVER - 1e-6 and v + dia / 2 <= DPC + 150 - COVER + 1e-6 and u - dia / 2 >= COVER - 1e-6 and u + dia / 2 <= WALL - COVER + 1e-6): cover_viol.append((mark, [round(x, 1) for x in p]))

validation = dict(
    barCount=len(bars), scheduleRows=len(rows), totalSteelKg=total_kg, clashes=clashes, coverViolations=cover_viol,
    holes=n_holes, concreteNetM3=round(vol_slab + vol_band, 3), designMomentKNmPerM=round(Mu, 2), providedCapacityKNmPerM=round(Mcap, 2),
    deflectionSpanDepthRule='OK (L/d %.1f <= 14)' % (-TIP / d_eff), geometry=dict(length=LEN, projectionFromBlockFace=-TIP, rootThickness=THK_ROOT, tipThickness=THK, soffitFall='1:50', underside='+3.9462 m'),
    status='PASS' if not clashes and not cover_viol else 'FAIL')
assert not clashes, clashes[:5]
assert not cover_viol, cover_viol[:5]


# ---- drawings (SVG) ------------------------------------------------------------------------------------------------------
def svg_section():
    sx = lambda u: 700 + 0.9 * u
    sy = lambda v: 400 - 0.9 * v
    o = ['<svg viewBox="0 0 1000 700" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="12">']
    poly = lambda pts, f, s='#333', w=1.2: '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (' '.join('%.1f,%.1f' % (sx(u), sy(v)) for u, v in pts), f, s, w)
    ln = lambda a, b, c='#333', w=1, dash='': '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s" %s/>' % (sx(a[0]), sy(a[1]), sx(b[0]), sy(b[1]), c, w, ('stroke-dasharray="%s"' % dash) if dash else '')
    tx = lambda x, y, t, a='start', c='#111', sz=12: '<text x="%.1f" y="%.1f" text-anchor="%s" fill="%s" font-size="%d">%s</text>' % (x, y, a, c, sz, t)
    o.append(poly([(0, -300), (COL_U, -300), (COL_U, 0), (0, 0)], '#c9ccd1'))      # beam
    o.append(poly([(COL_U, -150), (COL_U + 300, -150), (COL_U + 300, 0), (COL_U, 0)], '#d4d7db'))
    o.append(poly([(0, 0), (COL_U, 0), (COL_U, DPC), (0, DPC)], '#6b6f78'))       # DPC
    o.append(poly([(0, DPC), (WALL, DPC), (WALL, DPC + 150), (0, DPC + 150)], '#efe8d2'))   # band
    o.append(poly([(0, DPC + 150), (WALL, DPC + 150), (WALL, 340), (0, 340)], '#d9a98a'))   # wall
    o.append(poly([(TIP, soff(TIP)), (0, soff(0)), (0, top(0)), (TIP, top(TIP))], '#efe8d2'))  # slab
    o.append(poly([(-50, top(-50)), (0, top(0)), (0, top(0) + 50)], '#2b9ed8', '#2b9ed8', 1))   # cove
    o.append('<polyline points="%s" fill="none" stroke="#2b9ed8" stroke-width="3"/>' % ' '.join('%.1f,%.1f' % (sx(u), sy(v)) for u, v in [(TIP, top(TIP) + 2), (0, top(0) + 2), (-1, DPC + 150)]))
    o.append(poly([(0, 301), (25, 301), (25, 326), (0, 326)], '#111', '#111'))
    o.append(poly([(TIP + 15, soff(TIP)), (TIP + 25, soff(TIP)), (TIP + 25, soff(TIP) + 10), (TIP + 15, soff(TIP) + 10)], '#111', '#111'))
    # steel
    mp = [(U_END, top(U_END) - 34), (0, DPC + THK - 34), (45, KINK_V), (U_IN, KINK_V)]
    o.append('<polyline points="%s" fill="none" stroke="#d62828" stroke-width="5" stroke-linejoin="round"/>' % ' '.join('%.1f,%.1f' % (sx(u), sy(v)) for u, v in mp))
    for u in D1_U: o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1d6fd8"/>' % (sx(u), sy(top(u) - 42), 4 * .9))
    o.append('<polygon points="%s" fill="none" stroke="#e3b505" stroke-width="3"/>' % ' '.join('%.1f,%.1f' % (sx(u), sy(v)) for u, v in [(34, 110.2), (169.2, 110.2), (169.2, 192.2), (34, 192.2)]))
    for (u, v) in BL_UV: o.append('<circle cx="%.1f" cy="%.1f" r="7.2" fill="#168f7c"/>' % (sx(u), sy(v)))
    o.append('<polyline points="%s" fill="none" stroke="#4f9d2d" stroke-width="4"/>' % ' '.join('%.1f,%.1f' % (sx(u), sy(v)) for u, v in [(100, -EMB), (100, 200)]))
    o.append('<rect x="%.1f" y="%.1f" width="7" height="%.1f" fill="#ff3d9a" opacity=".45" transform="translate(-3.5,0)"/>' % (sx(100), sy(0), 0.9 * EMB))
    # dimensions
    o.append(ln((TIP, 230), (0, 230), '#111')); o.append(tx(sx(TIP / 2), sy(250), '651.6 projection (600 from finish line)', 'middle'))
    o.append(ln((0, 400 - 0), (0, 0), '#999', 1, '3 3'))
    o.append(tx(sx(TIP) + 2, sy(-60), 'Thickness 100 at wall -> 75 at tip; soffit 1:50, top about 1:18', 'start'))
    o.append(tx(sx(COL_U) + 14, sy(-30), 'Existing edge beam 230 (assumed), top +3.870 m', 'start'))
    o.append(tx(sx(COL_U) + 14, sy(DPC / 2) + 4, 'DPC 76.2 (existing)'))
    o.append(tx(sx(WALL) + 12, sy(DPC + 75) + 4, 'Band 203.2 x 150 (M25), replaces first brick course'))
    o.append(tx(sx(WALL) + 12, sy(280), 'Masonry above; chase 25x25 at v+301'))
    leaders = [((U_END + 20, top(U_END) - 34), (-540, 330), 'M1: 8 mm Fe500D @150 c/c, cover 30 top'), ((U_END + 150, top(-475) - 42), (-420, 290), 'D1: 8 mm @150 under M1 (5 rows)'),
               ((100, 193.2), (200, 400 - 40), 'BS: 8 mm stirrup @150 (143x90 outer)'), ((100, -60), (230, -230), 'V1: 10 mm dowel @300, 150 mm epoxy into beam'),
               ((46, 122.2), (330, 150), 'BL: 4 x 16 mm band bars'), ((-25, 128), (-100, 380), 'M1 kinks up to mid-band between the 16 mm bars')]
    for a, b, t in leaders:
        o.append(ln(a, (b[0], b[1]), '#555', 1)); o.append(tx(sx(b[0]), sy(b[1]) - 3, t, 'start'))
    o.append(tx(sx(TIP) + 6, sy(top(TIP) + 60), 'Cove 50x50 at wall; waterproof coat turned up 50; drip groove 10x10 at tip (20 in)', 'start', '#2b6e99', 11))
    o.append(tx(20, 30, 'SECTION A-A  through a wall bay (east to the left)   dimensions in mm', 'start', '#111', 14))
    o.append(tx(20, 680, 'Cover: top 30, bottom 29 (see design basis), band 30. Slab and band cast together. Epoxy-anchor all dowels (fix before steel). Engineer to verify.', 'start', '#444', 11))
    o.append('</svg>')
    return ''.join(o)


def svg_plan():
    sx = lambda w: 40 + 0.125 * w
    sy = lambda u: 60 + (u - TIP) * 0.45
    o = ['<svg viewBox="0 0 1000 470" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11">']
    rect = lambda w0, w1, u0, u1, f, s='#555', op=1: '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" opacity="%s"/>' % (sx(w0), sy(u0), sx(w1) - sx(w0), sy(u1) - sy(u0), f, s, op)
    o.append(rect(-COL_W / 2, LEN + COL_W / 2, 0, COL_U, '#d4d7db'))
    for c in COLS: o.append(rect(c - COL_W / 2, c + COL_W / 2, 0, COL_U, '#9aa0a8'))
    for (w0, w1) in BAYS: o.append(rect(w0, w1, 0, WALL, '#efe8d2'))
    for (w0, w1) in (JA, JB): o.append(rect(w0, w1, TIP, 0, '#f7f2e0'))
    o.append(rect(JA[1], JB[0], TIP, 0, '#f48c06', '#f48c06'))
    for w in M1_W: o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#d62828" stroke-width="1.2"/>' % (sx(w), sy(U_END), sx(w), sy(U_IN)))
    for w in MC_W: o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ff8c00" stroke-width="2.4"/>' % (sx(w), sy(U_END), sx(w), sy(EMB)))
    for (w0, w1) in (JA, JB):
        for u in D1_U: o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1d6fd8" stroke-width="1"/>' % (sx(w0 + 25), sy(u), sx(w1 - 25), sy(u)))
    for w in E1_W: o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7b2cbf" stroke-width="2"/>' % (sx(w), sy(U_END), sx(w), sy(U_IN)))
    for (w0, w1) in BAYS:
        for (u, v) in BL_UV[:2]: o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#168f7c" stroke-width="2"/>' % (sx(w0 + 25), sy(u), sx(w1 - 25), sy(u)))
    for (wf, d) in FACES:
        for (u, v) in BD_UV[:2]: o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#00a8e8" stroke-width="2.4"/>' % (sx(wf - d * EMB), sy(u), sx(wf + d * LAP), sy(u)))
    for b in range(2):
        for w in V1_W[b]: o.append('<circle cx="%.1f" cy="%.1f" r="2.5" fill="#4f9d2d"/>' % (sx(w), sy(100)))
    for c, n in zip(COLS, ('P04 (centre)', 'P08', 'P10 (centre)')): o.append('<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (sx(c), sy(COL_U) + 16, n))
    o.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#a85d00">12 mm joint</text>' % (sx(W_P08), sy(TIP) - 6))
    o.append('<line x1="%.1f" y1="30" x2="%.1f" y2="30" stroke="#111"/><text x="%.1f" y="24" text-anchor="middle">7217 P04 centre to P10 centre (3817 + 3400)</text>' % (sx(0), sx(LEN), sx(LEN / 2)))
    o.append('<text x="20" y="460" fill="#444">PLAN (north to the right, east up). Red M1 8 mm @150; orange MC 8 mm into columns; blue D1 8 mm; purple E1; teal BL band; cyan BD column dowels; green dots V1 beam dowels (@300).</text>')
    o.append('<text x="%.1f" y="%.1f" fill="#555">Slab A 3811 long</text><text x="%.1f" y="%.1f" fill="#555">Slab B 3394 long</text>' % (sx(600), sy(TIP) - 6, sx(4600), sy(TIP) - 6))
    o.append('</svg>')
    return ''.join(o)


def table(head, rows_, num=()):
    h = ''.join('<th%s>%s</th>' % (' class="n"' if i in num else '', x) for i, x in enumerate(head))
    b = ''.join('<tr>' + ''.join('<td%s>%s</td>' % (' class="n"' if i in num else '', x) for i, x in enumerate(r)) + '</tr>' for r in rows_)
    return '<table><tr>%s</tr>%s</table>' % (h, b)


bbs_html = table(['Mark', 'Description', 'Dia mm', 'No.', 'Cut length mm', 'Total m', 'kg', 'Shape'],
                 [[r['mark'], r['what'], r['dia'], r['n'], r['cut'], r['total_m'], r['kg'], r['shape']] for r in rows] + [['', '<b>Total</b>', '', sum(r['n'] for r in rows), '', round(sum(r['total_m'] for r in rows), 1), '<b>%s</b>' % total_kg, 'All Fe500D TMT']], num=(2, 3, 4, 5, 6))
take_html = table(['Item', 'Quantity', 'Note'], [list(t) for t in takeoff])
basis_html = table(['Check', 'Value', 'Comment'], [list(b) for b in basis])
steps_html = ''.join('<div class="step"><b>%s</b>%s</div>' % (a, b) for a, b in steps)
missed_html = ''.join('<div class="step"><b>%s</b>%s</div>' % (a, b) for a, b in missed)

data = dict(groups=groups, objs=objs)
html = (ROOT / 'scripts/chajja-design-template.html').read_text()
html = html.replace('/*THREE*/', (ROOT / 'vendor/three.min.js').read_text()).replace('/*DATA*/', json.dumps(data, separators=(',', ':')))
for k, v in dict(__SVG_SECTION__=svg_section(), __SVG_PLAN__=svg_plan(), __BBS__=bbs_html, __TAKEOFF__=take_html, __BASIS__=basis_html, __STEPS__=steps_html, __MISSED__=missed_html).items():
    html = html.replace(k, v)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'Chajja-Construction-Design.html').write_text(html)
(OUT / 'chajja-construction-data.json').write_text(json.dumps(dict(bars=[dict(mark=m, name=n, dia=d, pts=p) for (m, g, n, d, p, ds) in bars], schedule=rows, totalKg=total_kg, basis=basis, takeoff=takeoff), indent=1))
(OUT / 'chajja-construction-validation.json').write_text(json.dumps(validation, indent=1))
print(json.dumps(validation))
