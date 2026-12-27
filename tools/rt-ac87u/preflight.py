"""Compare a TRX with read-only RT-AC87U model and MTD output."""

import argparse
from pathlib import Path
import re
import sys

from verify import check_header, require


def check_device(report, image_size):
    model, _, table = report.strip().partition("\n")
    require(model.strip() == "RT-AC87U", "Expected RT-AC87U product ID on the first line")
    sizes = []
    for line in table.splitlines():
        if not line.lstrip().startswith("mtd"):
            continue
        entry = re.fullmatch(r'mtd\d+:\s+([0-9a-fA-F]+)\s+[0-9a-fA-F]+\s+"([^"]+)"', line.strip())
        require(entry, "Malformed /proc/mtd entry")
        size, name = entry.groups()
        require(name not in ("linux2", "rootfs2"), "Dual-image layout requires manual review")
        if name == "linux":
            sizes.append(int(size, 16))

    require(len(sizes) == 1, "Expected exactly one linux partition")
    require(image_size <= sizes[0], f"Image exceeds linux partition by {image_size - sizes[0]} bytes")
    return sizes[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("report", type=argparse.FileType("r"), nargs="?", default=sys.stdin)
    args = parser.parse_args()
    data = args.image.read_bytes()
    check_header(data)
    size = check_device(args.report.read(), len(data))
    print(f"RT-AC87U linux partition {size} bytes, nominal margin {size - len(data)} bytes")
    print("Size check only. NAND health, boot and recovery remain unverified.")


if __name__ == "__main__":
    main()
