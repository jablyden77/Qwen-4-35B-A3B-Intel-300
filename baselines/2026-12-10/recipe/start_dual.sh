#!/usr/bin/env bash
# Portable adaptation of the measured dual-TP1 recipe. No production routing.
set -euo pipefail
: "${MODEL_DIR:?Set MODEL_DIR to the target checkpoint}"
: "${DRAFTER_DIR:?Set DRAFTER_DIR to the DFlash2 checkpoint}"
: "${NEO_DIR:?Set NEO_DIR to the unpacked Intel driver}"
: "${GPU0_PCI:?Set GPU0_PCI to the first PCI address}"
: "${GPU1_PCI:?Set GPU1_PCI to the second PCI address}"
[[ "$GPU0_PCI" != "$GPU1_PCI" ]] || { echo "Distinct GPUs required" >&2; exit 1; }
MODEL_DIR=$(realpath "$MODEL_DIR")
DRAFTER_DIR=$(realpath "$DRAFTER_DIR")
NEO_DIR=$(realpath "$NEO_DIR")
ROOT=$(realpath -m "${STATE_DIR:-$PWD/runtime-state}")
IMAGE="${IMAGE:-bline-qwen4:326ce187}"
test -s "$MODEL_DIR/config.json"
test -s "$DRAFTER_DIR/config.json"
test -e "$NEO_DIR/root/usr/lib/x86_64-linux-gnu/libze_intel_gpu.so.1"
dry=0
case "${1:-}" in "") ;; --dry-run) dry=1;; *) exit 2;; esac
uid=$(id -u); gid=$(id -g)
# Preflight both devices and names before creating anything.
for gpu in 0 1; do
  name="qwen4-35b-bline-gpu$gpu"
  if docker inspect "$name" >/dev/null 2>&1; then
    if [[ $dry -eq 0 ]]; then echo "Existing $name; refusing replacement" >&2; exit 1; fi
    echo "Dry run only: $name already exists"
  fi
  if [[ "$gpu" == 0 ]]; then pci="$GPU0_PCI"; else pci="$GPU1_PCI"; fi
  test -c "$(realpath "/dev/dri/by-path/pci-$pci-render")"
  test -c "$(realpath "/dev/dri/by-path/pci-$pci-card")"
  grep -qi '^0x8086$' "/sys/bus/pci/devices/$pci/vendor"
  grep -qi '^0xe223$' "/sys/bus/pci/devices/$pci/device"
done
for gpu in 0 1; do
  if [[ "$gpu" == 0 ]]; then pci="$GPU0_PCI"; port=18338; else pci="$GPU1_PCI"; port=18339; fi
  render=$(realpath "/dev/dri/by-path/pci-$pci-render")
  card=$(realpath "/dev/dri/by-path/pci-$pci-card")
  name="qwen4-35b-bline-gpu$gpu"
  cmd=(docker run -d --name "$name" --restart=unless-stopped --network=host
    --user "$uid:$gid" --group-add "$(stat -c %g "$render")" --group-add "$(stat -c %g "$card")"
    --device "$render:$render" --device "$card:$card" --ulimit memlock=-1:-1
    -v "$MODEL_DIR:/model:ro" -v "$DRAFTER_DIR:/drafter:ro" -v "$NEO_DIR:$NEO_DIR:ro"
    -v "$ROOT/gpu$gpu/models:/opt/xenithium/models" -v "$ROOT/gpu$gpu/cache:/opt/xenithium/.cache"
    -e HOME=/tmp -e NEO_DIR="$NEO_DIR" -e CARD=0 -e MODEL=/model -e DRAFTER=/drafter
    -e HOST=127.0.0.1 -e PORT="$port" -e XEN_SERVED_NAME=qwen4-35b-a3b-w4a16
    -e XEN_CONTEXT=131072 -e XEN_SLOTS=16 -e XEN_VISION=1
    -e XEN_RESERVE=1.6 -e XEN_KV_POOL_TOKENS=794880
    -e XEN_PLE_RESIDENT=0 -e XEN_PREFIX_CACHE_GIB=8
    -e XEN_OTHER_CONTAINERS_OK=1 -e XEN_EFFORT_RAISE=0 -e XEN_PREFILL_CHUNK=4096
    --entrypoint /bin/bash "$IMAGE" -lc
    'export LD_LIBRARY_PATH=/opt/intel/oneapi/tbb/2023.2/lib:${LD_LIBRARY_PATH:-}; exec scripts/b70/serve-1card.sh --model-alias qwen38-community-int4,qwen38-community-int4-gpu1')
  if [[ $dry -eq 1 ]]; then printf '%q ' "${cmd[@]}"; printf '\n'; continue; fi
  mkdir -p "$ROOT/gpu$gpu/models/presets" "$ROOT/gpu$gpu/cache"
  docker run --rm --entrypoint cat "$IMAGE" /opt/xenithium/models/presets/qwen4-35b-a3b.env > "$ROOT/gpu$gpu/models/presets/qwen4-35b-a3b.env"
  "${cmd[@]}"
done
