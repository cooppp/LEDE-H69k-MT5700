---
name: h69k-lede-mt5700-build
description: 构建、修改和验证 HINLINK OPC-H69K（RK3568 + MT5700M-CN）的 LEDE/OpenWrt 固件。适用于处理 h69k、H69K、opc-h69k、MT5700M-CN、coolsnowwolf/lede 编译、PassWall/Xray/Geoview/ChinaDNS-NG 版本匹配、Rufus SD 卡 F2FS overlay 残留修复、分区策略、固件裁剪、构建产物校验和 GitHub Releases 发布等任务。
---

# H69K LEDE / MT5700 固件构建

## 资源

- 本地工程：`D:\H69K-LEDE\LEDE-H69k-MT5700`
- GitHub 仓库：`https://github.com/cooppp/LEDE-H69k-MT5700`
- 编译虚拟机：`ssh -i D:\H69K-LEDE\vm\id_ed25519 -p 2222 -o StrictHostKeyChecking=no -o UserKnownHostsFile=NUL builder@127.0.0.1`，源码在 `/home/builder/lede`
- 完整版本固定与命令：[references/build-v9.md](references/build-v9.md)
- 产物校验：`python3 scripts/verify-v9-artifacts.py <artifacts-dir>`

## 快速流程

1. 先检查当前仓库和虚拟机状态，不要覆盖用户未提交的修改：

   ```bash
   cd /home/builder/lede
   git status --short
   grep -E '^CONFIG_TARGET_(rockchip|hinlink)' .config
   ```

2. 修改配置或补丁时，保持以下约束：

   - 基础源码固定为 `coolsnowwolf/lede` commit `bd19c6c57a42e104f1880ef613287c345b688db7`；内核为 Linux 6.18.71。
   - `luci-app-passwall` 为 `26.12.26-r1` 时，`xray-core` 必须为 `26.12.22-r1` 或更高，并保持 `CONFIG_XRAY_CORE_NAIVE` 关闭。
   - `luci-app-mt5700` 使用 `2.4.1-r2` 补丁，保留锁频后 `CFUN=0` 遗留修复。
   - 保留 `gen_image_generic.sh` 对 raw 镜像的 16 MiB 零填充，以及 `platform.sh` 在 H69K sysupgrade 时跳过 p3 的逻辑；这两项用于处理 Rufus 写 SD 卡后的旧 F2FS overlay 残留。
   - 分区策略：eMMC 启动使用固定 4 GiB 的 p3 作为 `rootfs_data`；SD 卡启动时 p3 扩展到卡末端并调整 F2FS。

3. 构建前清理旧的 H69K 产物，避免拿错旧文件：

   ```bash
   cd /home/builder/lede
   export PATH="/home/builder/.cargo/bin:$PATH"
   export CARGO_HOME="/home/builder/.cargo"
   export RUSTUP_HOME="/home/builder/.rustup"
   export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_MUSL_LINKER="aarch64-openwrt-linux-musl-gcc"
   export CC_aarch64_unknown_linux_musl="aarch64-openwrt-linux-musl-gcc"
   export AR_aarch64_unknown_linux_musl="aarch64-openwrt-linux-musl-ar"
   export GOPROXY="https://goproxy.cn,direct"
   export GOSUMDB="off"
   export npm_config_registry="https://registry.npmmirror.com"
   export NPM_CONFIG_REGISTRY="https://registry.npmmirror.com"
   make target/linux/install -j$(nproc)
   rm -f bin/targets/rockchip/armv8/*hinlink_opc-h69k*
   make -j$(nproc)
   ```

   也可以直接执行 `build/build-h69k-v9.sh`；若编译路径不是 `/home/builder/lede`，先修改脚本中的路径和日志位置。

4. 构建后校验产物，重点检查以下文件：

   ```bash
   cd /home/builder/lede/bin/targets/rockchip/armv8
   sha256sum -c sha256sums
   grep -E '^(Package: (luci-app-passwall|xray-core|geoview|chinadns-ng|luci-app-mt5700|luci-app-quickstart-mt5700|luci-app-fan-h69k)|Version:)' openwrt-rockchip-armv8-hinlink_opc-h69k.manifest
   ```

   OpenWrt sysupgrade 的 `.img.gz` 尾部附带 sysupgrade 元数据，直接运行 `gzip -t` 会返回 rc=2 并提示 trailing garbage ignored，这是正常的；用上面的 Python 校验脚本的 zlib 流检查代替。

   有 raw 镜像时同时运行：

   ```bash
   python3 /path/to/h69k-lede-mt5700-build-agent-skill/scripts/verify-v9-artifacts.py .
   ```

   v9 基准值：sysupgrade `.img.gz` 为 `176,584,878` bytes，SHA-256 `536eca01c79bc2a128cde767ffbbe0bb0a4bf02f64279a2666e8eed24cfc3f9d`；raw `.img` 为 `721,420,288` bytes（688 MiB），末尾 16 MiB 必须全零。

5. 发布时上传固件和关键构建产物到 GitHub Releases（标签 `v9` 或新的版本标签）：sysupgrade `.img.gz`、raw `.img`、`sha256sums`、manifest、`profiles.json`、各 `*.buildinfo` 以及 `hinlink-h68k-rk3568-idbloader.img`、`hinlink-h68k-rk3568-u-boot.itb`。公开 Release 说明只写版本、目标、内核与校验信息，不写未要求的修复清单。

## 常见故障

- **PassWall 启动失败并提示 Xray 版本过低**：确认 `xray-core` 为 `26.12.22-r1`，`CONFIG_XRAY_CORE_NAIVE` 未被开启。
- **Rufus 写 SD 卡后旧配置残留**：检查 `patches/feeds/v9/gen_image_generic.sh` 的 `USERDATA_WIPE_MB=16` 和 `platform.sh` 的 p3 跳过逻辑是否已生效。
- **eMMC 与 SD 分区大小不一致**：确认首次启动脚本 `79_h69k_resize_f2fs` 与 fstools 的 MBR 分区名补丁都存在。
- **feed 漂移导致复现失败**：按 `releases/v9/feeds.buildinfo` 将各 feed 固定到记录的 commit 后再编译。
- **编译缓存导致产物不一致**：清理 `bin/targets/rockchip/armv8/*hinlink_opc-h69k*`，必要时删除对应 `build_dir/` 下目标包目录后重编。
