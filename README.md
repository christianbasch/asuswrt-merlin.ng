## RT-AC87U legacy branch

This experimental branch starts at Merlin `384.13_10`. It retains the legacy
kernel and SDK. The security backports cover selected components only.
Treat images as unverified until tested on an RT-AC87U.

The RT-AC87U Broadcom driver, authentication daemon and wireless
event daemon come from
[ASUS 382_52545](https://dlcdnets.asus.com/pub/ASUS/wireless/RT-AC87U/GPL_RT_AC87U_300438252545.zip).
Both daemons depend on `libqcsapi_client.so.1`, which the Quantenna profile installs.
The Quantenna firmware, bootloader and `wl` utility match the ASUS archive.
The DNS and DHCP service uses Merlin's dnsmasq 2.85 from `4edb0e4f86` plus
the DHCPv6 fix from `3e52ba22b6`.

### Build for RT-AC87U

With Docker, run the following from the root of this branch. Docker needs
32-bit x86 execution support for the ASUS tools. On ARM hosts this requires
i386 emulation. The script uses the committed sources at `HEAD`, verifies
the ZIP, and runs the firmware build without network access.

```bash
tools/rt-ac87u/build.sh /path/to/GPL_RT_AC87U_300438252545.zip
```

Look in `rt-ac87u-build-<revision>/` for the log and image. The verifier
checks the TRX, decompresses the kernel, extracts SquashFS and checks the
ARM binaries and their direct library dependencies. Its 62 MiB limit assumes
the standard single-image NAND layout with 2 MiB reserved for boot and
NVRAM. Confirm the actual Linux partition size on the device before use.

### Check the router before hardware testing

From an existing router shell, capture the output of these read-only commands
in a local text file named `device.txt`. Put the product ID on the first line
and the complete partition table below it.

```sh
nvram get productid
cat /proc/mtd
```

On the build host, run the following with Python 3.

```bash
python3 tools/rt-ac87u/preflight.py /path/to/firmware.trx device.txt
```

The check validates the TRX header, checksum and compressed kernel, then
compares its size with the reported `linux` partition. The `rootfs` partition
overlaps it. Dual-image layouts require manual review. A passing result cannot
confirm usable NAND capacity, bootloader acceptance, boot or radio operation.

### Manual Linux build

Use a fresh checkout on a case-sensitive Linux filesystem with the Merlin
build dependencies and support for 32-bit x86 executables. The compiler
requires the 32-bit ELF, zlib and C++ runtime libraries. From the repository
root, place the ASUS ZIP there and run the following in Bash. The archive
provides the compiler, the Broadcom header required by `rc/sysdeps/init-broadcom.c`
and the AiCloud and Smart Sync package metadata.
The commands replace the checkout's developer-specific toolchain symlink.

```bash
set -eo pipefail
zip=GPL_RT_AC87U_300438252545.zip
echo "2472da22cbdf48dea4cd10b404deebc0fd5e7bfa7e8131765ec3c65545d38606  $zip" | sha256sum -c -
sdk=release/src-rt-6.x.4708
tc=hndtools-arm-linux-2.6.36-uclibc-4.5.3
tools=$(mktemp -d)
unzip -p "$zip" '*.tgz' | tar -xz -C "$tools" --strip-components=3 \
    "asuswrt/$sdk/toolchains/$tc" "asuswrt/$sdk/include/d11.h" \
    asuswrt/release/src/router/APP-IPK/AiCloud-tmp/CONTROL/control-{aicloud,smartsync-arm}
cp "$tools/include/d11.h" "$sdk/include/"
cp -R "$tools/router/APP-IPK" release/src/router/
test -L "$sdk/toolchains"
ln -sfn "$tools/toolchains" "$sdk/toolchains"
export PATH="$PATH:$tools/toolchains/$tc/bin"
export LD_LIBRARY_PATH="$tools/toolchains/$tc/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
sh tools/rt-ac87u/prepare.sh
BUILDREV=y make -C "$sdk" rt-ac87u
```

`BUILDREV=y` adds the Git revision to distinguish local builds from the
original release. Keep the extracted toolchain directory for rebuilds.

asuswrt-merlin New Gen (version 382.xx and higher)
==================================================

#### Please do not use Github's Issue tracker for support requests.  Use the support forums at [SNBForums](https://www.snbforums.com/forums/asuswrt-merlin.42/) instead.  The issue tracker is for development/bug tracking purposes only!

Asuswrt-Merlin is an enhanced version of Asuswrt, the firmware used by Asus's modern routers.

The goal of this project is to fix issues and bring some minor functionality adjustments to the 
original Asus firmware.  While some features do get added, this is not the main focus of this project.  
It is not meant to replace existing projects such as Tomato or DD-WRT, but rather to offer an alternative 
for people who prefer the original firmware featureset.

This is the new development branch, originally based on Asus's 
3.0.0.4.382_xxxx firmware release.  Development of the 380.xx 
legacy branch has been dropped.

Please consult the Wiki for an up-to-date list of supported models:

https://github.com/RMerl/asuswrt-merlin.ng/wiki/Supported-Devices
