import pcbnew as p,math
from pathlib import Path
from collections import defaultdict,Counter
b=p.LoadBoard(str(Path(__file__).resolve().with_name('A1.kicad_pcb')))
z=next(q for q in b.Zones() if q.GetNetname()=='/GND' and q.IsOnLayer(p.In1_Cu))
plane=z.GetFilledPolysList(p.In1_Cu)
lengths=defaultdict(float)
pins=defaultdict(Counter)
holes=[]
for t in b.GetTracks():
 n=t.GetNetname().split('/')[-1]
 if n not in ('SD_CLK','SD_CMD','SD_D0','SD_D1','SD_D2','SD_D3'):continue
 assert not isinstance(t,p.PCB_VIA) and t.GetLayer()==p.F_Cu and t.GetWidth()==200000
 a,c=tuple(t.GetStart()),tuple(t.GetEnd())
 pins[n].update([a,c])
 d=math.dist(a,c)
 lengths[n]+=d/1e6
 m=math.ceil(d/50000)
 for j in range(m+1):
  for w in (-100000,0,100000):
   x=round(a[0]+(c[0]-a[0])*j/m-(c[1]-a[1])*w/d)
   y=round(a[1]+(c[1]-a[1])*j/m+(c[0]-a[0])*w/d)
   if not plane.Contains(p.VECTOR2I(x,y)):holes.append((n,x,y))
assert len(lengths)==6
for n,l in sorted(lengths.items()):
 ends={tuple(a.GetPosition()) for f in b.GetFootprints() for a in f.Pads() if f.GetReference() in ('U101','U201') and a.GetNetname().endswith('/'+n)}
 assert len(ends)==2 and ends=={q for q,k in pins[n].items() if k==1} and max(pins[n].values())==2
 delta=l-lengths['SD_CLK']
 print(n,round(l,5),round(delta,5))
 assert abs(delta)<=1.27 and l<50.8
print('In1 missing samples:',len(holes),holes[:3])
assert not holes
