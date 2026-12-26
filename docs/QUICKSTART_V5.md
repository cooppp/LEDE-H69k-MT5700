# QuickStart 首页布局与 MT5700 卡片 v5 记录

记录时间：2026-12-26
来源：路由器 192.168.1.1 当前运行文件（现场迭代验收后的最终版）

## 1. 首页布局（/etc/quickstart/home-layout.json）

- format：1
- generation：`0bcc9046a2d1ab270840e968afc3ebae`
- revision：9
- schemaVersion：4
- 行结构：

| 行 id | template | height | heightMode | 列内容（weight / cards） |
|---|---|---:|---|---|
| network | triple | 320 | chart | 35 traffic；32 system；33 connection |
| devices | triple | 340 | content | 35 **plugin.mt5700**；32 devices；33 networkInterface |
| storage | pair | 330 | content | 50 storage；50 sharing |
| services | triple | 280 | content | 34 docker；33 downloads；33 remote |

- widgetPreferences 包含 `plugin.mt5700`（mode=auto，iconRows=0，ruleVersion=2）以及各默认卡片。
- 完整配置见同目录 `home-layout.json`。
- v5 固件处理：首次安装使用该布局作为默认；保留配置升级时由 uci-defaults 把 `plugin.mt5700` 合并进已有布局的 `devices` 行第一列，避免卡片不显示。

## 2. MT5700 QuickStart 卡片（luci-app-quickstart-mt5700 0.1.25）

文件：

- `mt5700.d0dcf8e3.js`（SHA-256 前 8 位 `d0dcf8e3`，33,331 字节）
- `mt5700.css`（45,771 字节）
- `quickstart_mt5700.lua`（11,729 字节）
- 清单：`version: 0.1.25`，`entry: /luci-static/quickstart-mt5700/mt5700.d0dcf8e3.js`

最终界面与功能要点：

- 头部：5G 标识、标题「MT5700 网络状态」、已连接状态、按运营商匹配的 logo 与名称（中国联通）。
- 气候区：两个无边框圆环并排——信号强度（RSRP，带信号格图标，阈值 ≥-85 绿 / -95~-85 橙 / <-95 红）、温度（实时采样最高温，阈值 <61 绿 / 61~77 橙 / ≥77 红）。
- 网络信息区：四列居中指标——网络类型、频段（N1 + PCC/2CC 徽标）、QCI、基站握手速率；去掉淡蓝色背景，透明底中性边框。
- 流量统计区：四列居中指标——本次下行、本次上行、本次合计、峰值速率（`↓ 130.10 · ↑ 2.76 Mbps` 单行）；已移除累计时长、开启持久化、清零按钮及顶部说明文字。
- 来源下拉框：列出实际网络接口 `usb0、br-lan、eth0、eth1、eth2、wlan0、wlan1、modem（显示为模组 AT）`；选择非 usb0 网口时由后端读取 `/sys/class/net/<if>/statistics` 统计本次下行/上行与峰值，usb0 沿用 mt5700d 的 netdev 统计，modem 走模组 AT。
- 窄屏页签：信号 / 网络 / 流量，默认信号。
