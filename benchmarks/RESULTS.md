# Benchmark results and definitions

Test data retained under `benchmarks/data/` from UNICRON's December 6, 2026 benchmark set. Charts are deterministic visualizations of these files. No benchmark was rerun for this repository.

## Qwen4-35B-A3B B-Line · concurrency, single B70

| C | Output tokens | Wall (s) | Aggregate tok/s | Requests OK | Per-request min-max tok/s |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 1024 | 3.520 | 290.90 | 1/1 | 290.97–290.97 |
| 4 | 4096 | 7.019 | 583.56 | 4/4 | 145.90–171.89 |
| 8 | 8192 | 10.771 | 760.55 | 8/8 | 95.08–115.53 |
| 12 | 12288 | 15.378 | 799.08 | 12/12 | 66.60–71.68 |
| 16 | 16384 | 17.942 | 913.17 | 16/16 | 57.08–62.44 |

Aggregate rate = total synchronized-wave output tokens / wall-clock elapsed, **not** tokens/s for any one user. C16 achieved 913.17 tok/s aggregate, while individual requests ranged from 57.08 to 62.44 tok/s. 41/41 requests succeeded. 1,024 generated tokens per client, temperature 0.7, reasoning disabled.

## Coding vs prose · C1 (128 input, 512 generated output)

| Run | Coding end-to-end tok/s | Prose end-to-end tok/s |
| ---: | ---: | ---: |
| 1 | 332.98 | 227.60 |
| 2 | 285.53 | 222.13 |
| 3 | 264.06 | 228.16 |
| **Mean** | **294.19** | **225.96** |

## Effective prefill throughput · 1 generated token

| Input tokens | Full API time (s) | Effective prompt tokens/s |
| ---: | ---: | ---: |
| 20,898 | 3.494 | 5,981.6 |
| 51,985 | 8.955 | 5,805.1 |
| 104,075 | 18.635 | 5,584.8 |

Effective throughput is prompt tokens divided by **total API wall time**, not isolated GPU kernel prefill speed.

## Sustained generation · C1

- Prompt: 89 tokens; output: 16,384 tokens.
- Elapsed: 70.01 sec; full-request output: **234.03 tok/s**; finish reason `length`.

## Historical GPU0 Qwen3.8-27B (October 29, 2026)

- C1 coding with 512 outputs: **120.37 server decode tok/s**.
- C4, each 512 output: **287.87 aggregate tok/s**.
- C1 sustained with 4096 output: **124.19 server decode tok/s**.
- C1 coding TTFT 0.303 sec; MTP acceptance 75%.
- **Not retested on GPU0 after moving model files to NVMe.** Server decode metrics cannot be directly compared with B-Line end-to-end API wall metrics.

## Previous 35B vLLM comparison (historical, different engine, caution)

Earlier vLLM results include coding ~99.98 server decode tok/s, prose ~93.15 server decode tok/s, and C16 aggregate 475.02 end-to-end tok/s with up to eight active requests. Due to different engines, request shapes and timing definitions these are **not** directly comparable to the B-Line figures. Do not label an apparent percentage speedup as a controlled benchmark.
