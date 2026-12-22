"""BOM 完整性检查：网表 ↔ A1-draft.csv ↔ A1-jlc-bom.csv ↔ ../A1-LCSC.csv。先导出最新 net.xml。
用法：python check_bom.py [采购表路径]"""
import csv, sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

here = Path(__file__).parent
lcsc_csv = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / 'A1-LCSC.csv'
rows = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig', newline='')))
parts = {}
for c in ET.parse(here / 'net.xml').findall('./components/comp'):
    props = {p.get('name') for p in c.findall('property')}
    if props & {'exclude_from_bom', 'dnp'}: continue
    code = next((f.text or '' for f in c.findall('fields/field') if f.get('name') == 'LCSC'), '')
    parts[c.get('ref')] = (c.findtext('value'), c.findtext('footprint'), code)
missing = [r for r, p in parts.items() if not p[2]]
assert not missing, ('缺立创编号', missing)
draft = {r['Reference']: (r['Value'], r['Footprint'], r['LCSC']) for r in rows(here / 'A1-draft.csv')}
assert draft == parts, ('A1-draft.csv 与网表不一致', sorted(r for r in draft.keys() | parts.keys() if draft.get(r) != parts.get(r)))
jlc = {}
for row in rows(here / 'A1-jlc-bom.csv'):
    for r in row['Designator'].split(','):
        assert r not in jlc, ('位号重复', r)
        jlc[r] = row['LCSC Part #']
assert jlc == {r: p[2] for r, p in parts.items()}, 'A1-jlc-bom.csv 与网表不一致'
need = Counter(p[2] for p in parts.values())
buy = [r for r in rows(lcsc_csv) if r['状态'] not in ('备选', '未采用')]
codes = [r['立创编号'] for r in buy]
assert len(codes) == len(set(codes)), ('采购表编号重复', [c for c in codes if codes.count(c) > 1])
assert {r['立创编号']: int(r['单板用量']) for r in buy} == need, '采购表用量与网表不一致'
print('BOM OK:', len(parts), '个贴装器件,', len(need), '种料号')
