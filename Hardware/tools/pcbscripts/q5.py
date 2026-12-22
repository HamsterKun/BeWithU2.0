import pcbnew,sys
b=pcbnew.LoadBoard(r'A1/A1.kicad_pcb')
mm=pcbnew.ToMM
for t in b.GetTracks():
    n=t.GetNetname()
    if any(k==n.split('/')[-1] for k in sys.argv[1:]):
        s,e=t.GetStart(),t.GetEnd()
        if t.Type()==pcbnew.PCB_VIA_T: print(n,'VIA',round(mm(s.x),3),round(mm(s.y),3))
        else: print(n,t.GetLayerName(),round(mm(s.x),3),round(mm(s.y),3),'->',round(mm(e.x),3),round(mm(e.y),3),mm(t.GetWidth()))
