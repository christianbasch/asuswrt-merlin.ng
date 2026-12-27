#!/bin/sh
set -eu

# Older GNU configure scripts predate ARM64 build hosts. Update only the
# container's working copies, leaving target architecture flags unchanged.
if [ "$(uname -m)" = aarch64 ]; then
    find release/src/router -type f \( -name config.sub -o -name config.guess \) -exec sh -c '
        for f do
            if ! grep -q aarch64 "$f"; then
                cp "/usr/share/misc/${f##*/}" "$f" || exit 1
            fi
        done
    ' sh {} +
fi
