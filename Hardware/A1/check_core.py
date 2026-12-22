from pathlib import Path
import xml.etree.ElementTree as ET
nets = ET.parse(Path(__file__).with_name('net.xml')).findall('.//nets/net')
pins={(p.get('ref'),int(p.get('pin')) if p.get('pin').isdigit() else p.get('pin')):n.get('name').split('/')[-1] for n in nets for p in n}
expected={
'3V3_SYS':[9,21,62,75,77,85,96,101], 'VDD_HP':[26,76,91], 'HP_54':[54], 'GND':[105],
'VDD_FLASH':[30,71], 'PSRAM_1V8':[59,67,72], 'MIPI_2V5':[41,73],
'VDD_BAT':[102], 'XTAL_P':[100], 'XTAL_N':[99], 'CHIP_PU':[103], 'EN_DCDC':[79], 'FB_DCDC':[78],
'DSI_REXT':[34], 'CSI_REXT':[48], 'BOOT35':[66], 'UART0_TX':[69], 'UART0_RX':[70],
'I2C_SDA':[65], 'I2C_SCL':[64], 'IMU_INT1':[63],
'SPI_CS':[27], 'SPI_Q':[28], 'SPI_WP':[29], 'SPI_HD':[31], 'SPI_CK':[32], 'SPI_D':[33]}
expected.update({'SD_D0': [18], 'SD_D1': [17], 'SD_D2': [16], 'SD_D3': [15], 'SD_CLK': [19], 'SD_CMD': [20], 'WLAN_EN': [104]})
expected.update({'TF_D0':[80], 'TF_D1':[81], 'TF_D2':[82], 'TF_D3':[83], 'TF_CLK':[84], 'TF_CMD':[86], 'TF_PWR_EN':[87], 'TF_CD':[88]})
expected.update({'CHG_INT':[13], 'PWR_KEY':[14], 'VSYS_ADC':[22], 'CC1_ADC':[23], 'CC2_ADC':[24], 'USB_DN':[52], 'USB_DP':[53]})
expected.update({
    'AUD_MCLK': [1], 'AUD_BCLK': [2], 'AUD_LRCK': [3], 'AUD_DOUT': [4],
    'AUD_DIN': [5], 'PA_EN': [6], 'USER_KEY_N': [7],
    'LCD_D1P': [35], 'LCD_D1N': [36], 'LCD_CLKN': [37], 'LCD_CLKP': [38],
    'LCD_D0P': [39], 'LCD_D0N': [40], 'BL_PWM': [58],
    'CSI_D0N': [42], 'CSI_D0P': [43], 'CSI_CLKP': [44], 'CSI_CLKN': [45],
    'CSI_D1N': [46], 'CSI_D1P': [47],
})
used={i:n for n,seq in expected.items() for i in seq}
for i in range(1,106):
    n=pins['U101',i]
    if i in used: assert n==used[i],(i,n)
    else: assert 'unconnected-' in next(t.get('name') for t in nets if any(p.get('ref')=='U101' and p.get('pin')==str(i) for p in t)),(i,n)
for r,names in [('U103','F_CS F_Q F_WP GND F_D F_CK F_HD VDD_FLASH'),('U102','EN_DCDC GND SW_HP 3V3_SYS FB_DCDC'),('Y101','XIN GND XOUT GND'),('R101','VDD_HP FB_DCDC'),('R102','FB_DCDC GND'),('C103','VDD_HP FB_DCDC'),('L101','SW_HP VDD_HP'),('R118','VDD_HP HP_54'),('SW101','CHIP_PU GND'),('SW102','BOOT35 GND')]:
    for i,n in enumerate(names.split(),1):assert pins[r,i]==n,(r,i,n)
for i,name in enumerate('CS Q WP HD CK D'.split(),103):
    assert pins['R'+str(i),1]=='SPI_'+name and pins['R'+str(i),2]=='F_'+name
for i,n in [(4,'IMU_INT1'),(13,'I2C_SCL'),(14,'I2C_SDA')]:assert pins['U301',i]==n
for j801_pin, resistor, lane in [
    (3, 'R807', 'D1N'), (4, 'R808', 'D1P'), (6, 'R809', 'CLKN'),
    (7, 'R810', 'CLKP'), (9, 'R811', 'D0N'), (10, 'R812', 'D0P'),
]:
    camera_net = 'CAM_CSI_' + lane
    assert pins['J801', j801_pin] == pins[resistor, 1] == camera_net
    assert pins[resistor, 2] == 'CSI_' + lane
for pin, net in {
    5: 'GND', 8: 'GND', 13: 'GND', 14: 'CAM_MCLK', 15: 'GND', 16: 'CAM_DOVDD',
    17: 'CAM_RST_N', 19: 'GND', 20: 'CAM_SDA', 21: 'CAM_SCL', 22: 'GND',
    23: 'CAM_AVDD', 24: 'CAM_AVDD', 'MP': 'GND',
}.items():
    assert pins['J801', pin] == net, (pin, net)
assert pins['U803', 3] == pins['U803', 6] == 'CAM_DOVDD'
for i,n in {1: 'GND', 3: '3V3_SYS', 8: 'C6_EN', 22: 'C6_IO8', 23: 'C6_BOOT', 30: 'C6_RX', 31: 'C6_TX', 24: 'SD_CMD', 25: 'SD_CLK', 26: 'SD_D0', 27: 'SD_D1', 28: 'SD_D2', 29: 'SD_D3'}.items():assert pins['U201',i]==n,(i,n)
for i in [1,2,11,14,*range(36,54)]:assert pins['U201',i]=='GND'
comps={c.get('ref'):c for c in ET.parse(Path(__file__).with_name('net.xml')).findall('.//components/comp')}
for r in ('R114','R119','C134','C138','C139','C140','C135'): assert r not in comps,('removed',r)
for r in 'C109 C111 C114 C122 C129 C131 C136'.split()+'C125 C128 C130 C132 C133 C137'.split()+['R110','R111']:
    assert comps[r].findtext('footprint').endswith('_0402_1005Metric'),r
assert comps['R116'].findtext('footprint').endswith('R_0603_1608Metric') and comps['R116'].find("fields/field[@name='LCSC']").text=='C23040'
assert comps['R115'].findtext('footprint').endswith('R_0402_1005Metric') and comps['R115'].find("fields/field[@name='LCSC']").text=='C43251'
# Pin order and sourcing snapshot for the power sheet. '-' means explicit NC.
power = {
    'J401': ('HC-TYPE-C-16P-01A', 'C2894897', {'A1': 'GND', 'A4': 'VBUS', 'A5': 'CC1', 'A6': 'USB_DP', 'A7': 'USB_DN', 'A8': '-', 'A9': 'VBUS', 'A12': 'GND', 'SH': 'GND', 'B1': 'GND', 'B4': 'VBUS', 'B5': 'CC2', 'B6': 'USB_DP', 'B7': 'USB_DN', 'B8': '-', 'B9': 'VBUS', 'B12': 'GND'}),
    'U403': ('USBLC6-2SC6', 'C7519', {'1': 'USB_DN', '2': 'GND', '3': 'USB_DP', '4': 'USB_DP', '5': 'VBUS', '6': 'USB_DN'}),
    'F401': ('PTC 2A', 'C261957', {'1': 'VBUS', '2': 'VBUS_IN'}),
    'U401': ('BQ25619RTWR', 'C2864534', {'1': 'VBUS_IN', '2': 'PSEL', '3': '-', '4': 'STAT', '5': 'I2C_SCL', '6': 'I2C_SDA', '7': 'CHG_INT', '8': '-', '9': 'GND', '10': 'BATSNS', '11': 'TS', '12': 'QON', '13': 'BAT', '14': 'BAT', '15': 'VSYS', '16': 'VSYS', '17': 'GND', '18': 'GND', '19': 'SW_CHG', '20': 'SW_CHG', '21': 'BTST', '22': 'REGN', '23': 'PMID', '24': 'VBUS_IN', '25': 'GND'}),
    'U402': ('TPS63802DLAR', 'C2845237', {'1': 'VSYS', '2': 'GND', '3': 'GND', '4': 'FB_SYS', '5': '-', '6': '3V3_SYS', '7': 'BB_L2', '8': 'GND', '9': 'BB_L1', '10': 'VSYS'}),
    'J402': ('S3B-XH-SM4-TB', 'C5306495', {'1': 'BAT', '2': 'TS', '3': 'GND', 'MP': '-'}),
    'SW401': ('HX-3x4-CA-2.5N', 'C49234141', {'1': 'GND', '2': 'QON', '3': 'GND', '4': '-', '5': '-'}),
    'D401': ('1N5819WS', 'C191023', {'1': 'QON', '2': 'PWR_KEY'}),
    'D402': ('GREEN', 'C2986059', {'1': 'STAT', '2': 'LED_A'}),
    'R401': ('5k1', 'C25905', {'1': 'CC1', '2': 'GND'}),
    'R402': ('5k1', 'C25905', {'1': 'CC2', '2': 'GND'}),
    'R403': ('100k', 'C25741', {'1': 'CC1', '2': 'CC1_ADC'}),
    'R404': ('100k', 'C25741', {'1': 'CC2', '2': 'CC2_ADC'}),
    'R405': ('100k', 'C25741', {'1': 'VSYS', '2': 'VSYS_ADC'}),
    'R406': ('100k', 'C25741', {'1': 'VSYS_ADC', '2': 'GND'}),
    'R407': ('10k', 'C25744', {'1': 'REGN', '2': 'PSEL'}),
    'R408': ('10k', 'C25744', {'1': '3V3_SYS', '2': 'CHG_INT'}),
    'R409': ('5k6', 'C25908', {'1': 'REGN', '2': 'TS'}),
    'R410': ('33k', 'C25779', {'1': 'TS', '2': 'GND'}),
    'R411': ('10k', 'C25744', {'1': '3V3_SYS', '2': 'PWR_KEY'}),
    'R412': ('1k', 'C11702', {'1': 'REGN', '2': 'LED_A'}),
    'R413': ('100k', 'C25741', {'1': '3V3_SYS', '2': 'FB_SYS'}),
    'R414': ('18k', 'C25762', {'1': 'FB_SYS', '2': 'GND'}),
    'R415': ('0R', 'C17168', {'1': 'BAT', '2': 'BATSNS'}),
    'C401': ('1n', 'C1523', {'1': 'CC1_ADC', '2': 'GND'}),
    'C402': ('1n', 'C1523', {'1': 'CC2_ADC', '2': 'GND'}),
    'C403': ('100n', 'C1525', {'1': 'VSYS_ADC', '2': 'GND'}),
    'C404': ('1u', 'C15849', {'1': 'VBUS_IN', '2': 'GND'}),
    'C405': ('10u', 'C15850', {'1': 'PMID', '2': 'GND'}),
    'C406': ('4u7', 'C19666', {'1': 'REGN', '2': 'GND'}),
    'C407': ('47n', 'C1622', {'1': 'BTST', '2': 'SW_CHG'}),
    'C408': ('10u', 'C15850', {'1': 'BAT', '2': 'GND'}),
    'C409': ('10u', 'C15850', {'1': 'VSYS', '2': 'GND'}),
    'C410': ('10u', 'C15850', {'1': 'VSYS', '2': 'GND'}),
    'C411': ('10u', 'C15850', {'1': 'VSYS', '2': 'GND'}),
    'C412': ('22u', 'C45783', {'1': '3V3_SYS', '2': 'GND'}),
    'C413': ('22u', 'C45783', {'1': '3V3_SYS', '2': 'GND'}),
    'L401': ('1uH', 'C5159968', {'1': 'SW_CHG', '2': 'VSYS'}),
    'L402': ('470nH', 'C3002536', {'1': 'BB_L1', '2': 'BB_L2'}),
}
# microSD sheet (A1.09): slot-0 IOMUX pins, card power switch, pull-ups.
storage = {
    'J501': ('TF-01A', 'C91145', {'1': 'TF_D2', '2': 'TF_D3', '3': 'TF_CMD', '4': 'TF_VDD', '5': 'TF_CLK', '6': 'GND', '7': 'TF_D0', '8': 'TF_D1', '9': 'TF_CD', 'SH': 'GND'}),
    'Q501': ('AO3401A', 'C15127', {'1': 'TF_PWR_G', '2': '3V3_SYS', '3': 'TF_VDD'}),
    'R501': ('10k', 'C25744', {'1': 'TF_PWR_EN', '2': 'TF_PWR_G'}),
    'R502': ('100k', 'C25741', {'1': '3V3_SYS', '2': 'TF_PWR_G'}),
    'C501': ('10n', 'C15195', {'1': '3V3_SYS', '2': 'TF_PWR_G'}),
    'C502': ('10u', 'C19702', {'1': 'TF_VDD', '2': 'GND'}),
    'C503': ('100n', 'C1525', {'1': 'TF_VDD', '2': 'GND'}),
    'R503': ('10k', 'C25744', {'1': 'TF_VDD', '2': 'TF_CMD'}),
    'R504': ('10k', 'C25744', {'1': 'TF_VDD', '2': 'TF_D0'}),
    'R505': ('10k', 'C25744', {'1': 'TF_VDD', '2': 'TF_D1'}),
    'R506': ('10k', 'C25744', {'1': 'TF_VDD', '2': 'TF_D2'}),
    'R507': ('10k', 'C25744', {'1': 'TF_VDD', '2': 'TF_D3'}),
    'R508': ('10k', 'C25744', {'1': '3V3_SYS', '2': 'TF_CD'}),
}
assert comps['J501'].findtext('footprint')=='A1Core:TF-01A'
raw={(p.get('ref'),p.get('pin')):n.get('name') for n in nets for p in n}
for r,(value,lc,conn) in {**power, **storage}.items():
    assert comps[r].findtext('value')==value,r
    assert comps[r].find("fields/field[@name='LCSC']").text==lc,r
    assert set(conn)=={pin for ref,pin in raw if ref==r},r
    for pin,name in conn.items():
        actual=raw[r,pin]
        assert (actual.startswith('unconnected-') if name=='-' else actual.split('/')[-1]==name), (r,pin,name,actual)
print('A1 net check OK',len(used),'assigned',105-len(used),'reserved,',len(power),'power parts,',len(storage),'storage parts')
