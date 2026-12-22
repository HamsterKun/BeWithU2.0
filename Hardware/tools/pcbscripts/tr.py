import pcbnew,sys,re
b=pcbnew.LoadBoard(sys.argv[1]); mm=lambda v:round(pcbnew.ToMM(v),3)
pat=re.compile(sys.argv[2]); box=list(map(float,sys.argv[3].split(','))) if len(sys.argv)>3 else None
for t in b.GetTracks():
    n=t.GetNetname()
    if not pat.search(n): continue
    if t.Type()==pcbnew.PCB_VIA_T:
        q=t.GetPosition(); pts=[(mm(q.x),mm(q.y))]
    else: pts=[(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y))]
    if box and not any(box[0]<=x<=box[2] and box[1]<=y<=box[3] for x,y in pts): continue
    if t.Type()==pcbnew.PCB_VIA_T: print(n,'VIA',pts[0],mm(t.GetWidth(pcbnew.F_Cu)))
    else: print(n,t.GetLayerName(),pts[0],pts[1],mm(t.GetWidth()))
