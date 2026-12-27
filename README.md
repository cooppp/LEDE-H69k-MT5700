# LEDE-H69k-MT5700

HINLINK OPC-H69K（RK3568 / ARM64）专用 LEDE 25.12 定制工程，面向板载 MT5700M-CN 5G 模组、双 RTL8125 网口、PWM 风扇与 H69K QuickStart 界面进行适配。

本仓库保存可复现的**源码补丁、配置、构建脚本、默认脚本和版本校验信息**，不包含编译产物、虚拟机镜像、`build_dir`/`staging_dir` 缓存、固件大二进制或任何密钥。

## 当前版本

- 版本：v2026.12.27（2026-12-27 日期版本，固件版本 `R26.12.27`）
- 目标：`rockchip/armv8`，设备 `hinlink,opc-h69k`
- 基础源码：coolsnowwolf/lede `bd19c6c57a42e104f1880ef613287c345b688db7`（version.buildinfo: `r0-bd19c6c5`）
- 内核：Linux 6.18.71
- 固件：`openwrt-rockchip-armv8-hinlink_opc-h69k-squashfs-sysupgrade.img.gz`（176,271,602 bytes）
- SHA-256：`9a045baf613d68c88f9c4a0ee6665185e471c4d46a86ebe8e222a6e60bed1a25`
- raw 镜像：721,420,288 bytes（688 MiB；p3 start=1376256 sectors，672 MiB，p3 前 16 MiB 全零）

### 关键软件包

| 软件包 | 版本 | 说明 |
|---|---|---|
| `luci-app-passwall` | 26.12.26-r1 | 上游 tag `26.12.26-1` |
| `xray-core` | 26.12.22-r1 | 满足 PassWall `xray_min_version = 26.12.22` |
| `geoview` | 0.2.9-r1 | 上游 release 0.2.9 |
| `chinadns-ng` | 2025.08.09-r1 | aarch64 rockchip 资产 `chinadns-ng+wolfssl@aarch64-linux-musl@generic+v8a@fast+lto` |
| `luci-app-mt5700` | 2.4.1-r2 | 含 v7 锁频流程修复（CFUN=0 遗留） |
| `luci-app-quickstart-mt5700` | 0.1.25-r1 | MT5700 信号/流量卡片与 H69K QuickStart 布局 |
| `luci-app-fan-h69k` | 1.3-r25 | 覆盖 `hinlinkfan.lua`，依赖 `kmod-hwmon-pwmfan` |

## 目录结构

```text
build/
  build-h69k.sh             # 日期版本构建脚本（日志前缀 build-R<YY.M.D>）
  build-h69k-v9.sh          # v9 构建脚本（历史版本）
  feeds.conf.default        # LEDE feeds 配置
config/
  lede-h69k.config.xz.b64   # 最终 .config（xz 压缩后 base64）
patches/
  lede/
    0001-lede-h69k.patch    # LEDE 已跟踪文件修改（git apply）
    extra/                  # 未跟踪补丁：firewall4 / fstools / generic-6.18
  packages/
    luci-app-mt5700-v2.4.1-r2.patch
    luci-app-quickstart-mt5700.patch.xz.b64   # 原 patch 的 xz+base64（体积较大故压缩）
    luci-app-quickstart-h69k.patch             # QuickStart feed 菜单缓存与流量卡铺满补丁
    apply-quickstart-appjs-h69k.py            # 清理 QuickStart 压缩 app.js 中多余菜单项
    luci-app-store-h69k.patch                 # iStore installed 空数组与 zh-cn 翻译补丁
    luci-app-fan-h69k-hinlinkfan.patch
  feeds/
    v8/                     # xray-core 26.12.22 Makefile 及 diff
    v9/                     # PassWall / Geoview / ChinaDNS-NG 升级差异和 overlay 修复 diff
files/
  default-settings/         # default-settings 包中新增的 H69K 脚本与布局文件
scripts/
  add_turboacc_6.18.sh      # TurboACC 6.18 适配脚本（来自 mufeng05/turboacc）
releases/
  v9/                       # v9 文本元数据（不含固件）
  v2026.12.27/              # v2026.12.27 变更的 sha256sums 与 profiles.json
docs/
  QUICKSTART_V5.md          # QuickStart v5 布局/卡片说明
```

## 从零复现

以下命令默认在 Linux 编译环境执行，工作目录为 `~/lede`；如果路径不同，请同步调整 `build/build-h69k.sh` 中的 `/home/builder/lede` 和日志路径。本次构建环境为 Ubuntu 22.04.5 LTS，8 vCPU / 16 GiB。

### 1. 拉取基础源码与 feeds

```bash
git clone https://github.com/coolsnowwolf/lede.git ~/lede
cd ~/lede
git checkout bd19c6c57a42e104f1880ef613287c345b688db7

cp /path/to/LEDE-H69k-MT5700/build/feeds.conf.default ./feeds.conf.default
./scripts/feeds update -a
```

为对齐 v2026.12.27（feeds 提交与 v9 相同），建议把 feeds 固定到 `releases/v9/feeds.buildinfo` 中的提交：

```bash
git -C feeds/packages checkout 3db398f
git -C feeds/luci checkout 35fc994
git -C feeds/routing checkout 2d0f967
git -C feeds/telephony checkout d3bcb15
git -C feeds/helloworld checkout 796672b
git -C feeds/video checkout 3a27d96
git -C feeds/nas_packages checkout 7fd4f8d
git -C feeds/nas_luci checkout a5b59a9
git -C feeds/istore checkout 326d21c
./scripts/feeds install -a
```

### 2. 应用 LEDE 补丁和 H69K 默认文件

```bash
cd ~/lede
git apply /path/to/LEDE-H69k-MT5700/patches/lede/0001-lede-h69k.patch

cp /path/to/LEDE-H69k-MT5700/patches/lede/extra/100-firewall4-hw-offload-ipv4-only-and-vendor-hnat.patch package/network/config/firewall4/patches/
cp /path/to/LEDE-H69k-MT5700/patches/lede/extra/0600-partname-mbr-rootfs-data.patch package/system/fstools/patches/
cp /path/to/LEDE-H69k-MT5700/patches/lede/extra/951-disable-unused-functions.patch target/linux/generic/hack-6.18/

cp /path/to/LEDE-H69k-MT5700/files/default-settings/* package/lean/default-settings/files/
```

### 2.1 应用 feed 补丁

```bash
cd ~/lede
(cd feeds/nas_luci/luci/luci-app-quickstart && patch -p1 < /path/to/LEDE-H69k-MT5700/patches/packages/luci-app-quickstart-h69k.patch)
python3 /path/to/LEDE-H69k-MT5700/patches/packages/apply-quickstart-appjs-h69k.py feeds/nas_luci/luci/luci-app-quickstart/htdocs/luci-static/quickstart/app.js
(cd feeds/istore/luci/luci-app-store && patch -p1 < /path/to/LEDE-H69k-MT5700/patches/packages/luci-app-store-h69k.patch)
```

QuickStart 补丁修复菜单缓存和多余菜单项、首页网络流量卡在安装/未安装 FastNet 时均铺满卡片行高；iStore 补丁修复无已安装应用时 `/cgi-bin/luci/admin/store/installed` 返回 `[]`，并提供 zh-cn 翻译。

### 3. 放入自定义软件包

```bash
# luci-app-mt5700：上游基础源码 + v7 锁频修复补丁
git clone https://github.com/qqzwqq/luci-app-mt5700.git ~/lede/package/luci-app-mt5700
git -C ~/lede/package/luci-app-mt5700 checkout cab0dc753af3bc3bc1b11b3ccf038660139e5d88
(cd ~/lede/package/luci-app-mt5700 && patch -p1 < /path/to/LEDE-H69k-MT5700/patches/packages/luci-app-mt5700-v2.4.1-r2.patch)

# luci-app-quickstart-mt5700：取 H69K-iStoreOS 25.12 分支包源码后应用 QuickStart 补丁
git clone -b build-25.12 https://github.com/qqzwqq/H69K-iStoreOS.git ~/h69k-ref-25
git -C ~/h69k-ref-25 checkout bec9fa7519acbe5e86710175725249b736347367
cp -a ~/h69k-ref-25/luci-app-quickstart-mt5700-source ~/lede/package/luci-app-quickstart-mt5700
base64 -d /path/to/LEDE-H69k-MT5700/patches/packages/luci-app-quickstart-mt5700.patch.xz.b64 | xz -dc > /tmp/luci-app-quickstart-mt5700.patch
(cd ~/lede/package/luci-app-quickstart-mt5700 && patch -p1 < /tmp/luci-app-quickstart-mt5700.patch)

# luci-app-fan-h69k：上游 1.3-25 包 + H69K 的 hinlinkfan.lua 覆盖
cp -a ~/h69k-ref-25/luci-app-fan-h69k-build-source-1.3-25.zip /tmp/
mkdir -p ~/fan-src && unzip -q /tmp/luci-app-fan-h69k-build-source-1.3-25.zip -d ~/fan-src
cp -a ~/fan-src/luci-app-fan-h69k-build-source ~/lede/package/luci-app-fan-h69k
(cd ~/lede/package/luci-app-fan-h69k && patch -p1 < /path/to/LEDE-H69k-MT5700/patches/packages/luci-app-fan-h69k-hinlinkfan.patch)

# OpenAppFilter：检出 destan19/OpenAppFilter commit 282ea05 到 package/OpenAppFilter
# 如 luci-app-oaf/Makefile 中的 luci.mk 引用不是 feeds 路径，改为：
# include $(TOPDIR)/feeds/luci/luci.mk

# TurboACC 6.18：在 lede 根目录执行脚本；执行后必须恢复 iptables 原补丁（本树为 iptables 1.8.7）
(cd ~/lede && bash /path/to/LEDE-H69k-MT5700/scripts/add_turboacc_6.18.sh)
git -C ~/lede checkout -- package/network/utils/iptables/patches/900-bcm-fullconenat.patch
```

### 4. 更新 feed 中的 PassWall / Xray / Geoview / ChinaDNS-NG

```bash
cd ~/lede

# PassWall 26.12.26-1：用上游 tag 的 luci-app-passwall 目录替换
# https://github.com/Openwrt-Passwall/openwrt-passwall/releases/tag/26.12.26-1
# commit: e32f9c4320fb316afb6c32cef9b5882f667a67f1
rm -rf feeds/luci/applications/luci-app-passwall
cp -a <passwall-tag-26.12.26-1>/luci-app-passwall feeds/luci/applications/luci-app-passwall

# Xray 26.12.22：替换 Makefile，删除已被上游吸收/不再适用的 110~180 补丁
cp /path/to/LEDE-H69k-MT5700/patches/feeds/v8/xray-core-Makefile-26.12.22 feeds/packages/net/xray-core/Makefile
rm -f feeds/packages/net/xray-core/patches/110-*.patch \
      feeds/packages/net/xray-core/patches/120-*.patch \
      feeds/packages/net/xray-core/patches/130-*.patch \
      feeds/packages/net/xray-core/patches/140-*.patch \
      feeds/packages/net/xray-core/patches/150-*.patch \
      feeds/packages/net/xray-core/patches/160-*.patch \
      feeds/packages/net/xray-core/patches/170-*.patch \
      feeds/packages/net/xray-core/patches/180-*.patch

# Geoview 0.2.9
cp /path/to/LEDE-H69k-MT5700/patches/feeds/v9/geoview-Makefile-0.2.9 feeds/packages/net/geoview/Makefile

# ChinaDNS-NG 2025.08.09
cp /path/to/LEDE-H69k-MT5700/patches/feeds/v9/chinadns-ng-Makefile-2025.08.09 feeds/packages/net/chinadns-ng/Makefile
```

注：`patches/feeds/v8/xray-core-Makefile-26.12.22` 基于 v9 最终产物所用 Makefile；`patches/feeds/v9/` 下的 `.diff` 和 `versions.txt` 用于核对差异，原始升级替换以上面的完整文件/上游 tag 为准。

### 5. 写入配置并构建

```bash
cd ~/lede
base64 -d /path/to/LEDE-H69k-MT5700/config/lede-h69k.config.xz.b64 | xz -dc > .config

make defconfig
bash /path/to/LEDE-H69k-MT5700/build/build-h69k.sh
```

脚本将日志写入 `/home/builder/build-R26.12.27.log` 和 `-pre.log`，退出码写入 `/home/builder/build-R26.12.27.exit`。每次构建按 `YY.M.D` 自动生成版本前缀；如果编译环境路径不同，请先修改脚本中的 `cd /home/builder/lede` 和日志前缀。

## 校验信息

GitHub Releases 提供 v2026.12.27 固件及关键构建产物；文本元数据中：

- `releases/v2026.12.27/sha256sums`：v2026.12.27 原始产物校验值
- `releases/v2026.12.27/profiles.json`：本版本镜像校验值与 profile
- `config.buildinfo`、`feeds.buildinfo`、`version.buildinfo`、`openwrt-rockchip-armv8-hinlink_opc-h69k.manifest` 与 `releases/v9/` 相同（分别记录构建配置、feeds 提交、源码版本和软件包清单）

## 许可证与来源

本工程基于 [coolsnowwolf/lede](https://github.com/coolsnowwolf/lede)（GPL-2.0），并引用以下第三方项目，相关代码和二进制仍遵循其各自许可证：

- [Openwrt-Passwall/openwrt-passwall](https://github.com/Openwrt-Passwall/openwrt-passwall)
- [XTLS/Xray-core](https://github.com/XTLS/Xray-core)
- [snowie2000/geoview](https://github.com/snowie2000/geoview)
- [zfl9/chinadns-ng](https://github.com/zfl9/chinadns-ng)
- [qqzwqq/luci-app-mt5700](https://github.com/qqzwqq/luci-app-mt5700)
- [qqzwqq/H69K-iStoreOS](https://github.com/qqzwqq/H69K-iStoreOS)
- [destan19/OpenAppFilter](https://github.com/destan19/OpenAppFilter)
- [mufeng05/turboacc](https://github.com/mufeng05/turboacc)

完整 GPL-2.0 文本见 `LICENSE-GPL-2.0`，OpenWrt/LEDE 版权声明见 `COPYING`。