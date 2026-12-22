from pathlib import Path
from xml.etree import ElementTree as ET

xml = ET.parse(Path(__file__).with_name('net.xml'))
pins = {(p.get('ref'), p.get('pin')): n.get('name') for n in xml.findall('.//nets/net') for p in n}
parts = {p.get('ref'): p for p in xml.findall('./components/comp')}

def short(name): return name.split('/')[-1]

def check(ref, expected):
    assert set(expected) == {pin for r, pin in pins if r == ref}, (ref, sorted(pin for r, pin in pins if r == ref))
    for pin, net in expected.items():
        actual = pins[ref, pin]
        if net is None:
            assert actual.startswith('unconnected-'), (ref, pin, actual)
        else:
            assert short(actual) == net, (ref, pin, actual, net)

# P4 侧：55/56 空脚，58 改 BL_PWM
assert pins['U101', '55'].startswith('unconnected-')
assert pins['U101', '56'].startswith('unconnected-')
assert short(pins['U101', '58']) == 'BL_PWM'

# J601 屏座，AIBox 接法
j = {str(i): None for i in range(1, 31)}
j.update({'1': 'LCD_LEDA', '2': 'LCD_LEDK', '3': 'LCD_LEDK', '4': 'LCD_3V3', '5': 'LCD_3V3', '6': 'LCD_RST',
          '9': 'GND', '10': 'LCD_D0P', '11': 'LCD_D0N', '12': 'GND', '13': 'LCD_D1P', '14': 'LCD_D1N', '15': 'GND',
          '16': 'LCD_CLKP', '17': 'LCD_CLKN', '18': 'GND', '21': 'GND', '24': 'GND',
          '25': 'TP_INT', '26': 'TP_SDA', '27': 'TP_SCL', '28': 'TP_RST', '29': 'LCD_3V3', '30': 'LCD_3V3', 'MP': 'GND'})
check('J601', j)
assert parts['J601'].findtext('footprint') == 'A1Core:FPC_0.5mm_30P_SHOUHAN_H1.5'
assert parts['J601'].find("fields/field[@name='LCSC']").text == 'C53282310'

# 电源开关、扩展器、电平转换、背光
check('U601', {'1': '3V3_SYS', '2': 'GND', '3': 'LCD_PWR_EN', '4': 'LCD_CT', '5': 'LCD_QOD', '6': 'LCD_3V3'})
check('U602', {'1': 'GND', '2': 'GND', '3': 'GND', '4': 'LCD_PWR_EN', '5': 'LCD_RST', '6': 'TP_RST', '7': 'TP_INT', '8': 'GND',
               '9': 'CAM_PWR_EN', '10': None, '11': None, '12': None, '13': None,
               '14': 'I2C_SCL', '15': 'I2C_SDA', '16': '3V3_SYS'})
check('U603', {'1': 'I2C_SDA', '2': 'GND', '3': 'LCD_3V3', '4': 'TP_SDA', '5': 'TP_SCL', '6': 'LCD_3V3', '7': '3V3_SYS', '8': 'I2C_SCL'})
check('U604', {'1': 'BL_SW', '2': 'GND', '3': 'LCD_LEDK', '4': 'BL_PWM', '5': 'VSYS'})
check('L601', {'1': 'VSYS', '2': 'BL_SW'})
check('D601', {'1': 'LCD_LEDA', '2': 'BL_SW'})
for ref, n1, n2 in [('R601', 'LCD_PWR_EN', 'GND'), ('R602', 'BL_PWM', 'GND'),
                    ('R603', 'LCD_LEDK', 'GND'), ('R604', 'LCD_QOD', 'LCD_3V3'),
                    ('R605', 'LCD_RST', 'GND'), ('R606', 'TP_RST', 'GND'),
                    ('R607', 'TP_INT', 'LCD_3V3')]:
    check(ref, {'1': n1, '2': n2})
for ref, n1, n2 in [('C601', '3V3_SYS', 'GND'), ('C602', 'LCD_3V3', 'GND'), ('C603', 'LCD_3V3', 'GND'),
                    ('C604', 'LCD_CT', 'GND'), ('C605', '3V3_SYS', 'GND'), ('C606', '3V3_SYS', 'GND'),
                    ('C607', 'LCD_3V3', 'GND'), ('C608', 'VSYS', 'GND'), ('C609', 'LCD_LEDA', 'GND'),
                    ('C610', 'LCD_LEDA', 'GND'), ('C611', 'LCD_3V3', 'GND')]:
    check(ref, {'1': n1, '2': n2})

for ref, fp, lcsc in [
    ('U601', 'Package_TO_SOT_SMD:SOT-23-6', 'C131941'),
    ('U602', 'Package_SO:TSSOP-16_4.4x5mm_P0.65mm', 'C783615'),
    ('U603', 'Package_SO:VSSOP-8_2.3x2mm_P0.5mm', 'C840107'),
    ('U604', 'Package_TO_SOT_SMD:SOT-353_SC-70-5', 'C71045'),
    ('L601', 'A1Core:L_SMMS0420', 'C133195'),
    ('D601', 'Diode_SMD:D_SMA', 'C22368709'),
]:
    assert parts[ref].findtext('footprint') == fp, (ref, parts[ref].findtext('footprint'))
    assert parts[ref].find("fields/field[@name='LCSC']").text == lcsc, ref

for ref, value, lcsc, dnp in [
    ('R605', '4.7k', 'C25900', False),
    ('R606', '4.7k', 'C25900', False),
    ('R607', '100k', 'C25741', True),
    ('C611', '100n', 'C1525', False),
]:
    assert parts[ref].findtext('value') == value, ref
    assert parts[ref].find("fields/field[@name='LCSC']").text == lcsc, ref
    assert (parts[ref].find("property[@name='dnp']") is not None) == dnp, ref

old = {'LCD_VCI', 'LCD_IOVCC', 'LCD_1V8_RAW', 'LCD_K1', 'LCD_K2', 'BL_FB', 'BL_BOOST', 'LCD_TE', 'LCD_FPC_PWM',
       'TP_INT_LCD', 'TP_SDA_LCD', 'TP_SCL_LCD', 'TP_RST_LCD', 'VCI_2V8', 'VCI_SW_3V3'}
assert not any(short(n) in old for n in pins.values()), sorted({short(n) for n in pins.values()} & old)
assert not any(r.startswith('JP6') for r in parts), 'old Display draft jumpers remain'
print('Display OK: AIBox 30-pin J601, U601-U604, backlight, reset pull-downs, optional touch interrupt pull-up, local bypass.')
