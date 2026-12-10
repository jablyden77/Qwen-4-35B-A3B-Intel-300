# Tested hardware and software — 2026-12-10

| Component | Inventory |
|---|---|
| CPU | AMD Ryzen 9 9900X, 12 cores, 24 threads |
| Motherboard | Gigabyte B850 AI TOP, firmware F6 |
| RAM | 64 GB DDR5; 59.4 GiB OS-visible; DIMM model and trained speed not independently verified for this release |
| GPU0 | Intel Arc Pro B70, 32 GB, PCI 0000:03:00.0 |
| GPU1 | Intel Arc Pro B70, 32 GB, PCI 0000:08:00.0 |
| Active model SSD | WD WDS500G3X0C-00SJG0, NVMe, 465.8 GiB |
| System SSD | EDILOCA EN680E 512 GB, NVMe, 476.9 GiB |
| Archive disk | Hitachi HDS72303, SATA, 2.7 TiB; not active model storage |
| OS | Ubuntu 26.04.1 LTS |
| Kernel | 7.0.0-42-generic |
| Docker | 29.1.3 |
| Intel compute-runtime | 26.44.40734.8; server driver 1.18.40734+8 |
| IGC / gmmlib | 2.43.9 / 22.10.2 |
| oneAPI | 2026.2.0 |
| B-Line | 326ce187adb038fbd6e7f8bbc73c0d32396f0747 |

Each container sees only its selected render/card devices and uses Level Zero device index 0. The target occupies ~42 GiB and the drafter ~754 MiB. Each B70 owns its GPU weights and KV pool; the nonresident ~19.67 GiB PLE table is file-backed and benefits from shared Linux page cache. This avoids two full anonymous host-memory allocations.

Before the matched benchmark, idle GPU memory allocation was about 31,212 MiB each. After the prefill audit, host available RAM was ~33 GiB; swap used 605 MiB of 8 GiB. PCIe bandwidth and power under sustained load were not benchmarked.

BGE-M3 embeddings run on an eight-thread BF16 CPU backend, leaving both B70s dedicated to inference. The same checkpoint and 1,024-dimensional vector API are retained; see PERFORMANCE.md for the latency and parity measurements.
