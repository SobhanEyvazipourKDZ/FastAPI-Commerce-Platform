#!/usr/bin/env bash
# Block until a TCP host:port accepts connections. Usage: wait-for-it.sh host port
set -euo pipefail

host="$1"
port="$2"
timeout="${3:-30}"

for _ in $(seq "$timeout"); do
    if (echo > "/dev/tcp/${host}/${port}") >/dev/null 2>&1; then
        echo "${host}:${port} is available"
        exit 0
    fi
    sleep 1
done

echo "Timed out waiting for ${host}:${port}" >&2
exit 1
