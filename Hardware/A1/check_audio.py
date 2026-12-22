from pathlib import Path
from xml.etree import ElementTree as ET

def read(filename):
    data = ET.parse(Path(__file__).with_name(filename))
    nets = {(p.get('ref'),p.get('pin')):n.get('name')
            for n in data.findall('.//nets/net') for p in n}
    parts = {element.get('ref'):element for element in data.findall('./components/comp')}
    return nets,parts

baseline,_ = read('net-display.xml')
pins,parts = read('net.xml')
p4 = dict(zip(map(str,range(1,8)),
              ['AUD_MCLK','AUD_BCLK','AUD_LRCK','AUD_DOUT','AUD_DIN','PA_EN','USER_KEY_N']))
for pin,signal in p4.items():
    assert pins['U101',pin] == signal, (pin,pins['U101',pin])
camera_p4 = {('U101', str(pin)) for pin in (42, 43, 44, 45, 46, 47, 55, 56, 58)}
display_refs = {'J601', 'U601', 'U602', 'U603', 'U604', 'L601', 'D601', 'R601', 'R602', 'R603', 'R604',
                'C601', 'C602', 'C603', 'C604', 'C605', 'C606', 'C607', 'C608', 'C609', 'C610',
                'JP601', 'JP602', 'JP603', 'JP604', 'JP605', 'JP606', 'C135'}
for key,net in baseline.items():
    if key not in camera_p4 and key[0] not in display_refs and not key[0].startswith('TP6') and (key[0] != 'U101' or key[1] not in p4):
        assert pins.get(key) == net, (key,net,pins.get(key))

def check(ref, expected):
    assert set(expected) == {p for r,p in pins if r==ref}, ref
    for pin,net in expected.items():
        actual = pins[ref,pin]
        assert actual.split('/')[-1] == net if net else actual.startswith('unconnected-'), (ref,pin,actual,net)

def ordered(values):
    return {str(i):v for i,v in enumerate(values,1)}

check('U701', ordered(['I2C_SCL','AUD_MCLK','3V3_SYS','3V3_SYS','GND','AUD_BCLK','AUD_DIN','AUD_LRCK',
                        'AUD_DOUT','GND','AUD_A2V8','AUD_OUT_P','AUD_OUT_N','AUD_DACREF','AUD_ADCREF','AUD_VMID',
                        'AUD_MIC_N','AUD_MIC_P','I2C_SDA','AUD_CE','GND']))
check('U702',ordered(['PA_CTRL','PA_BYPASS','PA_IN_P','PA_IN_N','PA_OUT_N','VSYS','GND','PA_OUT_P']))
check('U703',ordered(['3V3_SYS','GND','3V3_SYS',None,'AUD_A2V8']))
check('MK701',ordered(['GND','GND','GND','MIC_OUT','GND','AUD_A2V8']))
check('R701',ordered(['AUD_CE','GND']))
check('R702',ordered(['3V3_SYS','USER_KEY_N']))
check('R703',ordered(['PA_CTRL','GND']))
check('R710',ordered(['PA_EN','PA_CTRL']))
check('R704',ordered(['MIC_OUT','MIC_AC_P']))
check('R705',ordered(['GND','MIC_AC_N']))
check('C708',ordered(['MIC_AC_P','AUD_MIC_P']))
check('C709',ordered(['MIC_AC_N','AUD_MIC_N']))
check('C710',ordered(['AUD_OUT_P','PA_AC_P']))
check('C711',ordered(['AUD_OUT_N','PA_AC_N']))
check('R706',ordered(['PA_AC_P','PA_IN_P']))
check('R707',ordered(['PA_AC_N','PA_IN_N']))
check('R708',ordered(['PA_OUT_P','SPK_P']))
check('R709',ordered(['PA_OUT_N','SPK_N']))
check('J701', {'1': 'SPK_P', '2': 'SPK_N', 'MP': 'GND'})
check('SW701',ordered(['GND','USER_KEY_N','GND',None,None]))
check('C717',ordered(['USER_KEY_N','GND']))
assert pins['U702','6']=='/Power/VSYS'
assert [parts[r].findtext("fields/field[@name='LCSC']") for r in ['U701','U702','MK701','SW701']]==['C962342','C189961','C50275762','C49234141']
print('Audio net check OK: P4 audio pins, codec, microphone, amplifier, speaker and key checked.')
