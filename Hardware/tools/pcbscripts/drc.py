import json,sys,subprocess,collections
pcb=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else 'drc.json'
subprocess.run([r'D:\KiCad\bin\kicad-cli.exe','pcb','drc','--refill-zones','--schematic-parity','--all-track-errors','--format','json','-o',out,pcb],capture_output=True)
d=json.load(open(out,encoding='utf8'))
c=collections.Counter()
for v in d['violations']:
    c[v['type']]+=1
print('viol',dict(c)); print('unconnected',len(d['unconnected_items']),'parity',len(d['schematic_parity']))
show=sys.argv[3] if len(sys.argv)>3 else 'all'
for v in d['violations']:
    if show!='all' and v['type'] not in show.split(','): continue
    its=' | '.join('%s @(%.2f,%.2f)'%(i['description'][:70],i['pos']['x'],i['pos']['y']) for i in v['items'])
    print(v['type'],v.get('severity'),':',v['description'][:60],'::',its)
if 'U' in sys.argv[4:]:
    for v in d['unconnected_items']:
        print('UNC',' | '.join('%s @(%.2f,%.2f)'%(i['description'][:60],i['pos']['x'],i['pos']['y']) for i in v['items']))
