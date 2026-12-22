"""反向验证：按坐标文件把立创官方封装摆回板上，检查焊盘是否重合。
需先把官方封装 SVG 存到当前目录 svg/C编号.svg。用法：python back_check.py <pcb> <cpl csv>"""
import csv,math,os,sys,pcbnew
from footprint_fit import off
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM; C={r['Designator']:r for r in csv.DictReader(open(sys.argv[2],encoding='utf-8-sig'))}
bad=[];n=0;skip=[];W=0
for r,c in C.items():
    f=b.FindFootprintByReference(r); lc=f.GetFieldText('LCSC')
    if not os.path.exists(f'svg/{lc}.svg'): skip.append(r); continue
    a=math.radians(float(c['Rotation'])); X,Y=float(c['Mid X']),-float(c['Mid Y']); n+=1
    PP=[(q.GetNumber(),mm(q.GetPosition().x),mm(q.GetPosition().y),q) for q in f.Pads()]
    for num,x,y,w,h in off(lc)[0]:
        px,py=X+x*math.cos(a)+y*math.sin(a),Y-x*math.sin(a)+y*math.cos(a)
        hit=[p for p in PP if p[3].HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(px),pcbnew.FromMM(py)))]
        W=max(W,min(math.hypot(p[1]-px,p[2]-py) for p in PP))
        if not hit: bad.append((r,num,'no pad under',round(px,2),round(py,2)))
        elif num in {p[0] for p in PP} and num not in {p[0] for p in hit}: bad.append((r,num,'lands on',hit[0][0]))
print('checked',n,'skipped',skip,'worst centre error %.2f'%W); s={}
for x in bad: s.setdefault(x[0],[]).append(x[1:])
for k,v in s.items(): print(k,len(v),v[:4])
