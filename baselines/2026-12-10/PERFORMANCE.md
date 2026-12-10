# Performance — December 10, 2026

## Matched C1 coding and prose

Three synthetic prompts per workload, 128 input tokens and 512 output tokens; temperature 0; ignore EOS. Previous December 6 measurements were nonstreaming end-to-end. The new runs report both streamed end-to-end and first-to-last-token decode.

| Workload | Dec 6 E2E | GPU0 E2E | GPU1 E2E | GPU0 decode | GPU1 decode |
|---|---:|---:|---:|---:|---:|
| Coding | 293.91 | 273.18 | 280.26 | 279.31 | 287.00 |
| Prose | 229.75 | 220.57 | 221.93 | 223.78 | 225.41 |

Units: tokens/sec. Coding E2E is 7.1% / 4.6% lower than the historical matched reference. Streaming, drafter acceptance and PLE residency differ; this is not a single-variable experiment. Coding accepted draft tokens/step: 2.087 / 2.137; prose: 1.317 / 1.296. A separate 49-input, 256-output coding smoke measured 385.4 decode tok/s each and TTFT 0.050 s each; it is not the matched sustained C1 result.

## Concurrent generation

Technical-explanation prompt, 1024 output tokens/request, temperature 0.7, ignore EOS, nonstreaming. Both GPUs started together.

| Requests/GPU | Total requests | GPU0 aggregate | GPU1 aggregate | Combined | Success |
|---|---:|---:|---:|---:|---:|
| 4 | 8 | 562.23 | 567.47 | 1124.19 | 8/8 |
| 16 | 32 | 918.68 | 909.46 | 1818.25 | 32/32 |

C32 generated 32,768 tokens in 18.022 s, with individual E2E rates 56.84–64.0 tok/s, zero errors and zero KV preemptions. Combined throughput uses the whole wave duration, not the sum of separately timed GPU rates. December 6 single-GPU reference: C4 527.73; C16 924.72 tok/s. This is a short-prompt concurrency test, not 32 simultaneous full contexts.

## Cold model-prefix prefill

Unique synthetic prompts, one output token, temperature 0. Nominal sizes are generated word counts. Actual input sizes: 20,905 / 51,992 / 104,082 tokens. Effective rate uses total prompt tokens divided by API wall time.

| Nominal input | Dec 6 GPU1 | GPU0 isolated | GPU1 isolated |
|---|---:|---:|---:|
| 20K | 6000.0 | 5061.6 | 5995.1 |
| 50K | 5851.9 | 5274.1 | 5835.6 |
| 100K | 5612.1 | 5353.6 | 5610.4 |

| Input/GPU | GPU0 simultaneous | GPU1 simultaneous | Combined | Wall seconds |
|---|---:|---:|---:|---:|
| 20K | 5915.9 | 5996.9 | 11826.1 | 3.535 |
| 50K | 5742.6 | 5815.3 | 11480.4 | 9.058 |
| 100K | 5509.1 | 5588.5 | 11013.7 | 18.900 |

All nine waves (12 requests) succeeded with zero model prefix-cache hits and KV preemptions. GPU0 was tested first for each isolated size and correlated with ~586/929/1015 MiB NVMe reads. Following GPU1 and simultaneous runs had little physical read I/O. That is consistent with shared OS file-cache warming. The OS file cache was not flushed, and GPU-specific permanent asymmetry was not established.

## Memory and embeddings

After prefill: ~33 GiB available RAM, 605 MiB swap used. BGE-M3 CPU BF16 uses eight threads and checkpoint revision 5617a9f61b028005a4858fdac845db406aefb181. Minimum cosine similarity to original GPU FP16 vectors on four passages: 0.9998538 (not a full retrieval-quality evaluation). Mixed-length batch: CPU 1.091 s vs GPU 0.067 s. Two short concurrent requests on the two API addresses completed in 0.041 and 0.067 s; these addresses share one CPU backend. Earlier containers and checkpoints are retained privately for rollback.

## Reproduction

~~~bash
python3 recipe/verify.py
# Substantial load: explicitly opt in on an idle test machine.
python3 benchmarks/run.py --suite all --run --output /tmp/dual35b-results.json
python3 benchmarks/charts.py
sha256sum -c SHA256SUMS
~~~

The measured JSON receipts preserve individual run results and available counters, with deployment endpoint ports replaced by GPU labels. Exact synthetic matched prompts are included. Earlier comparison numbers refer to the saved December 6 afternoon/evening batch, separate from the earlier December 6 measurements in the old repository. Published JSON is not overwritten by the benchmark runner.
