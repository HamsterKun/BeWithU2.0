# BeWithU 2.0 硬件开发

> 公开版说明：备份包、历史归档、厂家规格书和图纸未随仓库发布。文中没有链接的文件名指设计方本地资料。

**当前版本** 主工程 `Hardware/A1` 已更新到 **A1.26**。顶层和底层空白处已补地铜。A1.25 全部过孔改为 0.3 mm 钻孔，去掉打样加价项。A1.24 已导出嘉立创坐标文件并核对旋转角，L601 焊盘按厂家图改正。A1.23 贴片 BOM 已补全，211 个贴装器件都有立创料号，缺货料已换。A1.22 将背光调光线 BL_PWM 移离屏幕 DSI。A1.21 补上屏幕和触控复位默认下拉、屏座去耦，显示区的 I²C 支路已缩短。DRC 零违规、零未连、零图板差异。

> **⚠ 12-17 结构改版：** 木框改为 128 × 128、四边露木 19、内部两级台阶；PCB 从 96 × 92 放大到 110 × 110，并加 3 个伸进侧壁开槽的舌片（USB-C + 电源键、microSD、互动键）。旧的 120 木框图、96 × 92 纸样和前摄图已作废，归档在 archive/frame-120-A0-superseded。现行木框图见 [frame/walnut-128.png](frame/walnut-128.png)，改动明细见 [A1.14 施工记录](A1/README.md) 和 历史交接。

音频、互动键、前摄（含三对 CSI）和屏幕接口（AIBox 接法：J601、U601 负载开关、U602 扩展器、U603 电平转换、U604 背光升压）已全部布通，DRC 0 违规、0 未连。本版仍不可投板：屏幕资料、BOM 价格库存、实物核对未完成。

[打开 KiCad 工程](A1/A1.kicad_pro) · [当前交接与下一步](HANDOFF.md) · [原理图](A1/A1.pdf) · [A1.14 背视板图](A1/A1-top.pdf)

木质便携相框。P4 离线播放 microSD 上的预渲染动画，响应倾斜、晃动和实体键。C6 负责 BLE 配对和 Wi-Fi 通信。无线服务中断时，生活动画继续播放。保留拍照、拾音和语音播放，触摸能力等实物确认。

## 怎样使用这两份文档

- 本页维护工程入口、已实现的电路、引脚、机械基准和检查方法。计划中的接线先放在 [HANDOFF](HANDOFF.md)，落板后再更新本页。
- 每次改设计，同时更新受影响的引脚表、检查脚本、相关专题和固件配置。交接页原地更新进度、未决问题、检查结果与下一步，不再新增带版本号的交接书。未运行的检查明确标为未运行。
- 早期说明原文仅供追溯。历史快照、预算和 原始 Brief 不作为接线依据。工程变更以实际网表、板图和最新确认的需求为准。

## 工程目录

| 用途 | 文件与说明 |
|---|---|
| 设计源文件 | [根页与 IMU](A1/A1.kicad_sch)、[Core](A1/Core.kicad_sch)、[Wireless](A1/Wireless.kicad_sch)、[Power](A1/Power.kicad_sch)、[Storage](A1/Storage.kicad_sch)、[Audio](A1/Audio.kicad_sch)、[Camera](A1/Camera.kicad_sch)、[Display](A1/Display.kicad_sch)（A1.16 已落板）、[四层板](A1/A1.kicad_pcb) |
| 可移植工程 | 保留 A1Core.pretty、A1Core.kicad_sym、fp-lib-table、sym-lib-table、A1.kicad_pro、A1.kicad_dru 和 [乐鑫许可](A1/Espressif-LICENSE.md)。另需 KiCad 10 标准库 |
| 选料 | [已绘位号](A1/A1-draft.csv)、[嘉立创贴片 BOM](A1/A1-jlc-bom.csv)、[坐标文件](A1/A1-jlc-cpl.csv)、[1 脚对照图](A1/A1-pin1-check.png)、[采购与库存表](A1-LCSC.csv)（12-22 复查）、单板估价。估价表仍是旧料单，未更新 |
| 机械（A1.14 起） | [分区与机械要素](A1/regions.csv)、[板框 DXF](A1/A1-outline.dxf)、[仅板体 STEP](A1/A1-outline.step)、木框 B0：[图](frame/walnut-128.png) / [DXF](frame/walnut-128.dxf) / [生成脚本](frame/gen_frame.py)。旧木框和纸样已归档作废 |
| 专题 | [电源与充电](Power.md)、[microSD](Storage.md)、[AGT 装配](AGT-fit.md)、[AGT 屏幕与背光](AGT-display.md)、[体感与动作测试](motion.md)、[音频与互动键](Audio.md)、[前摄模组](Camera.md)。旧 panel-30pin.csv 仅针对高信屏与乐鑫子板，不适用于 AGT 直连 |

## 已实现的电路

| 区域 | 已完成的基础电路 | 仍待核查 |
|---|---|---|
| U101 ESP32-P4NRW32X | 全部电源脚、去耦、REXT、晶振、复位、启动、串口已连通。去耦电容改 0402 后贴近引脚 | 核实际硅版本（要求 v3.0 及以上）、裸焊盘钢网、4 个散热过孔是否足够 |
| U102 TLV62569 核心降压 | 与 A1.06 相同，VDD_HP 在 In2 局部铺铜，仍为一整块（约 464 mm²） | 载流、热、反馈回路实测 |
| U103 W25Q128JVSIQ | 由 VDDO_FLASH（3.3 V）供电，In2 有独立 VDD_FLASH 铜岛。C126/C127 靠近 30 脚 | 见下方固件约束第 3 条 eFuse 禁令 |
| U201 ESP32-C6-MINI-1 | 与 A1.06 相同。WLAN_EN 改由 P4 GPIO0 驱动 | 天线伸出顶部缺口处板边约 4.9 mm，到木框二级台阶侧壁约 4.4 mm 空气；相机模组距天线约 11 mm，首样测 RSSI |
| U301 LSM6DS3TR-C | I²C/INT1 已连到 P4，B.Cu 横穿相机走廊下方 | 固件轴向映射，地址 0x6B，WHO_AM_I=0x6A |
| J501 TF-01A microSD | P4 SDMMC 槽 0 四线已连通。Q501 AO3401A 高边开关给卡供电（GPIO45 低电平开），CMD、D0–D3 用 10 kΩ 上拉到卡电，CD 上拉到 3V3_SYS。A1.14 起卡座在背视右侧舌片上，卡从 +x 插入，卡口距木框外表面 1.5 | 插卡检测极性、定位孔 y 坐标（按图估读）、木框开槽、实卡读写和热插拔 |
| 启动/调试 | SW101 复位、SW102 BOOT、R112/R113、TP101–104 已连通 | 后盖拆下后探针和按键是否够得着 |
| 整机电源 | USB-C → BQ25619 → VSYS → TPS63802 → 3V3_SYS，已布线 | [电源与充电](Power.md) |
| 音频与互动键 | ES8311、麦克风、NS4150B、2.8 V LDO、喇叭座、SW701，GPIO1–7 | 声孔、喇叭体积、爆音与底噪实测，见 [Audio.md](Audio.md) |
| 前摄 SC2336 | 24P 座、1.8 V/2.8 V、24 MHz、复位和 I²C 已接入。三对 CSI 从 J801 经 R807–R812 接到 P4 42–47 脚，全长约 97.4 mm | 等长按嘉立创默认层叠估算过孔长度，需按实际层叠复核阻抗和过孔深度；实物试装 |
| 屏幕与背光 | J601 30P（C53282310）放 P4 正下方，沿用 AIBox 针序。U601 切换 LCD_3V3，U602 扩展屏幕与相机控制，U603 桥接触控 I²C。U604 背光升压区在 A1.18 重布，DSI 在 A1.19 重布并补地孔 | DSI 最大对内铜长差 0.041 mm。实际层叠阻抗、屏座 1 脚方向和排线余量待核 |

F.Cu 放器件和信号，In1.Cu 为地，In2.Cu 有 VDD_HP、VDD_FLASH 和 3V3_SYS 局部铜，其余空白由最低优先级的 In2_GND_fill 填满。B.Cu 有局部 3V3_SYS 和走线，A1.26 起 F.Cu、B.Cu 其余空白由 F_GND_fill、B_GND_fill 填满，距受控阻抗线和晶振线 0.5 mm。默认间距 0.20 mm，A1.15 给 J801、U803 和相机六颗 0201 串阻加了同封装焊盘间距规则，并在 P4 下沿规则区 `U101_CSI_fanout` 内允许走线 0.15 mm。投板前按实际板厂层叠和工艺复核。

## 引脚与固件约束

封装脚号以 [check_core.py](A1/check_core.py) 为准。A1.16 起显示网络已落板（P4 55/56 空脚、58 脚 BL_PWM）。PCB 飞线以 [当前 DRC](A1/drc.rpt) 为准。

| 信号 | P4 GPIO（封装脚） | 对端 | 备注 |
|---|---|---|---|
| SD_CLK | 18 (19) | C6 IO19 (25) | 46.871 mm |
| SD_CMD | 19 (20) | C6 IO18 (24) | 46.875 mm |
| SD_D0 | 17 (18) | C6 IO20 (26) | 46.869 mm |
| SD_D1 | 16 (17) | C6 IO21 (27) | 46.867 mm |
| SD_D2 | 15 (16) | C6 IO22 (28) | 46.865 mm |
| SD_D3 | 14 (15) | C6 IO23 (29) | 46.872 mm |
| WLAN_EN | **0 (104)** | R202 0 Ω → C6 EN (8) | A1.07 由 GPIO54 改来。VDD_LP 域 3.3 V |
| I2C_SDA | **34 (65)** | U301 SDA (14)、U401 (6)，R301 4.7 kΩ 上拉 | A1.07 由 GPIO7 改来。strapping 脚，见下方固件约束 |
| I2C_SCL | **33 (64)** | U301 SCL (13)、U401 (5)，R302 4.7 kΩ 上拉 | A1.07 由 GPIO8 改来 |
| CHG_INT | 12 (13) | U401 /INT (7) | R408 上拉 |
| PWR_KEY | 13 (14) | D401 → /QON、SW401 | R411 上拉，按下为低 |
| VSYS_ADC | 20 (22) | R405/R406、C403 | VSYS 的一半，插电时不能据此推算电池电量 |
| CC1_ADC / CC2_ADC | 21 / 22 (23 / 24) | J401 CC1/2 经 R403/R404 | C401/C402 滤波，验证采样建立时间 |
| USB_DN / USB_DP | 24 / 25 (52 / 53) | U403 → J401 | 全速 USB 串口/JTAG，插头两个方向均需测试 |
| IMU_INT1 | 32 (63) | U301 INT1 (4)，TP301 | 未变 |
| CAM_PWR_EN | 不占 P4，U602 TCA9534 的 P4 口 (9) | U801 EN，高电平开启相机 | A1.16 起由 I²C 扩展器（0x20）输出，R801 4.7 kΩ 下拉，默认断电。GPIO29 现为 BL_PWM |
| CSI D0N / D0P / CLKP / CLKN / D1N / D1P | 专用 (42–47) | R807–R812 → J801 | 已布通。D0、D1 的 P/N 在板上换层交叉，芯片与模组两端极性均为原理图极性，固件无需反相 |
| AUD_MCLK / BCLK / LRCK / DOUT / DIN | 1–5 (1–5) | U701 ES8311 | I²S，P4 主机 |
| PA_EN | 6 (6) | R710 → U702 CTRL | 上电先保持低电平 |
| USER_KEY_N | 7 (7) | SW701 | 低有效，固件去抖 |
| BL_PWM | 29 (58) | U604 CTRL (4)，R602 100 kΩ 下拉 | A1.16 落板；GPIO26/27（55/56 脚）改为空脚 |
| BOOT | 35 (66) | SW102 到地，R113 10 kΩ 上拉 | 按住 BOOT 再复位进入下载模式 |
| GPIO36 | 36 (68) | 未连 | A1.07 去掉外部上拉 R114，依靠片内弱上拉（默认值即可） |
| UART0_TX / RX | 37 (69) / 38 (70) | TP101 / TP102 | 下载和日志串口 |
| TF_D0 / D1 / D2 / D3 | 39 / 40 / 41 / 42 (80 / 81 / 82 / 83) | J501 7 / 8 / 1 / 2 | R504–R507 10 kΩ 上拉到 TF_VDD。42.0 / 43.6 / 48.1 / 47.6 mm |
| TF_CLK | 43 (84) | J501 5 | 无上拉，44.7 mm |
| TF_CMD | 44 (86) | J501 3 | R503 10 kΩ 上拉到 TF_VDD，47.9 mm |
| TF_PWR_EN | 45 (87) | R501 10 kΩ → Q501 栅极 | 低电平给卡上电。R502 100 kΩ 上拉，复位期间卡断电 |
| TF_CD | 46 (88) | J501 9（DET） | R508 10 kΩ 上拉到 3V3_SYS，插卡后的电平待实物确认 |
| CHIP_PU | — (103) | R112 10 kΩ + C107 1 µF，SW101 到地 | |

**占用与余量** A1.11 占 GPIO1–7，A1.15 占 GPIO29（现为 BL_PWM），A1.16 显示控制经 U602 TCA9534 挂在主 I²C，不再占 P4 GPIO。其余候选为 GPIO8–11、GPIO23、GPIO26–28、GPIO30/31、GPIO47–48（VDD_IO_5 域，3.3 V）及 GPIO49–54（VDD_IO_6 域，96 脚现接 3.3 V）。

P4 片内 LDO 用法：VDDO_FLASH (71) → 3.3 V Flash；VDDO_PSRAM (72) → 封装内 PSRAM（59/67 脚）；VDDO_3 (73) → 2.5 V MIPI D-PHY（41 脚，固件须把 LDO 通道 3 设为 2500 mV）；VDDO_4 (74) 未用。

- GPIO34 兼作启动配置脚。固件及量产脚本禁烧 `EFUSE_JTAG_SEL_ENABLE`。W25Q128JV 使用默认 3.3 V，禁烧 `EFUSE_0PXA_TIEH_SEL_0`。VDD_BAT 经 R117 接 3V3_SYS，不能接锂电池。
- WLAN_EN 占用 GPIO0，放弃 GPIO0/1 外接 32.768 kHz 晶振。RTC 用片内 RC，联网校时。U301 采用模式 1，禁止切到辅助主机模式。
- C6 使用 SDIO，网络名 SD_*。六线均在 F.Cu，宽 0.20 mm，无过孔。脚本要求相对 CLK 偏差 ≤1.27 mm，线长 <50.8 mm。仍需按板厂层叠核 50 Ω ±10%、回流及串扰。参考 [P4 布局指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32p4/pcb-layout-design-esp32p4.html) 和 [SDMMC](https://docs.espressif.com/projects/esp-idf/en/stable/esp32p4/api-reference/peripherals/sdmmc_host.html)。
- microSD 用 SDMMC 槽 0 的固定 IOMUX 脚，4 线，网络名 TF_*。VDD_IO_5（85 脚）直接接 3V3_SYS，只能用 3.3 V 的默认速度和高速模式。固件不要让片内 LDO 给 VDD_IO_5 供电（不配置 `SD_PWR_CTRL_LDO_INTERNAL_IO`），也不要切 UHS-I 1.8 V。GPIO45 拉低给卡上电，关卡电前先把 CLK、CMD、D0–D3 设为输入，避免 IO 经上拉反灌卡电。六线 42–48 mm，未做等长（相对 CLK −2.7 至 +3.4 mm），各有 2 个过孔，建议先以 20 MHz 起步，再试 40 MHz。

## 背视坐标与装配

顶层朝可拆后盖，图左对应正面右侧。A1.14 起板主体左上绝对坐标 (48,45) mm，右下 (158,155) mm，含舌片外包 x 41–165.5；中心 (103,100) 与木框中心重合。regions.csv 以板主体左上为原点（A1.13 及以前是 (55,54)）。四层板厚 1.6 mm。加工外形只看 Edge.Cuts，User.1–3 是参考层（分区、木框、盖板与泡棉），不会自动禁布。

木框 B0（[图](frame/walnut-128.png)）：外形 128 × 128 R6 即绝对 (39,36)–(167,164)，开口 90 R8，一级台阶 105 R13 为盖板座（z3–z7），二级台阶 110.6 R1.5 为 PCB 托台（z7，向后贯通），侧壁三处开槽铣到 z5.5，相机槽 10.4 见方铣到 z1.5，z 从正面量。PCB 底面在 z7，四角 ST2.2 木螺丝固定；PCB 底面贴 3 宽 4 厚泡棉条压住盖板背面黑边（上、左、右），屏模组不受压。USB-C 在正面右下（插座口距外表面 0.8），microSD 和互动键在正面左侧，前摄在上框中央、光轴距顶 6.2。黑胡桃裸框按旧 120 图初报 60 元，新图需重新询价，暂不下单。

| 风险点 | 处理方式 |
|---|---|
| AGT 与 ANT 后缀不同 | 12-18 商家答复 AGT 用的就是 ANT 屏、引脚定义相同，针序以 ANT 规格书为准。仍需核对实物 Pin 1、触点面、VCI 电压、触控有无、2 lane 时序 |
| AIBox FPC1 与 ANT 针表在 4、5、29、30 脚不同 | 12-18 实物照片：AIBox 直插该模组可点亮，模组自带的 T 形 FPC 上有电源器件，尾端按 AIBox 定义输入 3.3 V。ANT 针表对应裸 COG 端。采购时核对 FPC 丝印与照片一致，详见 [AGT-display.md](AGT-display.md) |
| 正面与板背视角相反 | 前摄光轴在木框正面 (64,6.2) mm，即 KiCad 绝对 (103,42.2)，位于 PCB 顶部缺口上方 |
| 机械堆叠待试装 | A1.14 板框与木框 B0 为设计值。先做一件木框试装：盖板座深、PCB 底到屏模组背面余量（设计 0.6–1.0）、泡棉压缩、舌片与开槽、USB 插头到底、TF 取卡 |

## 复现检查

在 Hardware/A1 下执行。以下命令把重新生成的网表和报告写到临时目录。修改铺铜后先在 KiCad 重铺并保存，SDIO 检查读取已保存的铜层。若出现大批库引用警告（lib_symbol_issues、footprint_link_issues、lib_footprint_issues），先检查标准库表及路径，勿直接忽略。若当前环境里 kicad-cli 读不到全局库表，可在运行前执行以下命令，让它使用安装目录自带的库表：

```powershell
$cfg = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('kicfg-' + [guid]::NewGuid()))
New-Item -ItemType Directory -Path "$cfg\10.0" | Out-Null
Copy-Item 'D:\KiCad\share\kicad\template\sym-lib-table','D:\KiCad\share\kicad\template\fp-lib-table' "$cfg\10.0"
$env:KICAD_CONFIG_HOME = $cfg
```

```powershell
$bin = 'D:\KiCad\bin'
$lcsc = Resolve-Path ../A1-LCSC.csv
$review = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('bwu-' + [guid]::NewGuid()))
Get-ChildItem -Force -Exclude .history | Copy-Item -Destination $review -Recurse
Push-Location $review
try {
    & "$bin/kicad-cli.exe" sch erc -o review-erc.rpt A1.kicad_sch
    & "$bin/kicad-cli.exe" sch export netlist --format kicadxml -o net.xml A1.kicad_sch
    if ($LASTEXITCODE -ne 0) { throw '网表导出失败' }
    & "$bin/kicad-cli.exe" pcb drc --refill-zones --schematic-parity --all-track-errors -o review-drc.rpt A1.kicad_pcb
    & "$bin/python.exe" check_core.py
    & "$bin/python.exe" check_audio.py
    & "$bin/python.exe" check_display.py
    & "$bin/python.exe" check_sdio.py
    & "$bin/python.exe" -X utf8 check_bom.py $lcsc
} finally { Pop-Location }
```

检查后查看临时目录中的报告。核对网表、布线和图板一致性之外，还需独立审查电源、阻抗、封装和实物。发布时同步更新工程内的网表、报告、预览和 BOM。

## 设计沿革

A1.01–A1.03 完成体感、最小系统试排和板框。A1.04–A1.06 完成 Flash、前摄定位、核心供电、无线和 SDIO。A1.06 基线保留了闭合主控前的设计。

### A1.17 评审修复（12-19）

[交接](HANDOFF.md) · 改前备份

| 改动 | 原因 |
|---|---|
| DSI 六线重布：D0/D1 In2 嵌套换位 + U 形补偿；CLK 改走 F.Cu→In2 双 C 环→F.Cu；总长 21.840–21.855 mm（对内差 0，对间差 0.015） | A1.16 对内差 1.66/1.89 mm、对间差 9.9–13.6 mm，In2 段无参考面 |
| 新增 B.Cu 显示区 GND 铺铜（约 1319 mm²） | 给 In2 的 DSI、LEDA/LEDK、BL_PWM 等提供 0.21 mm 相邻参考 |
| 12 处过孔移出焊盘（C605.1/.2、C606.1、U602.16/4/8/9/14/15、C609.2、U601.2、C604.2）；U602.16 改 B.Cu 过孔供电；TP_RST B.Cu 竖线西移 0.25 | 避免回流焊吸锡；U602.14/15 保留 0.4/0.2 孔但孔位在焊盘外 |
| J601 左 MP 走线加 2 个 GND 过孔；LCD_3V3 水平主干加宽到 0.4 mm | 屏蔽/机械接地与载流余量 |

未修复：背光升压布局、I2C 主干绕行、LCD_3V3 去耦位置、复位/INT 上下拉、0.2 mm 过孔数量、R115 料号。DRC 0 违规、0 未连、0 图板差异。

### A1.16 屏幕接口方案 A（12-18）

[交接](HANDOFF.md) · [施工记录](A1/README.md) · 改前备份

| 改动 | 原因 |
|---|---|
| Display 页重写：J601（C53282310）、U601 TPS22918、U602 TCA9534、U603 TCA9406、U604 TPS61169 及 16 个阻容，共 21 个器件落板 | 项目方拍板照 AIBox 接法，屏模组 FPC 自带电源器件，尾端全 3.3 V |
| P4 58 脚改 BL_PWM、55/56 空脚；CAM_PWR_EN 改由 U602 P4 输出；删 C135；R103–R108 改 0402 | 腾出 GPIO；Flash 区让位给屏座与走线 |
| R115 由 0603 改 0402（C43251） | 原 0603 与 J601 外框重叠，且 0402 可让开 SPI_D 走线 |
| 板框底部口袋、VSYS 上抬；DSI 走 In2；MIPI_2V5 改 41 脚内圈过孔；USB/I²C 改走 B.Cu；LEDA/LEDK/BL_PWM/CAM_PWR_EN 走 In2 | 屏座和背光区占位、避开 CSI 走廊与主 I²C |
| 项目规则：最小过孔 0.5/0.3 放宽到 0.4/0.2（17 个过孔）；新增 J601/U603 焊盘间距与 DSI 扇出 0.15 mm 规则区（F.Cu + In2） | 0.5 mm 座子与 U603 周边密度 |
| 显示区 30 个器件位号暂隐藏、LCSC 字段全隐藏 | 丝印压焊盘，装配图排位待补 |

DRC 0 违规、0 未连、0 图板差异，ERC 0 错误 2 警告，四个检查脚本通过。DSI 等长、层叠阻抗、BOM 价格库存、AGT 文档未完成。

### A1.15 前摄（12-17）

[相机专题](Camera.md) · [施工记录](A1/README.md) · 布 CSI 前备份 · A1.14 备份

| 改动 | 原因 |
|---|---|
| 新增 Camera 页与 25 个器件：J801 24P 座（C5200280）、U801 TLV75518（GPIO29 使能）、U802 TLV75528、X801 24 MHz、U803 TCA9406、R807–R812 0201 串阻 | SC2336 模组 ZRH232A，DVDD 模组内置，需板上给 1.8/2.8 V 和 24 MHz |
| 三对 CSI 从 J801 沿走廊接到 P4 42–47 脚；D0、D1 的 P 线经 In2 跳线完成 P/N 交叉，U 形和凸起补长 | P4 脚序与走廊线序在 D0、D1 上极性相反；等长目标对内 ≤0.254、对间 ≤0.762 mm |
| C135–C137 南移 1.2 mm，MIPI_2V5 过孔移到 (104,105.2)；CAM_PWR_EN（In2）、PA_EN、AUD_OUT_N/P 在 CSI 带处换层 | 给 CSI 让出 P4 下沿的东向通道，音频线为低速/模拟，换层代价小 |
| 新增局部规则：J801、U803、R807–R812 同封装焊盘间距；`U101_CSI_fanout` 规则区内走线 0.15 mm | 0.5 mm 座子、0201 和 0.35 mm 脚距 |

DRC 0 违规、0 未连、0 图板差异，ERC 0 错误 2 警告，四个检查脚本通过。过孔电长度按嘉立创 JLC04161H-7628 估算，层叠未在板文件中定义，阻抗未验证。板图预览未重新导出。

### A1.10–A1.13 屏幕草案与音频（12-17）

- **A1.10** 屏幕原理图草案 [Display](A1/Display.kicad_sch)：J601 无封装，GPIO26 BL_PWM、GPIO27 VCI_EN，VCI 两种供电和背光升压均 DNP。不进 PCB 和贴片 BOM。见 [AGT-display.md](AGT-display.md)，改前备份。
- **A1.11** 音频与互动键原理图 [Audio](A1/Audio.kicad_sch)：ES8311 U701、麦克风 MK701、NS4150B U702、TLV75528 U703、喇叭座 J701、SW701，占 GPIO1–7。见 [Audio.md](Audio.md)，改前备份。
- **A1.12** 音频与互动键 33 个器件试排上板，8 根待连。改前备份 · 布线前备份。
- **A1.13** 音频布通并清空 CSI 走廊，DRC 0。走法见 历史交接 的 A1.13 节。音频布通 · 走廊清空。

### A1.14 结构改版（12-17）

[施工记录](A1/README.md) · A1.13 回退 · A1.14 备份

| 改动 | 原因 |
|---|---|
| 木框 120 → 128，四边露木 19，内部两级台阶 | 10×10 相机模组放不进 7.5 mm 上框（项目方 12-17 定） |
| PCB 96 × 92 → 110 × 110，顶 / 底缺口，三个舌片，四角固定孔 | PCB 要搭在二级台阶上；侧壁变厚后接口要伸进开槽才够得着 |
| J401、SW401 左移 14；J501 右移 14.5；SW701 右移 14；走线同层延长 | 同上；SDIO 等长延长，偏差不变 |
| I2C_SCL 下段改走 In2 | 让出 USB 延长线位置 |

### A1.07 主控闭合

| 改动 | 原因 |
|---|---|
| I²C 由 GPIO7/8 改为 GPIO34/33 | IMU 在板右侧，7/8 脚在芯片左侧，原路线要穿过 SDIO 和 QSPI 扇出区。33/34 脚就在 INT1（32）旁边，三线可以并排直接出到右侧 |
| WLAN_EN 由 GPIO54 改为 GPIO0 | 把 VDD_IO_6 域（GPIO49–54，正好 6 脚）完整留给屏幕 1.8 V 信号；GPIO0 在 3.3 V 的 VDD_LP 域，与 C6 EN 电平一致 |
| VDD_USBPHY（51 脚）悬空，删 R119、C138–C140 | 只给高速 USB PHY（49/50 脚）供电，本板不用。乐鑫原理图检查清单允许不用时悬空。不影响 GPIO24/25 的全速 USB |
| VDDO_4（74 脚）悬空，删 C134 | 无负载 |
| 删 GPIO36 外部上拉 R114 | 片内弱上拉已经给出默认启动值 |
| 14 颗去耦电容（C109、C111、C114、C122、C125、C128–C133、C135–C137）和 2 颗晶振串阻（R110、R111）由 0603 改 0402 | 0.35 mm 脚距的 QFN 周边放不下 0603，必须让电容贴近各电源脚。新料号都是嘉立创基础库：100 nF C1525、1 µF C52923、10 nF C15195、0 Ω C17168 |
| R115/R116（DSI/CSI_REXT 4.02 kΩ 1%）保持 0603 C13211，移到对应引脚旁 | 已核实 C13211 是 0603WAF4021T5E；0402 候选料号未能核实，因此不换 |
| 右侧电源脚重新扇出：VDD_FLASH、MIPI_2V5、PSRAM_1V8、3V3、HP_54 各自就近去耦，In2 走 MIPI 和 VDD_FLASH 馈线 | 原先多颗电容离引脚 6–10 mm，片内 LDO 输出要求就近去耦 |
| 晶振串阻右移，VDD_ANA 改走芯片内侧通道，CHIP_PU 的 RC 电容放在引脚旁、上拉电阻移到复位键附近 | 腾出顶边出线空间，同时把 VDD_BAT、CHIP_PU、WLAN_EN 三条线引出来 |
| BOOT、UART0 经 B.Cu 走到左侧调试区；R113 移到 SW102 旁 | 闭合启动和调试线路 |
| 符号库 VDD_ANA (101)、VDD_BAT (102) 引脚类型由"双向"改为"电源输入" | 与数据手册一致；ERC 警告由 3 条降到 2 条 |
| 新增 4 条局部 0.15 mm 规则：U101 焊盘与出线、U101 范围内引出短线、DSI_REXT 与 QSPI、UART0 TX 与 RX | 0.35 mm 脚距下物理上无法做到 0.2 mm。全部限定网络或 U101 范围 |
| 隐藏 LCSC 字段的丝印显示 | 新封装把料号印在丝印层，造成大量丝印压焊盘 |

BOM 由 84 个位号减少到 78 个。单件预算 A1-single.csv 尚未按新料号重算（0402 基础库件单价更低，差额很小）。


### A1.08 整机供电

电源页预览（A1.08 导出） · [板图](A1/top.png)（A1.14 导出） · 可恢复备份

新增 39 个位号，共 128 个。根页移除临时 3V3_SYS 标记。U401 与 IMU 共用 I²C，地址分别为 0x6A 和 0x6B。R415（0 Ω）让电池端检测线独立回到 J402 的 1 脚。电源键位于背视左侧 USB-C 上方，电池座向下，丝印 +、T、−。纸样仍是早期分区示意，开孔请按当前板图和实物复核。

为避让新增信号，局部调整 BOOT35、MIPI_2V5 和 C110 附近的 3V3_SYS 过孔。In2 补入 3V3_SYS 铜区，跨过背面信号线。In1 仍作地平面。check_core.py 额外检查 7 个 P4 引脚及电源页全部位号的引脚、值和料号。A1-draft.csv 是设计清单，尚未校验国内贴片库存和替代料。

2026-12-17 在 In2 补了 GND 铜区 In2_GND_fill，原有三块电源铜区升为优先级 1。USB 在 B.Cu 段下方无铜的长度由约 31–34 mm 降至约 3.5–4 mm。网表未变，DRC 0 违规、0 未连、0 图板差异，ERC 仍为 2 条警告，check_core 与 check_sdio 均通过。补地前备份。预览图未重新导出。

### A1.09 microSD

[存储页](A1/Storage.kicad_sch) · A1.09 备份 · 改前备份

| 改动 | 原因 |
|---|---|
| 新增 Storage 页：J501 TF-01A（C91145，HRO 自弹式）、Q501 AO3401A（C15127）卡电开关、R501–R508、C501–C503 | 离线动画素材放 microSD |
| 新网络用 TF_ 前缀 | SD_* 已是 C6 SDIO 的网络名，同名会把两组线并网 |
| 新建 A1Core:TF-01A 封装 | KiCad 库里没有。按 HRO 图纸绘制，两个 Φ1.0 定位孔的 y 坐标图上没有标注，按比例估读 |
| P4 顶边 80–88 脚在 F.Cu 以 0.20 mm 向北扇出再向东，于 x 111–116 分批换到 B.Cu，按卡座脚序横穿 CSI 走廊，到卡座旁再换回 F.Cu | P4 脚序（CD、PWR、CMD、CLK、D3–D0）与卡座脚序（D2、D3、CMD、VDD、CLK、GND、D0、D1、CD）不同，换层处完成重排，CSI 走廊的 F.Cu 保持空 |
| C106 微移；C112、C113、C119 移出顶边；EN_DCDC、R102 地过孔、85 脚 3V3 引线改道 | 给扇出让路。代价是 75/77/85/96 脚的去耦变远，见 [Storage](Storage.md) |
| 新增 2 条局部 0.15 mm 规则：TF 网络之间、TF_CD 与 C106 | 0.35 mm 脚距扇出 |
| 根页图纸 A4 → A3 | 放下 Storage 页入口 |

新增 13 个位号，共 141 个。check_core.py 新增 8 个 P4 引脚和存储页全部位号的引脚、值、料号检查。DRC 0 违规、0 未连、0 图板差异，ERC 仍为 2 条警告，check_core 与 check_sdio 均通过，C6 SDIO 六线长度未变。原理图 PDF 已重新导出，板图预览（top.png、A1-top.pdf 等）未重新导出。
