# Small grid A* router for a few nets inside a window. Usage via import.
import pcbnew, numpy as np, heapq, math
from PIL import Image, ImageDraw
MM = 1e6

class Router:
    def __init__(s, board, box, res=0.05, layers=('F.Cu', 'In2.Cu', 'B.Cu'),
                 clr=0.2, tw=0.2, via_d=0.6, margin=0.02):
        s.b = board; s.x0, s.y0, s.x1, s.y1 = box; s.res = res
        s.W = int(round((s.x1 - s.x0) / res)) + 1; s.H = int(round((s.y1 - s.y0) / res)) + 1
        s.layers = list(layers); s.lid = [board.GetLayerID(l) for l in layers]
        s.clr, s.tw, s.vd, s.m = clr, tw, via_d, margin
        s.allow = [np.ones((s.H, s.W), bool) for _ in layers]
        s.cost_mul = [1.0] * len(layers)

    def px(s, x, y): return ((x - s.x0) / s.res, (y - s.y0) / s.res)

    def _items(s):
        out = []
        for t in s.b.GetTracks(): out.append(t)
        for f in s.b.GetFootprints():
            for p in f.Pads(): out.append(p)
        return out

    def _mask(s, net, layer, infl):
        img = Image.new('1', (s.W, s.H), 0); d = ImageDraw.Draw(img)
        bx0, by0, bx1, by1 = s.x0 - 2, s.y0 - 2, s.x1 + 2, s.y1 + 2
        for it in s._items():
            if it.GetNetname() == net and net: continue
            if not it.IsOnLayer(layer): continue
            bb = it.GetBoundingBox()
            if bb.GetRight() / MM < bx0 or bb.GetX() / MM > bx1 or bb.GetBottom() / MM < by0 or bb.GetY() / MM > by1: continue
            ps = pcbnew.SHAPE_POLY_SET()
            it.TransformShapeToPolygon(ps, layer, int(infl * MM), 2000, pcbnew.ERROR_OUTSIDE)
            for i in range(ps.OutlineCount()):
                o = ps.Outline(i)
                pts = [s.px(o.CPoint(k).x / MM, o.CPoint(k).y / MM) for k in range(o.PointCount())]
                if len(pts) > 2: d.polygon(pts, fill=1)
        return np.array(img, bool)

    def build(s, net):
        inf_t = s.clr + s.tw / 2
        inf_v = s.clr + s.vd / 2 + s.m
        s.block = [s._mask(net, l, inf_t) | ~s.allow[i] for i, l in enumerate(s.lid)]
        vb = np.zeros((s.H, s.W), bool)
        for l in s.lid + [s.b.GetLayerID('In1.Cu')]:
            vb |= s._mask(net, l, inf_v)
        s.vblock = vb | s.via_forbid if hasattr(s, 'via_forbid') else vb

    def route(s, net, starts, goals, via_cost=40):
        """starts/goals: list of (layer_index, x_mm, y_mm) or ('pad', layer_index, pad)"""
        s.build(net)
        L = len(s.layers)
        def cell(x, y): return (int(round((y - s.y0) / s.res)), int(round((x - s.x0) / s.res)))
        goal = set()
        for g in goals:
            if g[0] == 'pad':
                _, li, pad = g; bb = pad.GetBoundingBox()
                r0, c0 = cell(bb.GetX() / MM, bb.GetY() / MM); r1, c1 = cell(bb.GetRight() / MM, bb.GetBottom() / MM)
                for r in range(r0 + 1, r1):
                    for c in range(c0 + 1, c1): goal.add((li, r, c)); s.block[li][r, c] = False
                # open a 0.35 mm entry lane on the pad centreline, pointing away from the footprint centre
                pc = pad.GetPosition(); fc = pad.GetParentFootprint().GetPosition()
                rc, cc = cell(pc.x / MM, pc.y / MM); dx = pc.x - fc.x; dy = pc.y - fc.y
                n = int(0.35 / s.res) + 1
                if bb.GetWidth() > bb.GetHeight():
                    sg = 1 if dx > 0 else -1; ce = c1 if sg > 0 else c0
                    for k in range(-1, n): s.block[li][rc, ce + sg * k] = False
                else:
                    sg = 1 if dy > 0 else -1; re_ = r1 if sg > 0 else r0
                    for k in range(-1, n): s.block[li][re_ + sg * k, cc] = False
            else:
                li, x, y = g; r, c = cell(x, y); goal.add((li, r, c)); s.block[li][r, c] = False
        gl = list(goal)
        def h(li, r, c):
            return min(max(abs(r - gr), abs(c - gc)) + 0.414 * min(abs(r - gr), abs(c - gc)) for _, gr, gc in gl[:: max(1, len(gl) // 8)])
        pq = []; best = {}; prev = {}
        for st in starts:
            li, x, y = st; r, c = cell(x, y); s.block[li][r, c] = False
            k = (li, r, c); best[k] = 0; prev[k] = None; heapq.heappush(pq, (h(*k), 0, k))
        D8 = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
        found = None
        while pq:
            f, g, k = heapq.heappop(pq)
            if g > best.get(k, 1e18): continue
            if k in goal: found = k; break
            li, r, c = k
            for dr, dc, w in D8:
                rr, cc = r + dr, c + dc
                if not (0 <= rr < s.H and 0 <= cc < s.W) or s.block[li][rr, cc]: continue
                if w > 1 and (s.block[li][r, cc] or s.block[li][rr, c]): continue
                # prefer straight continuation: small turn penalty
                pk = prev.get(k); tp = 0
                if pk is not None and pk[0] == li and (r - pk[1], c - pk[2]) != (dr, dc): tp = 0.3
                ng = g + w * s.cost_mul[li] + tp; nk = (li, rr, cc)
                if ng < best.get(nk, 1e18):
                    best[nk] = ng; prev[nk] = k; heapq.heappush(pq, (ng + h(*nk), ng, nk))
            if not s.vblock[r, c]:
                for lj in range(L):
                    if lj == li or s.block[lj][r, c]: continue
                    nk = (lj, r, c); ng = g + via_cost
                    if ng < best.get(nk, 1e18):
                        best[nk] = ng; prev[nk] = k; heapq.heappush(pq, (ng + h(*nk), ng, nk))
        if not found: return None
        path = []; k = found
        while k is not None: path.append(k); k = prev[k]
        path.reverse()
        return s.to_geom(path)

    def to_geom(s, path):
        segs = []; vias = []
        xy = lambda k: (round(s.x0 + k[2] * s.res, 3), round(s.y0 + k[1] * s.res, 3))
        i = 0
        while i < len(path) - 1:
            a, b = path[i], path[i + 1]
            if a[0] != b[0]:
                vias.append(xy(a)); i += 1; continue
            d = (b[1] - a[1], b[2] - a[2]); j = i + 1
            while j < len(path) - 1 and path[j + 1][0] == a[0] and (path[j + 1][1] - path[j][1], path[j + 1][2] - path[j][2]) == d: j += 1
            segs.append((s.layers[a[0]], xy(path[i]), xy(path[j]))); i = j
        # merge consecutive same-layer segments into polylines
        return segs, sorted(set(vias))
