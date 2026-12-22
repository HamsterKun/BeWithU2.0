# BeWithU 2.0

一个住着 AI 桌宠的木质电子相框。

她平时在画面里的房间读书、发呆、走动。叫她时，她会走到玻璃前和你互动。没有电脑、断了网，她的日常生活也会继续。

BeWithU 2.0 是 [BeWithU](https://github.com/HamsterKun/BeWithU) 的硬件版：从 Windows 桌面搬进一个拿得起来的小相框。

<p align="center">
  <img src="assets/board.png" width="640" alt="BeWithU 2.0 主板 A1.26 的 3D 渲染图">
  <br>
  <sub>主板 A1.26 渲染图。主控、Wi-Fi 模组和部分插座没有 3D 模型，图中只显示焊盘。</sub>
</p>

## 当前进度

> **硬件还在设计阶段，主板尚未打样，请不要直接拿去生产。**

| 部分 | 状态 |
|---|---|
| 原理图和 PCB | 已布通，通过 KiCad 的设计规则检查，未经实物验证 |
| 贴片 BOM 和坐标文件 | 已整理，下单前需复查库存 |
| 木框 | 有图纸，未试装 |
| 固件和驱动 | 尚未发布 |

投板前还要做什么，见 [硬件交接文档](Hardware/HANDOFF.md)。

## 计划中的体验

- **离线也能看：** 动画预先做好，存在 microSD 卡里，不依赖电脑和网络。
- **能感觉到你：** 响应倾斜、晃动和实体按键，触摸待实测。
- **能听会说：** 带麦克风、喇叭和前置摄像头。
- **连上电脑更聪明：** 蓝牙配对，由电脑端处理语音识别和 AI 对话。

以上是设计目标，电路已经预留，功能要等固件完成。

## 硬件概览

| 项目 | 选型 |
|---|---|
| 主控 | ESP32-P4，片内 32 MB PSRAM，外接 16 MB Flash |
| 无线 | ESP32-C6，Wi-Fi 和蓝牙 |
| 屏幕 | 5.08 英寸方屏，720 × 720，MIPI DSI |
| 摄像头 | SC2336，200 万像素，MIPI CSI |
| 音频 | ES8311 编解码、模拟麦克风、NS4150B 单声道功放 |
| 体感 | LSM6DS3TR-C 六轴传感器 |
| 存储 | microSD 卡 |
| 供电 | 单节锂电池，USB-C 充电 |
| 主板 | 四层板，外形 124.5 × 110 mm |
| 外壳 | 128 × 128 mm 黑胡桃木框 |

## 目录

```
Hardware/   硬件设计：KiCad 工程、BOM、坐标文件、木框图纸、说明文档
Software/   固件和驱动代码，待发布
```

从这里开始看：

- [硬件说明](Hardware/README.md)：电路、引脚分配、固件约束和检查方法
- [硬件交接](Hardware/HANDOFF.md)：现状、待办和改板时要守住的约束
- [原理图 PDF](Hardware/A1/A1.pdf)：不装 KiCad 也能看
- [KiCad 工程](Hardware/A1/A1.kicad_pro)：需要 KiCad 10

## 许可

本仓库采用 [MIT 许可](LICENSE)。工程内的部分 KiCad 封装和符号另有许可，见 [Espressif-LICENSE.md](Hardware/A1/Espressif-LICENSE.md)。
