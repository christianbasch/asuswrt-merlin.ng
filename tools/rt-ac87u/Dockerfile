FROM debian:bookworm-slim
RUN dpkg --add-architecture i386 && apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    build-essential git file libelf1:i386 zlib1g:i386 libstdc++6:i386 libncurses5:i386 libssl-dev libncurses5-dev libelf-dev zlib1g-dev libtool libtool-bin libltdl-dev \
    automake autoconf autopoint gettext gawk bison flex pkg-config cmake patch python3 perl libxml2-utils gperf rsync unzip zip wget ca-certificates \
    xsltproc docbook-xsl docbook-xml texinfo bc bzip2 xz-utils squashfs-tools cpio gengetopt intltool libglib2.0-dev liblzo2-dev liblzma-dev libzstd-dev liblz4-dev libattr1-dev uuid-dev \
    && ln -sf /bin/bash /bin/sh && ln -s python3 /usr/bin/python && rm -rf /var/lib/apt/lists/*
ENV TC=/opt/toolchains/hndtools-arm-linux-2.6.36-uclibc-4.5.3
ENV PATH=$PATH:$TC/bin LD_LIBRARY_PATH=$TC/lib LC_ALL=C FORCE_UNSAFE_CONFIGURE=1
WORKDIR /build
