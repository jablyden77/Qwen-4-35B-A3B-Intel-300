# UNICRON — Active Inference Recipes & Measured Benchmarks

**Recipe-only repository.** Two active GPU inference recipes on Intel Arc Pro B70, benchmark source files, reproducible plotting scripts and self-contained SVG graphs. This repo intentionally excludes system inventory, storage migration logs, private IP addresses and credentials.

> **Important:** These are captured live production settings as of December 6, 2026. The original benchmark measurements were made earlier that same day, except the clearly labeled historical 27B tests. Throughput measurements are **not** fresh post-storage-migration benchmarks.

## Active inference recipes
| GPU | Checkpoint | Engine | Quantization | Context | Parallel requests |
| --- | --- | --- | --- | ---: | ---: |
| GPU0 · B70 32 GiB | Qwen3.8-27B | vLLM XPU b70.7 | GPTQ asymmetric 4-bit / FP8 KV / MTP4 | 262,144 | 8 slots |
| GPU1 · B70 32 GiB | Qwen4-35B-A3B | B-Line Xenithium | RTN INT4 / dense INT8 / INT8 keys + INT4 values / DFlash2 | 131,072 | 16 slots |

See [GPU0 recipe](recipes/GPU0_QWEN38_27B.md) and [GPU1 recipe](recipes/GPU1_QWEN4_35B.md).

## Verified Qwen4-35B-A3B results (single B70)

| Concurrency | Aggregate output tok/s | Average per-request tok/s* |
| ---: | ---: | ---: |
| 1 | 290.90 | 290.90 |
| 4 | 583.56 | 145.89 |
| 8 | 760.55 | 95.07 |
| 12 | 799.08 | 66.59 |
| 16 | **913.17** | 57.07 |

*Average aggregate throughput divided by concurrency; not a measured individual-request rate. For observed per-request minimum/maximum rates, see the raw JSON and chart.

Each request generated 1,024 output tokens, temperature 0.7, reasoning off. Aggregate throughput equals total tokens divided by elapsed wall time. All 41 requests across C1/C4/C8/C12/C16 succeeded.

- Coding (C1, 128 input + 512 output, 3 runs): **294.19 tok/s mean end-to-end**.
- Prose (same shape): **225.96 tok/s mean end-to-end**.
- Prefill effectiveness (20.9k/52.0k/104.1k input tokens, 1 generated output): **5,981.6 / 5,805.1 / 5,584.8 prompt tokens/s** measured across complete API wall time, **not GPU-only prefill kernel speed**.
- Sustained output: **234.03 tok/s end-to-end**, 16,384 generated tokens in 70.01 seconds.

See the [benchmark methodology](benchmarks/RESULTS.md).

## Graphs

![35B concurrency aggregate throughput](graphs/qwen4-concurrency.svg)

![35B per-request throughput range](graphs/qwen4-per-request.svg)

![35B coding vs prose](graphs/qwen4-workloads.svg)

![35B prefill](graphs/qwen4-prefill.svg)

![Historical GPU0 27B decode results](graphs/qwen38-historical.svg)

All graphs are generated from the checked-in benchmark data by `python3 scripts/generate_graphs.py` using the Python standard library only.

## Reproduction and caveats
- Raw evidence: [`benchmarks/data/`](benchmarks/data/).
- `scripts/bench_concurrency.py` is an opt-in benchmark client, **not** a background load generator or container launcher.
- The 27B measurements are **historical October 29**, not rerun on the current GPU0 after the December storage change.
- Do not compare per-request, aggregate, e2e and server-only decode throughput as interchangeable metrics.
- This Git repo contains no model weights, private addresses, authentication secrets or production control scripts.
