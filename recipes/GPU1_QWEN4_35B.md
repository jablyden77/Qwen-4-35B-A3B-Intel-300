# GPU1 — Qwen4-35B-A3B B-Line INT4 · live recipe

## Model, engine and drafter
- Weights: `nxtlvltech/Qwen4-35B-A3B-B-Line-int4`, pinned revision `52ea655bf0210a328e9f3c46fddcbbf1123c04f8`.
- Inference engine: **B-Line Xenithium**, revision `326ce187adb038fbd6e7f8bbc73c0d32396f0747` (image `unicron/bline-qwen4:326ce187`).
- Speculative drafter: `RadixArk/Qwen4-35B-A3B-Dflash2`, pinned `cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7`.
- Active weight path: `/srv/models/Qwen4-35B-A3B-B-Line-int4` (~42 GiB), read-only container mount `/model`.
- Active drafter path: `/srv/models/Qwen4-35B-A3B-Dflash2` (~754 MiB), read-only container mount `/drafter`.
- Container: `qwen4-35b-bline-gpu1`, restart unless-stopped.
- Served ID: `qwen4-35b-a3b-w4a16`; API port `18339` on host LAN (address deliberately omitted).
- GPU: physical GPU1 / `0000:08:00.0`, Arc Pro B70 32 GiB; container-visible `CARD=0` due to device isolation.

## Parameters captured from running service
| Parameter | Value |
| --- | --- |
| Tensor parallelism | 1 |
| Slots | 16 |
| Maximum context | 131,072 |
| Expert weights | RTN INT4, W4A16 decode |
| Dense/prefill path | INT8 W8A8 rows where configured |
| KV representation | INT8 key, INT4 value |
| Shared KV pool | approximately 794,880 tokens, 6.46 GiB GPU |
| GPU memory reserve | 1.6 GiB |
| Prefill chunk | 4,096 |
| Drafter | DFlash2, up to 7 step-tree nodes per configuration |
| Expert allocation | 10,240 routed experts GPU resident |
| PLE | ~19.67 GiB host-resident table |
| Vision/video | Enabled |
| Prefix caching | On, ~8 GiB pinned host cache |
| Intel stack | oneAPI 2026.2, isolated Intel driver 26.44.40734.8 |
| Model SHA manifest | All 63 entries passed after NVMe migration |

## Active Xenithium runtime arguments
The following is a **formatted capture of the process arguments**, not an independently tested deployment script. This preserves the live optimization recipe and excludes private host IPs.

```text
--model /model --port 18339
--served-model-name qwen4-35b-a3b-w4a16
--slots 16 --context 131072 --kv-pool-tokens auto
--kv int8-v4 --kv-split heads --reserve 1.6
--graphs 1 --prefill-chunk 4096 --prefill-stall-ms 100
--prefill-part-ms -1 --prefill-merge 16
--prefill-moe auto --prefill-dense w8a8-row
--decode-moe w4a16 --gdn-w4 int8 --prefill-cold-stage 128
--prefill-fetch 0 --prefill-graphs 0
--sample-threads 8 --warmup 1
--max-queue 0 --queue-policy fifo --queue-aging 10
--queue-timeout 0 --idle-timeout 300 --log-interval 10
--drafter 1 --draft-vocab 98304 --drafter-defer 64
--drafter-cut 0 --drafter-tree 7 --drafter-tree-seqs 2
--drafter-tree-noise auto --step-rows 32 --seg-rows 16
--drafter-wide 7 --drafter-tree-wide 15
--drafter-mtp-from 9 --drafter-int4 1
--wire bf16 --prefill-wire auto --yarn-tiers on
--tp 1 --card 0 --emu-card off --w4-items 1024
--attn-select 0 --prefill-select 0 --decode-attn auto
--decode-w4 exact --prefill-attn auto --prefill-w4 a8
--prefill-gemm onednn --attn-tail 2 --prefill-short 32
--prefill-a8-body auto --lm-head auto --lm-head-tiles 32
--draft-head auto --prefill-gemm-rows 1024 --kv-lend on
--kv-lend-keep 32768 --kv-lend-park-s 3600
--kv-lend-pressure kv --kv-lend-grace-s 60
--expert-exchange on --prefix-cache 1
--prefix-cache-gib 8 --prefix-mark-min 1024 --prefix-live 0
--adaptive-depth 1 --unequal-segments 1
--lookup 4 --conf-rows 1 --mtp-depth 3
--chat-template auto --vision 1
--vision-max-pixels 1048576 --vision-images 16
--media-urls 1 --media-timeout 30
--vision-ffmpeg ffmpeg --video-max-pixels 25165824
--video-fps 2 --drafter-model /drafter
--select-heads auto --moe-cpu off
--moe-cpu-threads 8 --moe-cpu-pct 70
--moe-cpu-min-rows 1 --moe-cpu-min-cold 2
--moe-cpu-timeout-ms 500 --drafter-feat-tap 1
--decode-wire bf16
```

Runtime environment (selected): `XEN_CONTEXT=131072`, `XEN_SLOTS=16`, `XEN_RESERVE=1.6`, `XEN_PREFILL_CHUNK=4096`, `XEN_VISION=1`, `XEN_EFFORT_RAISE=0`, `XEN_OTHER_CONTAINERS_OK=1`. The snapshot may include flags ignored or overridden by its executable; use actual server logs when confirming effective behavior.

## Benchmarking
See [RESULTS.md](../benchmarks/RESULTS.md). All C1–C16, prose/coding and prefill results are **end-to-end or aggregate as explicitly labeled**. They are measured performance evidence, not claims about quality parity to other engines.
