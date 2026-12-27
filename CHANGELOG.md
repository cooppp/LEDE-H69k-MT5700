# 变更记录

## v2026.12.27（2026-12-27，当前版本）

- 日期版本构建（固件版本 `R26.12.27`），新增按 `YY.M.D` 自动生成日志前缀的 `build/build-h69k.sh`。
- 同步 QuickStart 与 iStore feed 补丁：修复无已安装应用时 `/cgi-bin/luci/admin/store/installed` 返回 `[]`，修复 QuickStart 菜单缓存/多余菜单项，并让首页网络流量卡在安装与未安装 FastNet 时均铺满卡片行高。
- 纳入 H69K 风扇配置与 `hinlinkfan.lua` 删除按钮修复（DTS `cooling-levels = <25 100 150 200 255>`）。
- 最终固件 `176,271,602` bytes，SHA-256 `9a045baf613d68c88f9c4a0ee6665185e471c4d46a86ebe8e222a6e60bed1a25`；raw 镜像 `721,420,288` bytes（688 MiB）。

## v9（2026-12-26）

- 更新 `luci-app-passwall` 至 `26.12.26-r1`（上游 tag `26.12.26-1`，commit `e32f9c4320fb316afb6c32cef9b5882f667a67f1`）。
- 更新 `geoview` 至 `0.2.9-r1`。
- 更新 `chinadns-ng` 至 `2025.08.09-r1`（aarch64 rockchip 资产）。
- 修复 SD 卡经 Rufus 写卡后旧 F2FS overlay 残留：`scripts/gen_image_generic.sh` 将 raw 镜像零填充扩展到 p3 起始后 16 MiB（`USERDATA_WIPE_MB=16`）；`target/linux/rockchip/armv8/base-files/lib/upgrade/platform.sh` 在 H69K sysupgrade 时跳过 p3。
- 最终固件 `176,584,878` bytes，SHA-256 `536eca01c79bc2a128cde767ffbbe0bb0a4bf02f64279a2666e8eed24cfc3f9d`；raw 镜像 `721,420,288` bytes（688 MiB）。

## v8（2026-12-26）

- 将 `xray-core` 从 `26.11.9-r7` 升级至 `26.12.22-r1`，满足 PassWall `xray_min_version = 26.12.22` 的强制版本要求。
- `CONFIG_XRAY_CORE_NAIVE` 保持关闭，避免无对应源码的 Naive/Cronet 依赖。
- 仅保留可应用于 Xray 26.12.22 的 100/190/200/210 号补丁，移除已被上游集成或不再适用的 110~180 号补丁。

## v7（2026-12-26）

- 修复 `luci-app-mt5700` 锁频过程中 `CFUN=0` 遗留问题，补丁归档于 `patches/packages/luci-app-mt5700-v2.4.1-r2.patch`。
- 包版本更新为 `luci-app-mt5700 2.4.1-r2`。

## v6（2026-12-26）

- 分区策略调整：eMMC 启动保留固定 4 GiB 的 p3 作为 `rootfs_data`；SD 卡启动时将 p3 扩展至卡末端并调整 F2FS。
- 新增/调整 `79_h69k_resize_f2fs`、fstools 的 MBR 分区名补丁以及相关镜像脚本。

## v5（2026-12-26）

- 固化 QuickStart 首页布局与 MT5700 卡片：更新 `luci-app-quickstart-mt5700` 的 Lua 控制器、CSS、JS 与卡片描述。
- 通过 `zzz-h69k-quickstart-layout` 在首次启动和升级后保证 QuickStart 布局包含 `plugin.mt5700`。
- 修复 QuickStart 菜单缓存与卡片显示问题；详细说明见 `docs/QUICKSTART_V5.md`。

## v4 及以前（2026-12-26）

- 完成 H69K 基础 LEDE 25.12 构建，集成 MT5700M-CN、双 RTL8125 网口、PWM 风扇控制、Argon 主题、Docker、OpenClash、PassWall、MosDNS、OLED、ksmbd、ttyd、WireGuard 等组件。
- 修复 MT5700M 接口加载、固定 LAN MAC、USB NCM 网卡重命名为 `usb0`、默认网络/防火墙区域、DNS 自动获取和 QuickStart `planb` 遗留等问题。
- 集成 OpenAppFilter、UPnP、文件管理及 TurboACC 6.18 适配；恢复 iptables 1.8.7 的 `900-bcm-fullconenat.patch` 后构建通过。
- 将 default-settings 中的 H69K 默认脚本和布局文件固定到仓库 `files/default-settings/`。