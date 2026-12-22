# A1.11 音频和实体互动键

2026-12-17 · KiCad 工程树 **Power → Audio and key**。本文记录 A1.11 的原理图决策。A1.13 已在主工程布通全部音频网络，引脚不变，见 [施工记录](A1/README.md)。A1.10 显示和背光的开路选项仍待样屏实测。

[KiCad 音频页](A1/Audio.kicad_sch) · [七页原理图](A1/A1.pdf) · 音频页预览 · 改前快照

## 录音与播放

| 器件 | 草案接法 |
|---|---|
| U701 ES8311，C962342 | PVDD、DVDD 接 3V3_SYS，AVDD 从 2.8 V 模拟电源取电，三路参考各自旁路。CE 经 10 kΩ 拉低，I²C 7 位地址 0x18。共用 U301/U401 的 I²C 和上拉，现有 0x6A、0x6B 均不冲突。I²S 由 P4 主控。QFN 3 × 3 mm、0.4 mm 间距、EP 1.7 mm 候选封装，审核焊盘和钢网 |
| MK701 MA-HFA381-H13-1AF，C50275762 | 6 脚 2.8 V，4 脚单端输出，1/2/3/5 脚均接地。输出和 MIC1N 的地参考都经 4.7 kΩ 与 2.2 µF 串联交流耦合，配合芯片输入阻抗与麦克风 10 kΩ 最小负载要求。器件自带输出偏置，无需给输出注入 ADC 参考。电阻与增益待测噪声后调整 |
| U703 LP5907MFX-2.8/NOPB，C186700 | A1.23 起替代缺货的 TLV75528PDBVR，引脚相同，输出电容总量不得超过 10 µF。3V3_SYS 降到独立 2.8 V 给麦克风和编解码器模拟电源。新增的 AUD_A2V8 与屏幕 VCI 选项是不同网络 |
| U702 NS4150B，C189961 | 接 VSYS。两路 DAC 输出各经 100 nF 与 150 kΩ 耦合到差分输入，起值参照乐鑫参考板。PA_EN 经 680 Ω 与 1 kΩ 分压，3.28 V 高电平约 1.95 V，默认下拉关断。BYPASS 接 1 µF。保留 1 µF 和 100 µF 功放去耦，100 µF 封装等堆叠 |
| J701 扬声器座 | 按 8 Ω 单声道喇叭选样，座子与线束待定。功放为桥接输出，喇叭两线各接 SPK_P/SPK_N，均不可接地。R708、R709 暂用 0 Ω，留滤波调整位置 |
| SW701 实体互动键 | 暂沿用侧按键候选 HX-3x4-CA-2.5N（C49234141），面向正面左边框。按下拉低，10 kΩ 上拉、100 nF 滤波。独立于右侧电源键 SW401 和充电芯片 /QON。确认推杆、板边避让和开槽 |

布局放在 [regions.csv](A1/regions.csv) 规划的 MIC/AUD/KEY 区域。麦克风的顶孔对后盖声孔，核对声道密封、泡棉和孔径，避开扬声器和升压节点。功放靠喇叭线座，缩小桥接输出电流环，避免回流穿过麦克风和编解码器的地参考。MIC 走线长度和收音效果在实物布局后复核。 

## P4 引脚与固件

下表的 GPIO1–7 在当前板上的封装脚号也为 1–7。其余已布及显示草案的引脚按原分配。

| P4 GPIO | 网络 | 方向与对端 |
|---:|---|---|
| 1 | AUD_MCLK | P4 → ES8311.2 |
| 2 | AUD_BCLK | P4 → ES8311.6 |
| 3 | AUD_LRCK | P4 → ES8311.8 |
| 4 | AUD_DOUT | P4 → ES8311.9 DSDIN |
| 5 | AUD_DIN | ES8311.7 ASDOUT → P4 |
| 6 | PA_EN | P4 → R710（680 Ω）→ U702.1 CTRL |
| 7 | USER_KEY_N | SW701 → P4，低有效 |

固件使用 P4 I²S 主机，ES8311 从机。录放共用 BCLK/LRCK，取样率和位宽保持匹配。首轮可用 48 kHz、MCLK 为 256 × Fs（12.288 MHz）验证录放，再根据数据量调整。上电先把 PA_EN 设低，完成编解码器和静音配置后再打开；关机先静音再关功放，测爆音。伴随 VSYS 采样测低电量播放与同时充电、背光满亮下的压降，VSYS 低于功放 3.0 V 工作下限时停止播放并验证恢复。互动键固件去抖，短按和长按的应用动作可在软件里定义。

## PCB 与打样前核对

- 麦克风和扬声器座尚无锁定封装。按麦克风原厂底视图复核焊盘和 Pin 1，按实物确定喇叭、插头方向、额定功率及最大体积。核 100 µF 的高度和低压负载阶跃。
- 复核开机 PA_CTRL 波形、音量、录音底噪、按键抖动、Wi-Fi 发射串入和背光开关噪声。
- `erc-audio.rpt` 为 0 错误和 2 条旧 IMU 警告。重新导出 `net.xml` 后在 A1 目录用 Python 运行 `check_audio.py`，核对引脚和 A1.10 原有网表连接。A1.13 的 C704、C705 改为 0402（C52923），其余与本页一致。

参考资料 [乐鑫 P4 开发板原理图第 4 页](https://dl.espressif.com/dl/schematics/esp32-p4-function-ev-board-schematics_v1.52.pdf#page=4) · [ES8311 数据手册](https://dl.espressif.com/dl/schematics/Audio_ES8311.pdf) · [共达麦克风数据手册](https://en.gettopacoustic.com/Public/Uploads/uploadfile/files/20250817/MAHFA381H131AF.pdf) · [NS4150B 资料](https://www.szlcsc.com/selection/C549FECBA4694E21B773E75131B378C2.html) · [ESP-IDF I²S 指南](https://docs.espressif.com/projects/esp-idf/en/latest/esp32p4/api-reference/peripherals/i2s.html)
