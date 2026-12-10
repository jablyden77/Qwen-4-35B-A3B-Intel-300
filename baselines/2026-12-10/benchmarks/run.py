#!/usr/bin/env python3
"""Opt-in benchmark client; never starts, stops or reconfigures services."""
import argparse, concurrent.futures, json, pathlib, random, re, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODEL = "qwen4-35b-a3b-w4a16"
WORDS = "network system routing packet security switch firewall gateway virtualization database service application memory storage compute bandwidth inference transformer model token attention cache vector retrieval document configuration automation architecture interface response implementation deployment observability performance reliability latency throughput development simulation validation integration distributed encrypted authentication optimization processing transaction scheduling connection infrastructure".split()
CONCURRENT_PROMPT = "The following is a technical review of memory bandwidth, GPU interconnects, Linux systems diagnostics, and AI inference optimization. Provide a thorough explanation with practical examples.\n" + "Explain each engineering consideration in detail. " * 20
COUNTERS = ("num_requests_running", "num_requests_waiting", "generation_tokens_total", "spec_decode_num_drafts_total", "spec_decode_num_draft_tokens_total", "spec_decode_num_accepted_tokens_total", "num_preemptions_total", "prefix_cache_hits_total", "prompt_tokens_total", "request_prefill_time_seconds_sum", "request_prefill_time_seconds_count")

def metrics(endpoint):
    with urllib.request.urlopen(endpoint + "/metrics", timeout=10) as response:
        text = response.read().decode()
    pattern = r'^vllm:(' + "|".join(COUNTERS) + r')\{[^}]+\}\s+([0-9.eE+-]+)$'
    return {m.group(1): float(m.group(2)) for m in re.finditer(pattern, text, re.M)}

def require_idle(endpoints):
    for ep in endpoints:
        m = metrics(ep)
        if "num_requests_running" not in m or "num_requests_waiting" not in m:
            raise RuntimeError("Required idle-state counters missing")
        if m["num_requests_running"] or m["num_requests_waiting"]:
            raise RuntimeError("Inference traffic detected; benchmark requires idle endpoints")

def request(endpoint, prompt, n, temp, stream, ignore_eos):
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "max_tokens": n, "temperature": temp,
            "chat_template_kwargs": {"enable_thinking": False}, "stream": stream}
    if ignore_eos:
        body["ignore_eos"] = True
    if stream:
        body["stream_options"] = {"include_usage": True}
    req = urllib.request.Request(endpoint + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    start = time.monotonic()
    first = last = finish = None
    usage = {}
    with urllib.request.urlopen(req, timeout=260) as r:
        if stream:
            for line in r:
                if not line.startswith(b"data:"):
                    continue
                s = line[5:].strip()
                if s == b"[DONE]":
                    break
                x = json.loads(s)
                if x.get("usage"):
                    usage = x["usage"]
                for c in x.get("choices", []):
                    finish = c.get("finish_reason") or finish
                    d = c.get("delta", {})
                    if d.get("content") or d.get("reasoning") or d.get("reasoning_content"):
                        now = time.monotonic()
                        first = first or now
                        last = now
        else:
            x = json.load(r)
            usage = x["usage"]
            finish = x["choices"][0].get("finish_reason")
    elapsed = time.monotonic() - start
    out = usage["completion_tokens"]
    row = {"input_tokens": usage["prompt_tokens"], "output_tokens": out, "wall_s": elapsed, "e2e_output_tps": out / elapsed, "finish": finish}
    if first is not None and last is not None and last > first and out > 1:
        row.update(ttft_s=first-start, decode_tps=(out-1)/(last-first))
    return row

def wave(endpoints, jobs, name):
    require_idle(endpoints.values())
    before = {g: metrics(ep) for g, ep in endpoints.items()}
    start = time.monotonic()
    def execute(job):
        g, prompt, n, temp, stream, ignore = job
        try:
            return {"gpu": g, **request(endpoints[g], prompt, n, temp, stream, ignore)}
        except Exception as e:
            return {"gpu": g, "error": type(e).__name__}
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        rows = list(pool.map(execute, jobs))
    wall = time.monotonic() - start
    after = {g: metrics(ep) for g, ep in endpoints.items()}
    delta = {g: {k: after[g][k]-before[g][k] for k in COUNTERS if k in before[g] and k in after[g]} for g in endpoints}
    result = {"test": name, "wall_s": wall, "aggregate_output_tps": sum(r.get("output_tokens", 0) for r in rows)/wall,
              "aggregate_prompt_tps": sum(r.get("input_tokens", 0) for r in rows)/wall,
              "rows": rows, "counter_delta": delta}
    if "prefill" in name:
        for r in rows:
            g = r["gpu"]
            if "error" not in r:
                r["effective_prompt_tps"] = r["input_tokens"]/r["wall_s"]
                d = delta[g]
                r["cold_validated"] = (d.get("prefix_cache_hits_total") == 0
                    and d.get("request_prefill_time_seconds_count") == 1
                    and abs(d.get("prompt_tokens_total", -1)-r["input_tokens"]) <= 1)
    print(json.dumps(result), flush=True)
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gpu0", default="http://127.0.0.1:18338")
    p.add_argument("--gpu1", default="http://127.0.0.1:18339")
    p.add_argument("--suite", choices=("decode", "concurrency", "prefill", "all"), default="all")
    p.add_argument("--output", type=pathlib.Path, required=True)
    p.add_argument("--run", action="store_true", help="Explicitly authorize benchmark load")
    a = p.parse_args()
    if not a.run:
        p.error("--run required")
    if a.output.exists():
        p.error("Refusing to overwrite an existing result")
    endpoints = {"GPU0": a.gpu0.rstrip("/"), "GPU1": a.gpu1.rstrip("/")}
    prompts = json.loads((ROOT / "data/matched-prompts.json").read_text())
    results = []
    def record(jobs, name):
        results.append(wave(endpoints, jobs, name))
        a.output.write_text(json.dumps(results, indent=2)+"\n")
        if any("error" in r for r in results[-1]["rows"]):
            raise SystemExit("Benchmark wave failed; partial results saved")
    if a.suite in ("decode", "all"):
        for g in endpoints:
            for kind, items in prompts.items():
                for i, prompt in enumerate(items, 1):
                    record([(g, prompt, 512, 0, True, True)], f"{g} {kind} {i}")
        for i, prompt in enumerate(prompts["coding"], 1):
            record([(g, prompt, 512, 0, True, True) for g in endpoints], f"dual C1 coding {i}")
    if a.suite in ("concurrency", "all"):
        for c in (4,16):
            record([(g, CONCURRENT_PROMPT, 1024, .7, False, True) for g in endpoints for _ in range(c)], f"dual C{2*c}")
    if a.suite in ("prefill", "all"):
        for mode in ("isolated", "simultaneous"):
            for n in (20000,50000,100000):
                groups = [[g] for g in endpoints] if mode == "isolated" else [list(endpoints)]
                for group in groups:
                    jobs = []
                    for g in group:
                        rng = random.Random(20000+n)
                        prompt = f"Unique B-Line cold-prefill test {time.time_ns()} {g} {mode}\n" + " ".join(rng.choice(WORDS) for _ in range(n)) + "\nAnswer with the word READY only."
                        jobs.append((g, prompt, 1, 0, False, False))
                    record(jobs, f"{mode} prefill {n}")
    print("Saved", a.output)

if __name__ == "__main__":
    main()
