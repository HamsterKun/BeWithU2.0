import json,re,math,os,sys
F=json.load(open('fps.json')); U=0.254
def off(c):
    s=open(f'svg/{c}.svg',encoding='utf8').read(); m=re.search(r'<g c_origin="([-\d.]+),([-\d.]+)" c_para="([^"]*)"',s)
    ox,oy=float(m[1]),float(m[2]); P=[]
    for t in re.finditer(r'<g c_partid="part_pad"([^>]*)>',s):
        a=dict(re.findall(r'([\w]+)\s*="([^"]*)"',t[1])); x,y=map(float,a['c_origin'].split(','))
        P.append((a['number'],(x-ox)*U,(y-oy)*U,float(a['c_width'])*U,float(a['c_height'])*U))
    pk=re.search(r'package`([^`]*)',m[3]); return P,(pk[1] if pk else '')
def rot(x,y,d):  # CCW on screen, y down
    a=math.radians(d); return x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a)
def fit(ours,offi):
    from collections import defaultdict
    A=defaultdict(list);B=defaultdict(list)
    for n,x,y,*_ in ours: A[n].append((x,y))
    for n,x,y,*_ in offi: B[n].append((x,y))
    K=[n for n in A if len(A[n])==1 and len(B.get(n,()))==1]
    out=[]
    for d in(0,90,180,270):
        if len(K)<2: break
        q=[(A[n][0],rot(*B[n][0],d)) for n in K]
        dx=sum(a[0]-b[0] for a,b in q)/len(q); dy=sum(a[1]-b[1] for a,b in q)/len(q)
        out.append((max(math.hypot(a[0]-b[0]-dx,a[1]-b[1]-dy) for a,b in q),d,round(dx,2),round(dy,2)))
    return sorted(out),len(K),len(A),len(B)
if __name__=='__main__':
    G={}
    for r,o in F.items():
        if o['lc'] and r!='R607': G.setdefault((o['lc'],o['fp']),[]).append(r)
    res={}
    for (c,fp),R in sorted(G.items(),key=lambda x:x[1][0]):
        if not os.path.exists(f'svg/{c}.svg'): print('NOSVG',c,R); continue
        P,pk=off(c); f,k,a,b=fit(F[R[0]]['pads'],P); res[c+'|'+fp]=dict(refs=R,fit=f[:2],pk=pk)
        amb='AMBIG' if len(f)>1 and f[1][0]-f[0][0]<.15 else ''
        rc=R[0][0] in 'RC' and R[0]!='C714'
        flag='' if f and f[0][0]<.35 and not amb else '  <<<'
        if not rc or flag or (f and f[0][1]): print(c,fp.split(':')[-1][:34],'|',pk[:40],'|',R[:4],'k',k,a,b,'best',[round(v,2) for v in f[0]] if f else None,'2nd',round(f[1][0],2) if len(f)>1 else '',amb,flag)
    json.dump(res,open('fit.json','w'))
