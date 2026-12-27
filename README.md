## RT-AC87U legacy branch

This experimental branch starts at Merlin `384.13_10`. It retains the legacy
kernel and SDK. The security backports cover selected components only.
Treat images as unverified until tested on an RT-AC87U.

The RT-AC87U Broadcom driver and authentication daemon come from
[ASUS 382_52545](https://dlcdnets.asus.com/pub/ASUS/wireless/RT-AC87U/GPL_RT_AC87U_300438252545.zip).
The daemon depends on `libqcsapi_client.so.1`, which the Quantenna profile installs.
The Quantenna firmware, bootloader and `wl` utility match the ASUS archive.
The DNS and DHCP service uses Merlin's dnsmasq 2.85 from `4edb0e4f86` plus
the DHCPv6 fix from `3e52ba22b6`.

### Build for RT-AC87U

Use a fresh checkout on a case-sensitive Linux filesystem with the Merlin
build dependencies and support for 32-bit x86 executables. The compiler
requires the 32-bit ELF, zlib and C++ runtime libraries. From the repository
root, place the ASUS ZIP there and run the following in Bash. This extracts
only the compiler and replaces the checkout's developer-specific symlink.

```bash
set -eo pipefail
zip=GPL_RT_AC87U_300438252545.zip
echo "2472da22cbdf48dea4cd10b404deebc0fd5e7bfa7e8131765ec3c65545d38606  $zip" | sha256sum -c -
sdk=release/src-rt-6.x.4708
tc=hndtools-arm-linux-2.6.36-uclibc-4.5.3
tools=$(mktemp -d)
unzip -p "$zip" '*.tgz' | tar -xz -C "$tools" --strip-components=4 "asuswrt/$sdk/toolchains/$tc"
test -L "$sdk/toolchains"
ln -sfn "$tools" "$sdk/toolchains"
export PATH="$tools/$tc/bin:$PATH"
export LD_LIBRARY_PATH="$tools/$tc/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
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
