#!/usr/bin/env python3
"""Check model identities and separate physical GPU assignments."""
import argparse, json, urllib.request
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--gpu0", default="http://127.0.0.1:18338")
p.add_argument("--gpu1", default="http://127.0.0.1:18339")
a = p.parse_args()
seen = set()
for label, endpoint in (("GPU0", a.gpu0), ("GPU1", a.gpu1)):
    with urllib.request.urlopen(endpoint.rstrip("/") + "/v1/models", timeout=10) as r:
        j = json.load(r)["data"][0]
    assert j["id"] == "qwen4-35b-a3b-w4a16"
    assert j["slots"] == 16 and j["max_model_len"] == 131072
    assert j["kv_pool_tokens"] == 794880 and j["tensor_parallel"] == 1
    assert j["drafter"] == "dflash2" and j["build"].startswith("326ce187")
    assert len(j["devices"]) == 1
    d = j["devices"][0]
    assert d["pci"] not in seen and "B70" in d["name"]
    seen.add(d["pci"])
    print(label, d["pci"], "PASS", flush=True)
