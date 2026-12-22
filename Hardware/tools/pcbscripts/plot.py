import pcbnew,wx,sys
# usage: plot.py x0 y0 x1 y1 scale out.png layers(comma) [pcbpath]
x0,y0,x1,y1,sc=map(float,sys.argv[1:6]); out=sys.argv[6]; layers=sys.argv[7].split(','); P=sys.argv[8] if len(sys.argv)>8 else 'A1/A1.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
app=wx.App(False); W=int((x1-x0)*sc); H=int((y1-y0)*sc)
bmp=wx.Bitmap(W,H); dc=wx.MemoryDC(bmp); dc.SetBackground(wx.Brush(wx.Colour(20,20,20))); dc.Clear()
gc=wx.GraphicsContext.Create(dc)
COL={'F.Cu':(220,50,50,170),'B.Cu':(60,120,255,170),'In1.Cu':(60,200,60,60),'In2.Cu':(200,160,40,90)}
def T(x,y): return ((x-x0)*sc,(y-y0)*sc)
def poly(ps,col):
    path=gc.CreatePath()
    for i in range(ps.OutlineCount()):
        o=ps.Outline(i)
        for k in range(o.PointCount()):
            p=o.CPoint(k); x,y=T(mm(p.x),mm(p.y))
            (path.MoveToPoint if k==0 else path.AddLineToPoint)(x,y)
        path.CloseSubpath()
        for h in range(ps.HoleCount(i)):
            o=ps.Hole(i,h)
            for k in range(o.PointCount()):
                p=o.CPoint(k); x,y=T(mm(p.x),mm(p.y))
                (path.MoveToPoint if k==0 else path.AddLineToPoint)(x,y)
            path.CloseSubpath()
    gc.SetBrush(wx.Brush(wx.Colour(*col))); gc.SetPen(wx.TRANSPARENT_PEN); gc.FillPath(path,wx.ODDEVEN_RULE)
for ln in layers:
    lid=b.GetLayerID(ln); col=COL.get(ln,(200,200,200,120))
    for z in b.Zones():
        if z.IsOnLayer(lid) and not z.GetIsRuleArea():
            c=list(col); c[3]=45; poly(z.GetFilledPolysList(lid),c)
    for t in b.GetTracks():
        if t.Type()==pcbnew.PCB_TRACE_T and t.GetLayer()==lid:
            gc.SetPen(wx.Pen(wx.Colour(*col),max(1,int(mm(t.GetWidth())*sc)))); s,e=t.GetStart(),t.GetEnd()
            a=T(mm(s.x),mm(s.y)); c2=T(mm(e.x),mm(e.y)); gc.StrokeLine(a[0],a[1],c2[0],c2[1])
    for p in b.GetPads():
        if p.IsOnLayer(lid):
            ps=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps,lid,0,pcbnew.FromMM(0.005),pcbnew.ERROR_INSIDE)
            c=list(col); c[3]=230; poly(ps,c)
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T:
        q=t.GetPosition(); x,y=T(mm(q.x),mm(q.y)); r=mm(t.GetWidth(pcbnew.F_Cu))/2*sc
        gc.SetBrush(wx.Brush(wx.Colour(230,230,230))); gc.SetPen(wx.TRANSPARENT_PEN); gc.DrawEllipse(x-r,y-r,2*r,2*r)
        r2=mm(t.GetDrillValue())/2*sc; gc.SetBrush(wx.Brush(wx.Colour(20,20,20))); gc.DrawEllipse(x-r2,y-r2,2*r2,2*r2)
# edge + grid labels
gc.SetPen(wx.Pen(wx.Colour(255,255,0),1))
for d in b.GetDrawings():
    if d.GetLayerName()=='Edge.Cuts' and d.GetShape()==pcbnew.SHAPE_T_SEGMENT:
        a=T(mm(d.GetStart().x),mm(d.GetStart().y)); c2=T(mm(d.GetEnd().x),mm(d.GetEnd().y)); gc.StrokeLine(*a,*c2)
dc.SetTextForeground(wx.Colour(255,255,255)); dc.SetFont(wx.Font(9,wx.FONTFAMILY_DEFAULT,wx.FONTSTYLE_NORMAL,wx.FONTWEIGHT_NORMAL))
import math
step=1 if (x1-x0)<25 else 5
for gx in range(math.ceil(x0),int(x1)+1):
    if gx%step==0:
        X=(gx-x0)*sc; dc.SetPen(wx.Pen(wx.Colour(70,70,70),1)); dc.DrawLine(int(X),0,int(X),H); dc.DrawText(str(gx),int(X)+1,0)
for gy in range(math.ceil(y0),int(y1)+1):
    if gy%step==0:
        Y=(gy-y0)*sc; dc.SetPen(wx.Pen(wx.Colour(70,70,70),1)); dc.DrawLine(0,int(Y),W,int(Y)); dc.DrawText(str(gy),0,int(Y)+1)
# footprint refs
dc.SetTextForeground(wx.Colour(255,255,120))
for f in b.GetFootprints():
    q=f.GetPosition(); X,Y=T(mm(q.x),mm(q.y))
    if 0<=X<W and 0<=Y<H: dc.DrawText(f.GetReference(),int(X),int(Y))
del gc; dc.SelectObject(wx.NullBitmap); bmp.SaveFile(out,wx.BITMAP_TYPE_PNG); print(out,W,H)
