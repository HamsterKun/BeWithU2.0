# BeWithU 2.0 walnut frame, rev B (128 x 128, two-step pocket).
# Generates walnut-128.html (Chinese drawing, inline SVG) and walnut-128.dxf (R12, mm, English labels).
# Frame coordinates: rear view, origin = frame top-left, x right, y down, z = depth from FRONT face.
# KiCad absolute = frame + (39, 36).  Run:  python gen_frame.py
import math, os
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- geometry (mm) ----------------
W = 128.0; T = 28.0; R_OUT = 6
OPEN = (19, 19, 109, 109, 8)                 # through opening 90 R8
GLASS_P = (11.5, 11.5, 116.5, 116.5, 13)     # step 1: cover-glass pocket 105 R13, seat z=3, to z=7
PCB_P = (8.7, 8.7, 119.3, 119.3, 1.5)        # step 2: PCB pocket 110.6 R1.5, ledge z=7, open to back
Z_SEAT, Z_LEDGE, Z_SLOT, Z_CAM = 3.0, 7.0, 5.5, 1.5
SLOTS = {'USB': (1.7, 75.5, 8.7, 97.9), 'SD': (119.3, 28.9, 126.8, 50.1), 'KEY': (119.3, 68.1, 126.3, 75.9)}
CAM_P = (58.8, 1.0, 69.2, 11.5)              # camera pocket, opens into glass pocket, front skin 1.5
CAM_AX = (64.0, 6.2)
HOLES = [(11.5, 11.5), (116.5, 11.5), (116.5, 116.5), (11.5, 116.5)]   # pilot 1.6 x 8 deep from z7
PCB_BODY = [(9, 9), (19, 9), (19, 18), (72, 18), (72, 9), (119, 9), (119, 29.2), (126.5, 29.2), (126.5, 49.8),
            (119, 49.8), (119, 68.4), (126, 68.4), (126, 75.6), (119, 75.6), (119, 119), (81, 119), (81, 110),
            (47, 110), (47, 119), (9, 119), (9, 97.6), (2, 97.6), (2, 75.8), (9, 75.8)]
GLASS = (12.315, 12.315, 115.685, 115.685, 12.9)
LCD = (17.166, 17.166, 110.834, 114.034)
FOAM = [(13.3, 14, 16.3, 111), (111.7, 14, 114.7, 111), (72.5, 13.3, 113, 16.3)]
# side openings: (y_center, z_center, width_along_y, height_along_z, kind)
SIDE_L = [(91, 10.2, 12.6, 6.8, 'usb'), (80, 10.3, 3.0, 3.0, 'hole')]      # rear-left face = FRONT RIGHT
SIDE_R = [(39.5, 9.6, 12.5, 2.4, 'sd'), (72, 10.3, 3.0, 3.0, 'hole')]      # rear-right face = FRONT LEFT

# ---------------- primitive list ----------------
class View:
    def __init__(s, ox, oy, sc, mirror=False, w=W): s.ox, s.oy, s.sc, s.m, s.w = ox, oy, sc, mirror, w
    def p(s, x, y): return (s.ox + ((s.w - x) if s.m else x) * s.sc, s.oy + y * s.sc)

svg, dxf = [], []
def rr_path(x0, y0, x1, y1, r):
    r = min(r, (x1-x0)/2, (y1-y0)/2)
    return [('M', x0+r, y0), ('L', x1-r, y0), ('A', x1, y0+r, r), ('L', x1, y1-r), ('A', x1-r, y1, r),
            ('L', x0+r, y1), ('A', x0, y1-r, r), ('L', x0, y0+r), ('A', x0+r, y0, r)]
def svg_rr(v, box, fill='none', stroke='#5a3a22', sw=1.2, dash=None):
    x0, y0, x1, y1, r = box if len(box) == 5 else (*box, 0)
    d = ''
    for c in rr_path(x0, y0, x1, y1, r):
        X, Y = v.p(c[1], c[2])
        if c[0] == 'A':
            R = c[3]*v.sc; d += f'A{R:.2f},{R:.2f} 0 0 {0 if v.m else 1} {X:.2f},{Y:.2f} ' if R > 0 else f'L{X:.2f},{Y:.2f} '
        else: d += f'{c[0]}{X:.2f},{Y:.2f} '
    svg.append(f'<path d="{d}Z" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def svg_poly(v, pts, fill='none', stroke='#2f7d4f', sw=1.2, dash=None):
    s = ' '.join('%.2f,%.2f' % v.p(*q) for q in pts)
    svg.append(f'<polygon points="{s}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def svg_circle(v, x, y, r, fill='none', stroke='#5a3a22', sw=1.2, dash=None):
    X, Y = v.p(x, y)
    svg.append(f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="{r*v.sc:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def svg_line(v, a, b, stroke='#3b2a1e', sw=1, dash=None):
    A, B = v.p(*a), v.p(*b)
    svg.append(f'<line x1="{A[0]:.2f}" y1="{A[1]:.2f}" x2="{B[0]:.2f}" y2="{B[1]:.2f}" stroke="{stroke}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def svg_text(x, y, s, size=15, anchor='middle', color='#2b211b', weight=400):
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>')
def dim(v, a, b, off, label, horiz=True, size=13):
    (ax, ay), (bx, by) = v.p(*a), v.p(*b)
    if horiz:
        y = min(ay, by) + off if off > 0 else min(ay, by) + off
        svg.append(f'<path d="M{ax:.1f},{ay:.1f}V{y:.1f}M{bx:.1f},{by:.1f}V{y:.1f}M{ax:.1f},{y:.1f}H{bx:.1f}" stroke="#8a6a50" stroke-width="0.8" fill="none"/>')
        svg_text((ax+bx)/2, y-4, label, size, color='#6b4a33')
    else:
        x = min(ax, bx) + off
        svg.append(f'<path d="M{ax:.1f},{ay:.1f}H{x:.1f}M{bx:.1f},{by:.1f}H{x:.1f}M{x:.1f},{ay:.1f}V{by:.1f}" stroke="#8a6a50" stroke-width="0.8" fill="none"/>')
        svg_text(x-5, (ay+by)/2+4, label, size, anchor='end', color='#6b4a33')

# DXF (R12) writer
D = []
def dx_line(a, b, L):
    D.append(f'0\nLINE\n8\n{L}\n10\n{a[0]:.4f}\n20\n{a[1]:.4f}\n30\n0\n11\n{b[0]:.4f}\n21\n{b[1]:.4f}\n31\n0')
def dx_arc(c, r, a0, a1, L):
    D.append(f'0\nARC\n8\n{L}\n10\n{c[0]:.4f}\n20\n{c[1]:.4f}\n30\n0\n40\n{r:.4f}\n50\n{a0:.4f}\n51\n{a1:.4f}')
def dx_circle(c, r, L):
    D.append(f'0\nCIRCLE\n8\n{L}\n10\n{c[0]:.4f}\n20\n{c[1]:.4f}\n30\n0\n40\n{r:.4f}')
def dx_text(p, s, h, L):
    D.append(f'0\nTEXT\n8\n{L}\n10\n{p[0]:.4f}\n20\n{p[1]:.4f}\n30\n0\n40\n{h}\n1\n{s}')
class DV:   # DXF view: frame (x,y down) -> world (X, Y up), optional mirror
    def __init__(s, ox, oy, mirror=False, w=W): s.ox, s.oy, s.m, s.w = ox, oy, mirror, w
    def p(s, x, y): return (s.ox + ((s.w - x) if s.m else x), s.oy - y)
def dx_rr(v, box, L):
    x0, y0, x1, y1, r = box if len(box) == 5 else (*box, 0)
    r = min(r, (x1-x0)/2, (y1-y0)/2)
    dx_line(v.p(x0+r, y0), v.p(x1-r, y0), L); dx_line(v.p(x1, y0+r), v.p(x1, y1-r), L)
    dx_line(v.p(x1-r, y1), v.p(x0+r, y1), L); dx_line(v.p(x0, y1-r), v.p(x0, y0+r), L)
    if r > 0:
        for (cx, cy, a) in [(x1-r, y0+r, 0), (x1-r, y1-r, 270), (x0+r, y1-r, 180), (x0+r, y0+r, 90)]:
            c = v.p(cx, cy)
            a0 = a if not v.m else (180 - a - 90) % 360
            dx_arc(c, r, a0, a0 + 90, L)
def dx_poly(v, pts, L):
    for a, b in zip(pts, pts[1:] + pts[:1]): dx_line(v.p(*a), v.p(*b), L)

# ---------------- colours ----------------
C_TOP, C_LEDGE, C_SLOT, C_SEAT, C_CAM = '#b98a63', '#d2ad88', '#e3c7a8', '#efdcc6', '#f6eadb'

# ---------------- SVG views ----------------
svg_text(60, 58, '黑胡桃木相框 B 版  /  128 × 128 两级台阶', 34, 'start', '#2b211b', 700)
svg_text(1740, 58, 'B0 · 单位 mm · 非生产定稿 · 2026-12-17', 18, 'end', '#2f6f5e', 600)
svg.append('<line x1="60" y1="80" x2="1740" y2="80" stroke="#7a5a40" stroke-width="1.2"/>')
svg_text(1740, 106, '取代 walnut-A0（120 × 120 单级后槽），A0 已作废', 15, 'end', '#a33b2b', 600)

# front view
fv = View(70, 175, 3.0, mirror=True)
svg_text(70 + 192, 140, '正面', 22, weight=700)
svg_rr(fv, (0, 0, W, W, R_OUT), C_TOP)
svg_rr(fv, OPEN, '#fbfaf7')
svg_circle(fv, *CAM_AX, 3.5, '#3b2a1e', '#3b2a1e', 1, None)
svg_text(fv.p(64, 0)[0], fv.p(0, 64)[1] - 6, '90 × 90 贯通 R8', 17, color='#2f6f5e', weight=600)
svg_text(fv.p(64, 0)[0], fv.p(0, 64)[1] + 18, '四边露木 19，外轮廓 R6', 14)
dim(fv, (0, 0), (W, 0), -14, '128')
dim(fv, (0, 0), (0, 19), -10, '19', horiz=False, size=12)
svg_text(fv.p(64, 0)[0] + 2, fv.p(0, 6.2)[1] + 30, '镜头锥孔 背Ø4.5→正Ø7.5（DFOV 72°），光轴距顶 6.2', 13, color='#a33b2b')
svg_text(fv.p(0, 0)[0] - 4, fv.p(0, 91)[1] + 4, 'USB-C →', 13, 'start', '#2f6f5e')
svg_text(fv.p(W, 0)[0] + 4, fv.p(0, 39.5)[1] + 4, '← TF', 13, 'end', '#2f6f5e')

# rear view
rv = View(560, 175, 4.0)
svg_text(560 + 256, 140, '背面（铣削面）', 22, weight=700)
svg_rr(rv, (0, 0, W, W, R_OUT), C_TOP)
svg_rr(rv, PCB_P, C_LEDGE)
for k, s in SLOTS.items(): svg_rr(rv, s, C_SLOT)
svg_rr(rv, GLASS_P, C_SEAT)
svg_rr(rv, CAM_P, C_CAM)
svg_rr(rv, OPEN, '#fbfaf7')
svg_poly(rv, PCB_BODY, 'none', '#2f7d4f', 1.3, '6 4')
for h in HOLES: svg_circle(rv, *h, 0.8, '#3b2a1e', '#3b2a1e', 1)
svg_circle(rv, *CAM_AX, 0.6, '#a33b2b', '#a33b2b', 1)
dim(rv, (PCB_P[0], 0), (PCB_P[2], 0), -12, '110.6 二级（托 PCB，z7）', size=13)
dim(rv, (0, W), (W, W), 26, '128', size=13)
dim(rv, (W, GLASS_P[1]), (W, GLASS_P[3]), 34, '', horiz=False)
svg_text(rv.p(W, 0)[0] + 38, rv.p(0, 64)[1], '105', 13, 'start', '#6b4a33')
svg_text(rv.p(W, 0)[0] + 30, rv.p(0, 64)[1] + 16, '一级 R13', 12, 'start', '#6b4a33')
svg_text(rv.p(64, 0)[0], rv.p(0, 58)[1], '一级台阶 105 × 105 R13', 16, color='#2f6f5e', weight=600)
svg_text(rv.p(64, 0)[0], rv.p(0, 58)[1] + 20, '盖板座 z3 → z7', 14)
svg_text(rv.p(64, 0)[0], rv.p(0, 74)[1], '绿虚线 = PCB 外形（110 × 110 + 3 舌片）', 13, color='#2f7d4f')
svg_text(rv.p(64, 0)[0], rv.p(0, 18)[1] + 2, '相机槽 10.4', 12, color='#a33b2b')
svg_text(rv.p(5, 0)[0] - 2, rv.p(0, 86.7)[1], 'USB 槽', 12, 'end', '#6b4a33')
svg_text(rv.p(W, 0)[0] + 6, rv.p(0, 39.5)[1], 'TF 槽', 12, 'start', '#6b4a33')
svg_text(rv.p(W, 0)[0] + 6, rv.p(0, 72)[1], '键槽', 12, 'start', '#6b4a33')
svg_text(rv.p(11.5, 0)[0] + 10, rv.p(0, 11.5)[1] - 4, 'Ø1.6 导孔 ×4', 12, 'start', '#3b2a1e')

# side faces
def side(ox, oy, items, title, mirror):
    v = View(ox, oy, 2.6, mirror=mirror)
    svg_text(ox + W*2.6/2, oy - 12, title, 16, weight=700)
    svg.append(f'<rect x="{ox}" y="{oy}" width="{W*2.6:.1f}" height="{T*2.6:.1f}" fill="{C_TOP}" stroke="#5a3a22" stroke-width="1.2" rx="3"/>')
    for (y, z, w, h, k) in items:
        X = v.p(y, 0)[0]; Y = oy + z*2.6
        if k == 'hole':
            svg.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{w/2*2.6:.1f}" fill="#fbfaf7" stroke="#5a3a22"/>')
        else:
            r = h/2*2.6 if k == 'usb' else 1.2*2.6
            svg.append(f'<rect x="{X - w/2*2.6:.1f}" y="{Y - h/2*2.6:.1f}" width="{w*2.6:.1f}" height="{h*2.6:.1f}" rx="{r:.1f}" fill="#fbfaf7" stroke="#5a3a22"/>')
            if k == 'sd':
                svg.append(f'<path d="M{X - 4*2.6:.1f},{Y + 1.2*2.6:.1f} A{4*2.6:.1f},{4*2.6:.1f} 0 0 0 {X + 4*2.6:.1f},{Y + 1.2*2.6:.1f}" fill="none" stroke="#5a3a22" stroke-dasharray="4 3"/>')
    svg_text(ox - 6, oy + 10, '正面', 11, 'end'); svg_text(ox - 6, oy + T*2.6, '背面', 11, 'end')
    return v
side(1130, 175, SIDE_L, '右侧面（背视左）：USB-C 12.6×6.8 R3.4 + 电源键 Ø3', True)
side(1130, 315, SIDE_R, '左侧面（背视右）：TF 12.5×2.4 + 指槽 R4 + 互动键 Ø3', False)

# section B-B at y = 91 (through USB), left half, x along rear view, z down
s = 8.0; ox, oy = 1130, 470; XH = 64
svg_text(ox + XH*s/2, oy - 14, '剖面 B-B（过 USB-C，左半，背视方向）', 18, weight=700)
def zr(x0, z0, x1, z1, fill, stroke='none', sw=0):
    x1 = min(x1, XH)
    if x1 <= x0: return
    svg.append(f'<rect x="{ox + x0*s:.1f}" y="{oy + z0*s:.1f}" width="{(x1-x0)*s:.1f}" height="{(z1-z0)*s:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
zr(0, 0, W, T, C_TOP, '#5a3a22', 1.2)
zr(19, 0, 109, Z_SEAT, '#fbfaf7'); zr(11.5, Z_SEAT, 116.5, Z_LEDGE, '#fbfaf7'); zr(8.7, Z_LEDGE, 119.3, T, '#fbfaf7')
zr(1.7, Z_SLOT, 8.7, T, '#fbfaf7'); zr(0, 6.8, 1.7, 13.6, '#fbfaf7')
zr(12.315, 3.0, 115.685, 3.7, '#9cc8e0')
zr(17.166, 3.7, 110.834, 6.033, '#55606b')
zr(13.3, 3.7, 16.3, Z_LEDGE, '#f2d16b')
zr(2, Z_LEDGE, 119, Z_LEDGE + 1.6, '#3f8f5f')
zr(0.83, 8.6, 9.5, 11.86, '#9aa3ab')
svg.append(f'<path d="M{ox+XH*s:.1f},{oy-6} l-6,{T*s/3:.1f} l12,{T*s/3:.1f} l-6,{T*s/3+12:.1f}" stroke="#5a3a22" fill="none" stroke-width="1.2"/>')
for (zz, lab) in [(0, 'z0 正面'), (Z_SEAT, 'z3 盖板座'), (Z_SLOT, 'z5.5 槽底'), (Z_LEDGE, 'z7 托台 = PCB 底'), (Z_LEDGE+1.6, 'z8.6 PCB 顶'), (T, 'z28 背面')]:
    svg.append(f'<line x1="{ox + XH*s + 8:.1f}" y1="{oy + zz*s:.1f}" x2="{ox + XH*s + 22:.1f}" y2="{oy + zz*s:.1f}" stroke="#8a6a50" stroke-width="0.8"/>')
    svg_text(ox + XH*s + 26, oy + zz*s + 4, lab, 12, 'start', '#6b4a33')
for (x, lab) in [(1.7, '1.7'), (8.7, '8.7'), (11.5, '11.5'), (19, '19')]:
    svg.append(f'<line x1="{ox + x*s:.1f}" y1="{oy + T*s:.1f}" x2="{ox + x*s:.1f}" y2="{oy + T*s + 10:.1f}" stroke="#8a6a50" stroke-width="0.8"/>')
    svg_text(ox + x*s, oy + T*s + 22, lab, 11, color='#6b4a33')
leg = [('#9cc8e0', '盖板 0.7'), ('#55606b', '屏模组（不受压）'), ('#f2d16b', '泡棉 3 宽 4 厚'), ('#3f8f5f', 'PCB 1.6'), ('#9aa3ab', 'USB-C')]
for i, (c, l) in enumerate(leg):
    x = ox + i*112
    svg.append(f'<rect x="{x}" y="{oy + T*s + 34}" width="14" height="10" fill="{c}"/>'); svg_text(x + 18, oy + T*s + 43, l, 11, 'start')

# notes
notes = [
 '黑胡桃木框 1 件，外形 128 × 128，总厚 28（暂定），正面四边露木 19，贯通开口 90 × 90 R8。',
 '全部从背面铣。一级台阶 105 × 105 R13，z3 为盖板座、深到 z7；二级 110.6 × 110.6 R1.5，z7 为 PCB 托台，向后贯通。',
 '侧壁三处开槽从背面铣到 z5.5（比托台深 1.5，让 USB-C 焊脚和 TF 定位柱），槽外留木 1.2–1.7，外侧开孔见侧面图。',
 '相机槽 10.4 × 10.4，从背面铣到 z1.5，与一级台阶连通；模组深 7.9 + 0.2 钢片，背面约到 z9.6。镜头锥孔背面 Ø4.5、正面 Ø7.5，镜筒外径待样品实测。',
 '四角 Ø1.6 导孔深 8（从 z7 起），ST2.2 × 8 盘头木螺丝穿 PCB 固定；盖板背面黑边贴 3 宽 4 厚 EVA 泡棉条（上、左、右）。',
 '公差 ±0.1，内角按刀具 ≤ R1.5，盖板座与托台面平整。后盖及止口另出图。先做一件试装，确认后再加工。',
]
for i, n in enumerate(notes):
    y = 800 + i*42
    svg_text(70, y, f'{i+1:02d}', 20, 'start', '#2f6f5e', 700); svg_text(116, y, n, 18, 'start')

html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>BeWithU 木框 B0 128×128 两级台阶</title>'
        '<style>@page{size:A3 landscape;margin:0}body{margin:0;background:#f8f6f1;font-family:"Microsoft YaHei","PingFang SC",sans-serif}'
        'svg{display:block;width:100%;height:auto}</style></head><body>'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1800 1080" font-family="Microsoft YaHei, PingFang SC, sans-serif">'
        '<rect width="1800" height="1080" fill="#f8f6f1"/>' + '\n'.join(svg) + '</svg></body></html>')
open(os.path.join(HERE, 'walnut-128.html'), 'w', encoding='utf-8').write(html)

# ---------------- DXF ----------------
R = DV(0, 0); F = DV(-170, 0, mirror=True)
dx_rr(R, (0, 0, W, W, R_OUT), 'OUTLINE'); dx_rr(R, OPEN, 'THRU')
dx_rr(R, GLASS_P, 'STEP1_Z3_TO_Z7'); dx_rr(R, PCB_P, 'STEP2_Z7_THRU_BACK')
for k, sl in SLOTS.items(): dx_rr(R, sl, 'SLOT_TO_Z5.5')
dx_rr(R, CAM_P, 'CAM_TO_Z1.5'); dx_circle(R.p(*CAM_AX), 0.3, 'CAM_TO_Z1.5')
for h in HOLES: dx_circle(R.p(*h), 0.8, 'DRILL_1.6_DEPTH8_FROM_Z7')
dx_poly(R, PCB_BODY, 'REF_PCB'); dx_rr(R, GLASS, 'REF_GLASS'); dx_rr(R, LCD, 'REF_LCD')
for fbox in FOAM: dx_rr(R, fbox, 'REF_FOAM')
dx_rr(F, (0, 0, W, W, R_OUT), 'OUTLINE'); dx_rr(F, OPEN, 'THRU'); dx_circle(F.p(*CAM_AX), 3.75, 'LENS_CONE_FRONT_D7.5'); dx_circle(F.p(*CAM_AX), 2.25, 'LENS_CONE_BACK_D4.5')
# side faces below rear view: x = y(frame), Y = -z
for (oy, items, lab) in [(-150, SIDE_L, 'SIDE REAR-LEFT = FRONT RIGHT'), (-200, SIDE_R, 'SIDE REAR-RIGHT = FRONT LEFT')]:
    dx_rr(DV(0, oy), (0, 0, W, T, 0), 'OUTLINE'); dx_text((0, oy + 4), lab, 3, 'NOTES')
    for (y, z, w, h, k) in items:
        if k == 'hole': dx_circle((y, oy - z), w/2, 'SIDE_OPENING')
        else: dx_rr(DV(0, oy), (y - w/2, z - h/2, y + w/2, z + h/2, h/2 if k == 'usb' else 1.2), 'SIDE_OPENING')
dx_text((0, 8), 'REAR VIEW (MILLING SIDE)  FRAME B0 128x128  UNITS MM', 4, 'NOTES')
dx_text((-170, 8), 'FRONT VIEW', 4, 'NOTES')
dx_text((0, -240), 'STEP1 105 R13 Z3-Z7 / STEP2 110.6 R1.5 Z7-BACK / SLOTS TO Z5.5 / CAM TO Z1.5 / TOTAL 28 / SUPERSEDES WALNUT-A0', 3, 'NOTES')
layers = sorted({e.split('\n')[3] for e in D})
hdr = '0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n9\n$INSUNITS\n70\n4\n0\nENDSEC\n0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n%d\n' % len(layers)
hdr += ''.join('0\nLAYER\n2\n%s\n70\n0\n62\n%d\n6\nCONTINUOUS\n' % (l, 1 + i % 7) for i, l in enumerate(layers))
hdr += '0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n'
open(os.path.join(HERE, 'walnut-128.dxf'), 'w', encoding='ascii', newline='\r\n').write(hdr + '\n'.join(D) + '\n0\nENDSEC\n0\nEOF\n')
print('ok', len(svg), 'svg items', len(D), 'dxf entities')
