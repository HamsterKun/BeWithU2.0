"""从 KiCad 板导出嘉立创坐标文件（mm，板图绝对坐标，与 kicad-cli 默认 Gerber 原点一致）。
用法：D:\\KiCad\\bin\\python.exe make_cpl.py <A1.kicad_pcb> <输出 csv>
rotations.csv 记录每个“立创编号 + 封装”相对嘉立创 0° 的修正。换料或换封装后先补表，否则脚本报错。"""
import csv, math, sys
from pathlib import Path
import pcbnew
pcb, out = sys.argv[1:3]
tab = {(r['立创编号'], r['封装']): r for r in csv.DictReader(open(Path(__file__).with_name('rotations.csv'), encoding='utf-8-sig'))}
rows = []
for f in pcbnew.LoadBoard(pcb).GetFootprints():
    if f.IsDNP() or f.IsExcludedFromPosFiles() or f.IsExcludedFromBOM(): continue
    ref = f.GetReference(); key = (f.GetFieldText('LCSC'), f.GetFPIDAsString())
    if key not in tab: raise SystemExit('rotations.csv 缺 %s %s' % (ref, key))
    if f.GetLayer() != pcbnew.F_Cu: raise SystemExit('%s 在底面，修正规则未覆盖' % ref)
    t = tab[key]; r = f.GetOrientationDegrees(); a = math.radians(r); dx, dy = float(t['原点偏移X']), float(t['原点偏移Y'])
    x = pcbnew.ToMM(f.GetPosition().x) + dx * math.cos(a) + dy * math.sin(a)
    y = pcbnew.ToMM(f.GetPosition().y) - dx * math.sin(a) + dy * math.cos(a)
    rows.append([ref, '%.4f' % x, '%.4f' % -y, 'Top', '%g' % (round(r + float(t['旋转修正']), 2) % 360)])
rows.sort(key=lambda q: (q[0].rstrip('0123456789'), int(q[0][len(q[0].rstrip('0123456789')):])))
with open(out, 'w', encoding='utf-8-sig', newline='') as h:
    w = csv.writer(h, lineterminator='\n'); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation']); w.writerows(rows)
print('坐标文件', len(rows), '个器件 →', out)
