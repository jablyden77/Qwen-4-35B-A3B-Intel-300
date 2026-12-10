#!/usr/bin/env python3
"""Fetch the two pinned public checkpoints; verify available published checksums."""
import argparse
from pathlib import Path
import subprocess
from huggingface_hub import snapshot_download

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--root", required=True, type=Path)
args = parser.parse_args()
for repo, rev, name in [
    ("nxtlvltech/Qwen4-35B-A3B-B-Line-int4", "52ea655bf0210a328e9f3c46fddcbbf1123c04f8", "qwen4-35b-a3b-w4"),
    ("RadixArk/Qwen4-35B-A3B-Dflash2", "cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7", "draft"),
]:
    dest = Path(snapshot_download(repo_id=repo, revision=rev, local_dir=str(args.root / name), max_workers=8))
    if (dest / "SHA256SUMS").is_file():
        subprocess.run(["sha256sum", "-c", "SHA256SUMS"], cwd=dest, check=True)
    print(repo, rev, dest)
