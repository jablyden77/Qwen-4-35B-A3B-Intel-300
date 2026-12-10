#!/usr/bin/env bash
# Reconstruct the pinned upstream engine/runtime build.
set -euo pipefail
REV=326ce187adb038fbd6e7f8bbc73c0d32396f0747
: "${BLINE_SRC:?Set BLINE_SRC to the upstream source checkout}"
: "${NEO_DIR:?Set NEO_DIR to the unpacked driver location}"
BLINE_SRC=$(realpath -m "$BLINE_SRC")
NEO_DIR=$(realpath -m "$NEO_DIR")
if [[ ! -e "$BLINE_SRC" ]]; then
  mkdir -p "$(dirname "$BLINE_SRC")"
  git clone https://github.com/nxtlvlyt/b-line.git "$BLINE_SRC"
  git -C "$BLINE_SRC" checkout --detach "$REV"
fi
[[ $(git -C "$BLINE_SRC" rev-parse HEAD) == "$REV" ]] || { echo "Incorrect source revision" >&2; exit 1; }
[[ -z $(git -C "$BLINE_SRC" status --porcelain --untracked-files=no) ]] || { echo "Tracked source changes present" >&2; exit 1; }
NEO_DIR="$NEO_DIR" bash "$BLINE_SRC/scripts/b70/get-neo-26.44.sh"
docker build -f "$BLINE_SRC/docker/Dockerfile" --build-arg XEN_BUILD_REV=326ce187 --build-arg XEN_DEPS=locked -t bline-qwen4:326ce187 "$BLINE_SRC"
