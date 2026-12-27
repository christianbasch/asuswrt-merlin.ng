"""Check an RT-AC87U TRX and unpack its SquashFS without running the firmware."""

import lzma
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import zlib


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_header(data):
    require(92 <= len(data) <= 62 * 1024 * 1024, "Outside the standard 62 MiB Linux partition")
    magic, size, crc, version, kernel, root, extra = struct.unpack_from("<4s6I", data)
    require(magic == b"HDR0" and version == 1 << 16, "Unexpected TRX format")
    require(size == len(data), "TRX length mismatch")
    require(crc == zlib.crc32(data[12:]) ^ 0xffffffff, "TRX CRC mismatch")
    require(kernel == 28 and kernel < root < size - 64 and extra == 0, "Invalid TRX offsets")
    require(data[-60:-48].rstrip(b"\0") == b"RT-AC87U", "Wrong ASUS product ID")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE, memlimit=64 << 20)
    raw = decoder.decompress(data[kernel:root], max_length=64 << 20)
    require(raw and decoder.eof and len(decoder.unused_data) <= 3, "Invalid LZMA kernel")
    require(data[root:root + 4] == b"hsqs", "Missing SquashFS")
    print(f"RT-AC87U TRX {size} bytes, CRC {crc:08x}, kernel {len(raw)} bytes, rootfs at {root}")
    return root


def check_files(fs):
    for name in ("bin/busybox", "sbin/rc", "usr/sbin/httpd", "usr/sbin/wlceventd",
                 "usr/sbin/nas", "usr/sbin/dnsmasq",
                 "usr/lib/libqcsapi_client.so.1", "rom/qtn/boot/topaz-linux.lzma.img"):
        path = fs / name
        require(path.is_file() and path.stat().st_size, f"Missing {name}")

    require((fs / "sbin/preinit").resolve() == fs / "sbin/rc", "Missing boot entry point")
    modules = fs / "lib/modules"
    drivers = list(modules.glob("*/kernel/drivers/net/wl.ko"))
    require(len(drivers) == 1, "Missing or ambiguous Broadcom module")
    driver = drivers[0]
    version = re.search(rb"vermagic=([^\0]+)", driver.read_bytes())
    require(version and version[1].startswith(b"2.6.36.4brcmarm "), "Unexpected wireless module version")
    module_dir = driver.parents[3]
    dependencies = (module_dir / "modules.dep").read_text()
    require(f"{driver.relative_to(module_dir)}:" in dependencies, "Missing wireless dependencies")
    for name in dependencies.replace(":", " ").split():
        require((module_dir / name).is_file(), f"Missing kernel module {name}")
    for path in modules.rglob("*.ko"):
        require(version[0] + b"\0" in path.read_bytes(), f"Kernel module version mismatch in {path}")

    count = 0
    for path in fs.rglob("*"):
        require(path.name != "core" and path.suffix != ".core", f"Crash dump in image: {path}")
        if path.is_symlink() or not path.is_file():
            continue
        with path.open("rb") as binary:
            header = binary.read(20)
        if header[:4] != b"\x7fELF":
            continue
        count += 1
        require(header[4:6] == b"\x01\x01" and header[18:20] == b"\x28\x00",
                f"Expected ARM ELF for {path}")
        dynamic = subprocess.check_output(["readelf", "-d", path], text=True)
        search = [fs / "lib", fs / "usr/lib"]
        for entry in re.findall(r"(?:RUNPATH|RPATH).*?\[(.*?)\]", dynamic):
            search.extend(fs / d.lstrip("/") for d in entry.split(":") if d.startswith("/"))
        for name in re.findall(r"NEEDED.*?\[(.*?)\]", dynamic):
            require(any((d / name).is_file() for d in search), f"{path} missing {name}")
    print(f"Checked {count} ARM ELF files and their direct library dependencies")


def main(image):
    data = image.read_bytes()
    root = check_header(data)
    with tempfile.TemporaryDirectory() as tmp:
        fs = Path(tmp) / "root"
        subprocess.run(["unsquashfs", "-no-progress", "-no-xattrs", "-o", str(root),
                        "-d", fs, image], check=True)
        check_files(fs)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
