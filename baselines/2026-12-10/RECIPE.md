# Symmetric dual-B70 recipe

## Pinned components

| Component | Revision |
|---|---|
| Engine | [B-Line](https://github.com/nxtlvlyt/b-line/tree/326ce187adb038fbd6e7f8bbc73c0d32396f0747), 326ce187adb038fbd6e7f8bbc73c0d32396f0747 |
| Target | [nxtlvltech/Qwen4-35B-A3B-B-Line-int4](https://huggingface.co/nxtlvltech/Qwen4-35B-A3B-B-Line-int4/tree/52ea655bf0210a328e9f3c46fddcbbf1123c04f8), 52ea655bf0210a328e9f3c46fddcbbf1123c04f8 |
| Drafter | [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2/tree/cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7), cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7 |
| Driver | Intel NEO 26.44.40734.8 |
| oneAPI | 2026.2.0 |
| Measured local image ID | sha256:f3406e1aab52a66e8bf624e84dd8778c72f8438e25e30c7a48638067fdd2c7bd (not a registry digest) |

This B-Line-specific target uses RTN INT4 g128 expert weights, W4A16 decode and mixed W8A8 dense/prefill execution. The served name is not a claim that all weights and kernels have one format. This is not a vLLM checkpoint.

## Build

Prerequisites: working Linux xe driver, both B70 devices, Docker, Git, Bash, Python 3, curl, dpkg-deb, sha256sum, and sufficient NVMe storage.

~~~bash
cd baselines/2026-12-10
export BLINE_SRC="$PWD/vendor/b-line"
export NEO_DIR="$PWD/vendor/neo-26.44.40734.8"
bash recipe/build.sh

python3 -m venv .venv
. .venv/bin/activate
pip install huggingface_hub
python recipe/download_models.py --root /path/on/nvme/models
~~~

The measured image was assembled from the pinned upstream build stage and a runtime-only stage using its locked dependencies. The public build script reconstructs the corresponding upstream full-image build. Future base tags/package mirrors may vary; this publication does not claim a clean-room rebuild or byte-identical image. The upstream driver script verifies package hashes before unpacking without replacing the system GPU driver.

## Launch

Check GPU PCI IDs and device nodes with xpu-smi discovery and /dev/dri/by-path. Set values for your own machine:

~~~bash
export MODEL_DIR=/path/on/nvme/models/qwen4-35b-a3b-w4
export DRAFTER_DIR=/path/on/nvme/models/draft
export GPU0_PCI=0000:03:00.0
export GPU1_PCI=0000:08:00.0
bash recipe/start_dual.sh --dry-run
bash recipe/start_dual.sh
python3 recipe/verify.py
~~~

The public script uses loopback-only listeners (18338/18339), separate writable cache directories, and read-only target, drafter and NEO mounts. It refuses to replace existing containers. Launch only on a dedicated idle test machine; expose remote APIs only behind authentication/TLS and appropriate network controls. Upstream media URL fetching requires additional restrictions for untrusted callers.

| Identical settings per GPU | Value |
|---|---|
| Tensor parallel / visible card index | 1 / 0 |
| Served model | qwen4-35b-a3b-w4a16 |
| Slots / context | 16 / 131072 |
| Shared KV pool | 794880 tokens |
| KV | int8-v4 (INT8 K, INT4 V) |
| Reserve / prefix-cache cap | 1.6 GiB / 8 GiB |
| Prefill chunk | 4096 |
| Vision | on |
| PLE resident | 0 |
| Effort raise | 0 |
| DFlash2 | enabled; feature tap 1, step rows 32, BF16 decode wire |
| Restart | unless-stopped |

See [captured runtime arguments](data/runtime-args.json) and [frozen environment](data/baseline.json). Some requested flags are automatically disabled by the engine: startup logs reported KV lending and expert exchange off because all experts fit in VRAM.

Mount the NEO directory at its same absolute path inside the container because its generated ICD references that path. Avoid duplicating resident PLE tables on a 64 GB host: the file-backed approach shares OS cache pages and avoids two ~19.67 GiB anonymous allocations. The exact KV pool assumes both GPUs are dedicated to inference. Sixteen slots do not reserve sixteen 131K contexts. CPU embeddings are optional for reproducing the inference-only benchmark, but must not occupy the dedicated GPUs.

The launcher is a portable adaptation of the live recipe, syntax-checked and dry-run tested. It has not been used for a clean-room rebuild. The production configuration was frozen privately without a restart.
