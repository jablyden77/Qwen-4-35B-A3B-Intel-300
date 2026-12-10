#!/usr/bin/env python3
"""Generate SVG charts and CSV from the recorded, sanitized benchmark receipts."""
import csv
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)
def read(name): return json.loads((DATA/name).read_text())
def esc(v): return html.escape(str(v), quote=True)

def chart(name, title, subtitle, rows, xmax, unit):
    width = 1000
    left = 266
    right = 140
    barw = width-left-right
    top = 104
    height = top + 45*len(rows)+53
    svg = [
      f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{esc(title)}">',
      '<rect width="100%" height="100%" rx="14" fill="#f7f9fc"/>',
      f'<g font-family="Arial,Helvetica,sans-serif" fill="#172b43">',
      f'<text x="28" y="38" font-size="23" font-weight="700">{esc(title)}</text>',
      f'<text x="28" y="64" font-size="14" fill="#516479">{esc(subtitle)}</text>',
    ]
    for i in range(5):
        x = left+barw*i/4
        value=xmax*i/4
        svg += [f'<line x1="{x:.1f}" y1="{top-12}" x2="{x:.1f}" y2="{height-38}" stroke="#dbe3ee" stroke-width="1"/>',
                f'<text x="{x:.1f}" y="{height-20}" font-size="12" text-anchor="middle" fill="#516479">{value:,.0f}</text>']
    colors={"GPU0":"#326ca9","GPU1":"#15937e","Combined":"#163a62","Historical":"#8190a4"}
    for i,(label,value,series) in enumerate(rows):
        y=top+i*45
        w=barw*value/xmax
        svg += [
          f'<text x="{left-14}" y="{y+17}" font-size="14" text-anchor="end">{esc(label)}</text>',
          f'<rect x="{left}" y="{y}" width="{w:.2f}" height="25" rx="4" fill="{colors[series]}"/>',
          f'<text x="{left+w+10:.2f}" y="{y+17}" font-size="13" font-weight="700">{value:,.2f}</text>'
        ]
    svg += [f'<text x="{width-20}" y="{height-20}" text-anchor="end" font-size="12" fill="#516479">{esc(unit)}</text>','</g>','</svg>']
    (OUT/name).write_text("\n".join(svg)+"\n")
    return rows

decode=read("decode.json")
conc=read("concurrency.json")
prefill=read("prefill.json")["results"]
baseline=read("historical-reference.json")
rows=[]
for kind in ("coding","prose"):
    rows.append((kind.title()+" · Dec 6 E2E",baseline["workloads"][kind],"Historical"))
    for gpu in ("GPU0","GPU1"):
        r=next(x for x in decode if x["type"]=="isolated" and x["kind"]==kind and x["endpoint"]==gpu)
        rows.append((kind.title()+" · "+gpu+" E2E",r["mean_e2e_tps"],gpu))
chart("workloads.svg","Matched C1 coding and prose","128 input / 512 output tokens · end-to-end means · 3 runs each",rows,400,"output tok/s")

rows=[]
for r in conc:
    c=r["concurrency_per_gpu"]
    for card in r["cards"]:
        rows.append((f"C{c} · "+card["endpoint"],card["e2e_aggregate_tps"],card["endpoint"]))
    rows.append((f"C{c*2} · dual GPU",r["combined_e2e_tps"],"Combined"))
chart("concurrency.svg","Concurrent generation","1024 output tokens per request · aggregate API throughput",rows,2000,"output tok/s")

rows=[]
for r in prefill:
    if r["mode"]!="simultaneous":continue
    n=r["target_words"]//1000
    for card in r["rows"]:
        rows.append((f"{n}K · "+card["endpoint"],card["effective_prompt_tokens_per_second"],card["endpoint"]))
    rows.append((f"{n}K each · dual GPU",r["combined_effective_tok_s"],"Combined"))
chart("prefill.svg","Simultaneous cold-prefix prefill","Unique ~20K / ~50K / ~100K prompts per GPU · 1 generated token",rows,12500,"prompt tok/s")

rows=[]
for n in (20000,50000,100000):
    rows.append((f"{n//1000}K · Dec 6 GPU1",baseline["prefill"][str(n)],"Historical"))
    for r in prefill:
        if r["mode"]=="isolated" and r["target_words"]==n:
            card=r["rows"][0]
            rows.append((f"{n//1000}K · "+card["endpoint"],card["effective_prompt_tokens_per_second"],card["endpoint"]))
chart("prefill-isolated.svg","Isolated cold-prefix prefill","GPU0 tested first at each size · OS file cache not flushed",rows,7000,"prompt tok/s")

summary=[]
for r in decode:
    if r["type"]=="isolated":
        summary += [(f"C1 {r['kind']}",r["endpoint"],"e2e_output_tok_s",r["mean_e2e_tps"]),(f"C1 {r['kind']}",r["endpoint"],"decode_tok_s",r["mean_decode_tps"])]
for r in conc:
    for c in r["cards"]:
        summary.append((f"C{r['concurrency_per_gpu']}",c["endpoint"],"aggregate_output_tok_s",c["e2e_aggregate_tps"]))
    summary.append((f"C{r['total_requests']}","Combined","aggregate_output_tok_s",r["combined_e2e_tps"]))
for r in prefill:
    for c in r["rows"]:
        summary.append((f"{r['mode']} {r['target_words']} words",c["endpoint"],"effective_prompt_tok_s",c["effective_prompt_tokens_per_second"]))
    if r["mode"]=="simultaneous":
        summary.append((f"simultaneous {r['target_words']} words","Combined","aggregate_prompt_tok_s",r["combined_effective_tok_s"]))
with (DATA/"summary.csv").open("w",newline="") as f:
    w=csv.writer(f);w.writerow(["workload","gpu","metric","value"]);w.writerows(summary)
print(f"Generated 4 SVG charts and {len(summary)} summary rows")
