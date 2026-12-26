#!/usr/bin/env bash
# Build the indieOS ISO.
#   ./build.sh            Docker if present, otherwise native (Debian, root)
#   ./build.sh --docker   force Docker
#   ./build.sh --native   force native
# Env: INDIEOS_DIST (sid), INDIEOS_MIRROR, INDIEOS_ALLOW_NO_SWITCH2=1
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
mode="${1:-}"
[ -n "$mode" ] || { command -v docker >/dev/null && mode=--docker || mode=--native; }

case "$mode" in
  --docker)
    # Build inside the container's own filesystem: debootstrap needs device
    # nodes, which bind mounts from macOS or Windows cannot provide.
    docker run --rm --privileged \
      -e INDIEOS_DIST -e INDIEOS_MIRROR -e INDIEOS_ALLOW_NO_SWITCH2 \
      -v "$PWD:/src" debian:sid bash -ec '
        apt-get update
        apt-get install -y live-build debootstrap
        mkdir /build && cd /src
        cp -a auto config scripts build.sh /build/
        cd /build
        # Save the log even when the build fails.
        trap "cp -v /build/build.log /src/ || true" EXIT
        ./build.sh --native
        cp -v ./*.iso ./*.sha256 /src/'
    ;;
  --native)
    [ "$(id -u)" -eq 0 ] || { echo "Run native builds with sudo." >&2; exit 1; }
    command -v lb >/dev/null || { echo "Install live-build and debootstrap first." >&2; exit 1; }
    grep -qi '^ID=debian' /etc/os-release || { echo "Native builds need Debian; use --docker." >&2; exit 1; }
    chmod +x auto/* config/hooks/normal/*
    flag=config/includes.chroot/etc/indieos/allow-no-switch2
    rm -f "$flag"
    [ "${INDIEOS_ALLOW_NO_SWITCH2:-}" != 1 ] || touch "$flag"
    lb clean --purge
    lb config
    lb build
    for iso in *.iso; do sha256sum "$iso" > "$iso.sha256"; done
    ;;
  *) echo "usage: $0 [--docker|--native]" >&2; exit 2 ;;
esac
