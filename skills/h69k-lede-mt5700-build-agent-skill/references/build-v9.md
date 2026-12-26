# H69K LEDE v9 基线参考

## 当前基线（v9，2026-12-26）

- 工程仓库：`https://github.com/cooppp/LEDE-H69k-MT5700`
- 本地工程目录：`D:\H69K-LEDE\LEDE-H69k-MT5700`
- 本地产物目录：`D:\H69K-LEDE\artifacts-v9`
- 目标平台：`rockchip/armv8`，设备 `hinlink,opc-h69k`
- 基础源码：`coolsnowwolf/lede` commit `bd19c6c57a42e104f1880ef613287c345b688db7`（`r0-bd19c6c5`）
- 内核：Linux `6.18.71`
- 构建环境：Ubuntu 22.04.5 LTS，8 vCPU / 16 GiB
- 虚拟机：`builder@127.0.0.1:2222`，源码目录 `/home/builder/lede`
- 虚拟机日志：`/home/builder/build-v9fix.log`、`build-v9fix-pre.log`、`build-v9fix.exit`

## feeds 固定提交

| feed | 仓库 | commit |
|---|---|---|
| packages | `coolsnowwolf/packages` | `3db398f` |
| luci | `coolsnowwolf/luci` | `35fc994` |
| routing | `coolsnowwolf/routing` | `2d0f967` |
| telephony | `coolsnowwolf/telephony` | `d3bcb15` |
| helloworld | `fw876/helloworld` | `796672b` |
| video | `coolsnowwolf/video` | `3a27d96` |
| nas_packages | `linkease/nas-packages` | `7fd4f8d` |
| nas_luci | `linkease/nas-packages-luci` | `a5b59a9` |
| istore | `linkease/istore` | `326d21c` |

## 关键软件包版本（v9）

| 包 | 版本 | 来源/说明 |
|---|---|---|
| `luci-app-passwall` | `26.12.26-r1` | 上游 tag `26.12.26-1`，commit `e32f9c4320fb316afb6c32cef9b5882f667a67f1` |
| `xray-core` | `26.12.22-r1` | 满足 PassWall `xray_min_version = 26.12.22`；关闭 `CONFIG_XRAY_CORE_NAIVE` |
| `geoview` | `0.2.9-r1` | 上游 release 0.2.9 |
| `chinadns-ng` | `2025.08.09-r1` | aarch64 rockchip 资产 `chinadns-ng+wolfssl@aarch64-linux-musl@generic+v8a@fast+lto` |
| `luci-app-mt5700` | `2.4.1-r2` | 包含锁频 `CFUN=0` 遗留修复补丁 |
| `luci-app-quickstart-mt5700` | `0.1.25-r1` | MT5700 卡片与 H69K QuickStart 布局 |
| `luci-app-fan-h69k` | `1.3-r25` | 覆盖 `hinlinkfan.lua`，依赖 `kmod-hwmon-pwmfan` |

## 从零构建要点

完整可复制命令见仓库 `README.md` 的“从零复现”。最小顺序如下：

1. 克隆 `coolsnowwolf/lede` 并 checkout `bd19c6c57a42e104f1880ef613287c345b688db7`。
2. 复制 `build/feeds.conf.default`，`./scripts/feeds update -a`，按上表固定各 feed commit 后 `./scripts/feeds install -a`。
3. 应用 `patches/lede/0001-lede-h69k.patch`，复制 `patches/lede/extra/` 下 firewall4、fstools、generic-6.18 补丁。
4. 复制 `files/default-settings/*` 到 `package/lean/default-settings/files/`。
5. 放入自定义包：
   - `luci-app-mt5700`：`qqzwqq/luci-app-mt5700` commit `cab0dc753af3bc3bc1b11b3ccf038660139e5d88`，应用 `patches/packages/luci-app-mt5700-v2.4.1-r2.patch`。
   - `luci-app-quickstart-mt5700`：`qqzwqq/H69K-iStoreOS` 的 `build-25.12` 分支 commit `bec9fa7519acbe5e86710175725249b736347367`，按 README 解压应用 `patches/packages/luci-app-quickstart-mt5700.patch.xz.b64`。
   - `luci-app-fan-h69k`：上游 `1.3-25` 包源码，应用 `patches/packages/luci-app-fan-h69k-hinlinkfan.patch`。
   - `OpenAppFilter`：`destan19/OpenAppFilter` commit `282ea05`；确认 `luci.mk` 引用路径。
   - TurboACC：执行 `scripts/add_turboacc_6.18.sh` 后恢复 iptables `900-bcm-fullconenat.patch`。
6. 更新 feed 包：PassWall 上游 tag 目录替换；Xray 用 `patches/feeds/v8/xray-core-Makefile-26.12.22` 并删除旧 110~180 补丁；Geoview/ChinaDNS-NG 用 `patches/feeds/v9/` 完整 Makefile 替换。
7. 解压配置：`base64 -d config/lede-h69k.config.xz.b64 | xz -dc > .config`，`make defconfig`，执行 `build/build-h69k-v9.sh`。

## v9 构建修复/注意事项

- **PassWall 与 Xray 版本匹配**：PassWall 的 `util_xray.lua` 要求 Xray ≥ `26.12.22`，必须使用 `xray-core 26.12.22-r1`，且关闭 `CONFIG_XRAY_CORE_NAIVE`，避免无源码 Naive/Cronet 依赖。
- **Rufus SD 卡旧 overlay 残留**：`patches/feeds/v9/gen_image_generic.sh` 将 raw 镜像零填充扩展到 p3 起始后 16 MiB（`USERDATA_WIPE_MB=16`）；`patches/feeds/v9/platform.sh` 在 H69K sysupgrade 时跳过 p3，保留 overlay。
- **分区策略**：eMMC 启动保留固定 4 GiB p3 作为 `rootfs_data`；SD 启动自动扩展 p3 到卡末端并调整 F2FS。
- **MT5700 锁频**：`luci-app-mt5700 2.4.1-r2` 补丁处理锁频过程 `CFUN=0` 遗留问题。

## v9 产物

| 文件 | 大小（bytes） | 备注 |
|---|---:|---|
| `openwrt-rockchip-armv8-hinlink_opc-h69k-squashfs-sysupgrade.img.gz` | `176584878` | sysupgrade 固件；SHA-256 `536eca01c79bc2a128cde767ffbbe0bb0a4bf02f64279a2666e8eed24cfc3f9d` |
| `openwrt-rockchip-armv8-hinlink_opc-h69k-squashfs-sysupgrade.img` | `721420288` | SD 卡原始镜像（688 MiB）；p3 起始 `1376256` sectors，末尾 16 MiB 为零 |
| `openwrt-rockchip-armv8-hinlink_opc-h69k.manifest` | `15066` | 软件包清单 |
| `profiles.json` | `1991` | profile 元数据 |
| `sha256sums` | `577` | 原始产物 SHA-256 列表 |
| `config.buildinfo` | `9432` | 构建配置 |
| `feeds.buildinfo` | `610` | feeds 提交记录 |
| `version.buildinfo` | `12` | `r0-bd19c6c5` |
| `hinlink-h68k-rk3568-idbloader.img` | `188416` | 引导镜像 |
| `hinlink-h68k-rk3568-u-boot.itb` | `1288192` | U-Boot FIT 镜像 |

发布到 GitHub Releases 时上传上述文件；`v9` 公开说明不写修复清单，仅保留版本、目标、内核、校验信息和使用说明。

## 常见核对命令

```bash
cd /home/builder/lede/bin/targets/rockchip/armv8
sha256sum -c sha256sums
python3 verify-v9-artifacts.py .
```

注：OpenWrt sysupgrade `.img.gz` 尾部带有 sysupgrade 元数据，`gzip -t` 会报 `trailing garbage ignored` 并返回 rc=2，不代表压缩流损坏；使用脚本的 zlib 流检查即可。
