import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM
for f in b.GetFootprints():
    if f.GetReference() in sys.argv[2].split(','):
        print('FP',f.GetReference(),f.GetValue(),round(mm(f.GetPosition().x),3),round(mm(f.GetPosition().y),3),f.GetOrientationDegrees(),f.GetFPIDAsString())
        for p in f.Pads():
            if len(sys.argv)>3 and p.GetNumber() not in sys.argv[3].split(','): continue
            q=p.GetPosition(); bb=p.GetBoundingBox()
            print('  ',p.GetNumber(),p.GetNetname(),round(mm(q.x),3),round(mm(q.y),3),'bb',round(mm(bb.GetLeft()),3),round(mm(bb.GetTop()),3),round(mm(bb.GetRight()),3),round(mm(bb.GetBottom()),3))
