import pcbnew,sys
b=pcbnew.LoadBoard(r'A1/A1.kicad_pcb')
mm=pcbnew.ToMM
x0,y0,x1,y1=map(float,sys.argv[1:5]); L=sys.argv[5].split(',')
def inb(x,y): return x0<=x<=x1 and y0<=y<=y1
for t in b.GetTracks():
    s,e=t.GetStart(),t.GetEnd()
    if t.Type()==pcbnew.PCB_VIA_T:
        if inb(mm(s.x),mm(s.y)): print('VIA',t.GetNetname(),round(mm(s.x),3),round(mm(s.y),3),mm(t.GetWidth(pcbnew.F_Cu)))
    elif t.GetLayerName() in L and (inb(mm(s.x),mm(s.y)) or inb(mm(e.x),mm(e.y))):
        print(t.GetLayerName(),t.GetNetname(),round(mm(s.x),3),round(mm(s.y),3),'->',round(mm(e.x),3),round(mm(e.y),3),'w',mm(t.GetWidth()))
for f in b.GetFootprints():
    for p in f.Pads():
        q=p.GetPosition()
        if inb(mm(q.x),mm(q.y)) and any(p.IsOnLayer(b.GetLayerID(l)) for l in L) and f.GetReference()!='U101':
            bb=p.GetBoundingBox(); print('PAD',f.GetReference(),p.GetNumber(),p.GetNetname(),round(mm(q.x),3),round(mm(q.y),3),'bb',round(mm(bb.GetLeft()),3),round(mm(bb.GetTop()),3),round(mm(bb.GetRight()),3),round(mm(bb.GetBottom()),3))
