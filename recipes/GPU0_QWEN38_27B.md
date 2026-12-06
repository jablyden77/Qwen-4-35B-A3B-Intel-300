# GPU0 — Qwen3.8-27B GPTQ INT4 · live recipe

## Model + engine
- Checkpoint source: `darioooooo0o/Qwen3.8-27B-GPTQ-Int4-asym`.
- Active local files: `/srv/models/Qwen3.8-27B-GPTQ-Int4-asym-riceharvest` (~19 GiB).
- Container: `unicron-community-s-m1-gpu0`; image `ghcr.io/riceharvest/b70-vllm@sha256:79bb3725d8eb820a6b6fcdd3fd470a765fcdeecc6c63de34ba0d89d13816536d`.
- Inference engine: vLLM XPU b70.7 (vLLM v0.32.0 lineage).
- Served model ID: `qwen38-community-int4`.
- Container input model mount: `/models/qwen38`, read-only.
- GPU affinity: GPU0, one Intel Arc Pro B70 (32 GiB VRAM), `ZE_AFFINITY_MASK=0`.

## Settings captured from live container (December 6)
| Setting | Captured value |
| --- | --- |
| Tensor parallelism | TP1 |
| Quantization | GPTQ asymmetric INT4, group 128 |
| Dtype | FP16 |
| KV cache | FP8 |
| Speculative decoding | MTP 4 draft tokens, probabilistic draft sampling |
| Max context | 262,144 tokens |
| Max active sequences | 8 |
| Max batched tokens | 16,384 |
| GPU memory utilization | 0.93 |
| CPU offload | 4 GiB, params `embed_tokens` and `visual` |
| Compilation / graphs | XPU graph capture sizes 1,2,4,5,8,10,15,20,25,30,35,40 |
| Tool parser | `qwen3_xml` |
| Reasoning parser | `qwen3` |
| Optimizations | `B70_GDN_STATE=fp32`, `B70_SPEC_PACKED=1`, `B70_TARGET_LMHEAD_FP8=1`, `FAST=1` |

This is the active container's runtime configuration, rather than the original 2026-10-29 deployment script's earlier default `--max-num-seqs 4 --max-num-batched-tokens 8192`. The deployed container was subsequently adjusted to **8 / 16,384**.

## Effective serve arguments (captured)
```text
vllm serve /models/qwen38
  --served-model-name qwen38-community-int4
  --quantization gptq --dtype float16 --kv-cache-dtype fp8
  --max-model-len 262144 --max-num-seqs 8
  --max-num-batched-tokens 16384 --gpu-memory-utilization 0.93
  --cpu-offload-gb 4 --cpu-offload-params embed_tokens visual
  --speculative-config {"method":"mtp","num_speculative_tokens":4,"draft_sample_method":"probabilistic"}
  --tool-call-parser qwen3_xml --reasoning-parser qwen3
  --enable-auto-tool-choice --enable-prompt-tokens-details
```

This is a readable summary of **effective flags**, not an executable one-line command. Environment, image entrypoint, driver mappings and chat template are required in a complete deployment.

## Health check (read-only)
```bash
curl -fsS http://127.0.0.1:18337/health
```

## Observed historical performance
- 2026-10-29 C1 coding (512 output): **120.37 tok/s server decode**.
- 2026-10-29 C4, 4 × 512: **287.87 tok/s aggregate**.
- 2026-10-29 C1 sustained (4096 output): **124.19 tok/s server decode**.
- TTFT **0.303s**, MTP acceptance approximately **75%**.
- These results were **not repeated** against the current NVMe-backed model.
