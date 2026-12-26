#!/usr/bin/env python3
"""Validate H69K LEDE v9 build artifacts."""
import hashlib
import os
import sys
import zlib

EXPECTED_SYSUPGRADE_SIZE = 176_584_878
EXPECTED_SYSUPGRADE_SHA256 = (
    "536eca01c79bc2a128cde767ffbbe0bb0a4bf02f64279a2666e8eed24cfc3f9d"
)
EXPECTED_RAW_SIZE = 721_420_288
EXPECTED_RAW_ZERO_TAIL = 16 * 1024 * 1024
SYSUPGRADE_GZ = "openwrt-rockchip-armv8-hinlink_opc-h69k-squashfs-sysupgrade.img.gz"
RAW_IMG = "openwrt-rockchip-armv8-hinlink_opc-h69k-squashfs-sysupgrade.img"


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    artifact_dir = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    sums_path = os.path.join(artifact_dir, "sha256sums")
    if not os.path.isfile(sums_path):
        fail(f"missing {sums_path}")

    checked = 0
    with open(sums_path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                fail(f"bad sha256sums line: {line}")
            expected_hash, name = parts[0], parts[1].lstrip("*")
            target = os.path.join(artifact_dir, name)
            if not os.path.isfile(target):
                fail(f"missing file listed in sha256sums: {name}")
            actual_hash = sha256(target)
            if actual_hash != expected_hash:
                fail(f"SHA-256 mismatch for {name}: {actual_hash} != {expected_hash}")
            checked += 1

    gz_path = os.path.join(artifact_dir, SYSUPGRADE_GZ)
    if not os.path.isfile(gz_path):
        fail(f"missing {SYSUPGRADE_GZ}")
    if os.path.getsize(gz_path) != EXPECTED_SYSUPGRADE_SIZE:
        fail(
            f"unexpected sysupgrade size: {os.path.getsize(gz_path)} "
            f"!= {EXPECTED_SYSUPGRADE_SIZE}"
        )
    actual_gz_hash = sha256(gz_path)
    if actual_gz_hash != EXPECTED_SYSUPGRADE_SHA256:
        fail(
            f"unexpected sysupgrade SHA-256: {actual_gz_hash} "
            f"!= {EXPECTED_SYSUPGRADE_SHA256}"
        )
    decompressor = zlib.decompressobj(16 + zlib.MAX_WBITS)
    decompressed_size = 0
    with open(gz_path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            decompressed_size += len(decompressor.decompress(chunk))
    decompressed_size += len(decompressor.flush())
    if not decompressor.eof or decompressed_size != EXPECTED_RAW_SIZE:
        fail(
            f"gzip stream invalid: eof={decompressor.eof} "
            f"decompressed={decompressed_size}"
        )

    raw_path = os.path.join(artifact_dir, RAW_IMG)
    if os.path.isfile(raw_path):
        if os.path.getsize(raw_path) != EXPECTED_RAW_SIZE:
            fail(
                f"unexpected raw image size: {os.path.getsize(raw_path)} "
                f"!= {EXPECTED_RAW_SIZE}"
            )
        with open(raw_path, "rb") as handle:
            handle.seek(-EXPECTED_RAW_ZERO_TAIL, os.SEEK_END)
            remaining = EXPECTED_RAW_ZERO_TAIL
            while remaining:
                chunk = handle.read(min(1024 * 1024, remaining))
                if not chunk or any(chunk):
                    fail("raw image tail 16 MiB is not all zero")
                remaining -= len(chunk)
    else:
        print(f"SKIP: {RAW_IMG} not present in {artifact_dir}")

    print(f"OK: verified {checked} checksum entries and sysupgrade gzip integrity")
    print(f"OK: sysupgrade size={EXPECTED_SYSUPGRADE_SIZE} sha256={EXPECTED_SYSUPGRADE_SHA256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
