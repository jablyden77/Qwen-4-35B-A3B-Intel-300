# UNICRON — Dual Intel Arc Pro B70 · Qwen4-35B-A3B

**Current production baseline: December 10, 2026.** Two independent 35B B-Line instances, one per 32 GB Intel Arc Pro B70. Same inference settings on both GPUs, with DFlash2, vision and 131,072-token context.

| Measured result | Performance |
|---|---:|
| Concurrent generation, 16 requests/GPU (C32 total) | **1,818.25 output tok/s** |
| Simultaneous prefill, ~20K input/GPU | **11,826.1 prompt tok/s** |
| Simultaneous prefill, ~100K input/GPU | **11,013.7 prompt tok/s** |
| Short coding smoke, one request/GPU | 385.4 decode tok/s per GPU |
| Matched C1 coding, 512 output tokens | 279.31 / 287.00 decode tok/s |
| Configured slots | 16 per GPU / 32 total |
| Shared KV pool | 794,880 tokens per GPU |

Generation and prefill are separate metrics. The short coding smoke is not a sustained C1 average. Combined throughput is total tokens divided by full-wave wall time.

![Concurrent generation](baselines/2026-12-10/charts/concurrency.svg)

![Long-context prefill](baselines/2026-12-10/charts/prefill.svg)

![Matched coding and prose](baselines/2026-12-10/charts/workloads.svg)

## Hardware

| Component | Verified configuration |
|---|---|
| CPU | AMD Ryzen 9 9900X, 12 cores / 24 threads |
| Board | Gigabyte B850 AI TOP, BIOS F6 |
| RAM | 64 GB DDR5 installed; 59.4 GiB visible to Linux |
| GPUs | 2 × Intel Arc Pro B70, 32 GB each |
| Model storage | WD 500 GB-class NVMe |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-42-generic |
| Engine | B-Line / Xenithium 326ce187, oneAPI 2026.2.0 |
| GPU driver | Intel compute-runtime 26.44.40734.8 |
| Docker | Engine 29.1.3 |

## Reproduce and inspect

- [Hardware inventory](baselines/2026-12-10/HARDWARE.md)
- [Pinned deployment recipe and launch commands](baselines/2026-12-10/RECIPE.md)
- [Detailed benchmark report](baselines/2026-12-10/PERFORMANCE.md)
- [Measured JSON receipts](baselines/2026-12-10/data)
- [Opt-in benchmark runner](baselines/2026-12-10/benchmarks/run.py)
- [Snapshot checksums](baselines/2026-12-10/SHA256SUMS)

The cards run separate TP1 instances, not one TP2 model. They share read-only model files and OS file-cache pages, not GPU KV memory. Thirty-two slots do not imply thirty-two concurrent full-length contexts. No weights or private infrastructure details are distributed.

## Historical version

The December 6 setup paired one 27B vLLM worker with one 35B B-Line worker. It is superseded by this baseline; the earlier files and measurements remain in the repository. [View the original December 6 snapshot](https://github.com/jablyden77/Qwen-4-35B-A3B-Intel-300/tree/b6589064083242df70a46296427027eff3aa0e83).

## Upstream credit

This is a deployment recipe and benchmark report, not a new inference engine. Credit to [B-Line](https://github.com/nxtlvlyt/b-line), Xenithium, [Qwen](https://huggingface.co/Qwen/Qwen4-35B-A3B), [nxtlvltech's B-Line bake](https://huggingface.co/nxtlvltech/Qwen4-35B-A3B-B-Line-int4), and [RadixArk's DFlash2 drafter](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2). Results describe this measured machine, not a guaranteed hardware ceiling.
