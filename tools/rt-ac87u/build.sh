#!/usr/bin/env bash
# Run from the repository root with a local copy of the ASUS GPL archive.
set -euo pipefail

zip=${1:-GPL_RT_AC87U_300438252545.zip}
sha=2472da22cbdf48dea4cd10b404deebc0fd5e7bfa7e8131765ec3c65545d38606
sdk=release/src-rt-6.x.4708
tc=hndtools-arm-linux-2.6.36-uclibc-4.5.3
revision=$(git rev-parse --short HEAD)
out=rt-ac87u-build-$revision
mkdir -p "$out"
printf '%s  %s\n' "$sha" "$zip" | shasum -a 256 -c -
docker build -t rt-ac87u-builder - < tools/rt-ac87u/Dockerfile
container=$(docker run -d --network none rt-ac87u-builder sleep infinity)
trap 'docker rm -f "$container" >/dev/null' EXIT

git archive HEAD release/image release/src release/src-rt "$sdk" | docker cp - "$container:/build"
docker exec -i "$container" sh < tools/rt-ac87u/prepare.sh
unzip -p "$zip" '*.tgz' | docker exec -i "$container" tar xzf - -C /opt --strip-components=3 \
    "asuswrt/$sdk/toolchains/$tc" "asuswrt/$sdk/include/d11.h" \
    asuswrt/release/src/router/APP-IPK/AiCloud-tmp/CONTROL/control-{aicloud,smartsync-arm}
docker exec -w "/build/$sdk" "$container" ln -sfn /opt/toolchains toolchains
docker exec -w "/build/$sdk" "$container" cp /opt/include/d11.h include/
docker exec "$container" cp -R /opt/router/APP-IPK release/src/router/
docker exec -w "/build/$sdk" "$container" make "BUILDREV=-g$revision" "PARALLEL_BUILD=-j${JOBS:-6}" rt-ac87u 2>&1 | tee "$out/build.log"
docker cp tools/rt-ac87u/verify.py "$container:/build/verify.py"
docker exec -w "/build/$sdk" "$container" bash -ec 'python3 /build/verify.py image/RT-AC87U_*.trx'
image=RT-AC87U_384.13_10-g$revision.trx
docker cp "$container:/build/$sdk/image/$image" "$out/"
(cd "$out" && shasum -a 256 "$image" | tee "$image.sha256")
