#!/bin/bash
cd /home/builder/lede || exit 1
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
date +%s > /home/builder/build-v9fix.start
rm -f /home/builder/build-v9fix.exit
make target/linux/install -j$(nproc) > /home/builder/build-v9fix-pre.log 2>&1 || { echo $? > /home/builder/build-v9fix.exit; exit 1; }
rm -f bin/targets/rockchip/armv8/*hinlink_opc-h69k*
make -j$(nproc) > /home/builder/build-v9fix.log 2>&1
rc=$?
date +%s > /home/builder/build-v9fix.end
echo $rc > /home/builder/build-v9fix.exit
exit $rc
