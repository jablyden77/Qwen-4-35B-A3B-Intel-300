#!/usr/bin/env python3
"""Rebuild Github-renderable SVG charts from the checked-in JSON. Standard library only."""
from pathlib import Path
import json, html
BASE=Path(__file__).resolve().parents[1]
DATA=BASE/"benchmarks/data"
OUT=BASE/"graphs"
OUT.mkdir(exist_ok=True)
conc=json.loads((DATA/"qwen4-concurrency-2026-12-06.json").read_text())["results"]
pre=json.loads((DATA/"qwen4-prefill-2026-12-06.json").read_text())["results"]
wk=json.loads((DATA/"qwen4-workloads-2026-12-06.json").read_text())
def text(x,y,t,size=15,color="#2d3a4b",weight=400,anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-family="Arial,Helvetica,sans-serif" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(t))}</text>'
def make(name,title,subtitle,cats,vals,ymax,unit,colors=None,foot=""):
    W,H=1024,580
    left,right,top,bottom=105,55,135,125
    pw=W-left-right;ph=H-top-bottom
    n=len(cats); step=pw/n; bar=min(125,step*.54)
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(title)}">',
       '<rect width="1024" height="580" rx="20" fill="#f8fafc"/>',
       '<rect x="25" y="20" width="974" height="540" rx="14" fill="#ffffff" stroke="#d9e3ef"/>',
       text(60,69,title,28,"#14263d",700),
       text(60,103,subtitle,15,"#556778")]
    for j in range(5):
        y=top+ph-j*ph/4;val=ymax*j/4
        s += [f'<line x1="{left}" x2="{left+pw}" y1="{y}" y2="{y}" stroke="#e6ebf3" stroke-width="1.4"/>',text(left-12,y+5,f'{val:,.0f}',13,"#64748b",400,"end")]
    for i,(cat,v) in enumerate(zip(cats,vals)):
        x=left+i*step+(step-bar)/2
        h=min(ph,v/ymax*ph)
        y=top+ph-h
        color=(colors[i] if colors else "#226aaf")
        s += [f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar:.1f}" height="{h:.1f}" rx="7" fill="{color}"/>',
              text(x+bar/2,max(130,y-11),f'{v:,.1f}',15,"#21364c",700,"middle"),
              text(x+bar/2,top+ph+29,cat,15,"#253c55",600,"middle")]
    s += [text(60,H-48,unit,14,"#556778"),text(60,H-26,foot,12,"#6b7280"),"</svg>"]
    (OUT/name).write_text("\n".join(s)+"\n")
make("qwen4-concurrency.svg","Qwen4-35B-A3B | Aggregate decoding throughput",
     "One B70 • TP1 • 1,024 output tokens per request • 41/41 succeeded",
     [f'C{r["concurrency"]}' for r in conc],
     [r["aggregate_tokens_per_second"] for r in conc],
     1000,"Throughput: aggregate generated tok/s",foot="C16 is total throughput for 16 concurrent clients—not each client's speed.")
# For individual min/max chart, show midpoint and min-max whisker bars.
def per_request():
    W,H=1024,580;L,T,PW,PH=105,138,860,320; ymax=320
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 580" role="img" aria-label="Individual request throughput by concurrency">',
       '<rect width="1024" height="580" rx="20" fill="#f8fafc"/>',
       text(55,64,"Qwen4-35B | Per-request throughput ranges",27,"#14263d",700),
       text(55,101,"Measured per-client min–max in the C1–C16 wave (not aggregate rate)",15,"#556778")]
    for j in range(5):
        y=T+PH-j*PH/4
        s.extend([f'<line x1="{L}" x2="{L+PW}" y1="{y}" y2="{y}" stroke="#dfe8f3"/>',text(L-15,y+5,int(ymax*j/4),13,"#64748b",400,"end")])
    for i,r in enumerate(conc):
        x=L+(i+.5)*PW/len(conc);ymin=T+PH-r["per_request_min_tps"]/ymax*PH;ymaxpos=T+PH-r["per_request_max_tps"]/ymax*PH
        s.extend([f'<line x1="{x}" x2="{x}" y1="{ymaxpos}" y2="{ymin}" stroke="#2670b4" stroke-width="9" stroke-linecap="round"/>',
                  f'<line x1="{x-22}" x2="{x+22}" y1="{ymin}" y2="{ymin}" stroke="#2670b4" stroke-width="3"/>',
                  f'<line x1="{x-22}" x2="{x+22}" y1="{ymaxpos}" y2="{ymaxpos}" stroke="#2670b4" stroke-width="3"/>',
                  text(x,ymaxpos-17,f'{r["per_request_min_tps"]:.1f}–{r["per_request_max_tps"]:.1f}',14,"#21364c",700,"middle"),
                  text(x,T+PH+31,f'C{r["concurrency"]}',15,"#253c55",600,"middle")])
    s.extend([text(55,523,"Throughput: generated tok/s per individual request",14,"#556778"),"</svg>"])
    (OUT/"qwen4-per-request.svg").write_text("\n".join(s)+"\n")
per_request()
make("qwen4-workloads.svg","Qwen4-35B | Coding and prose",
     "C1 • 128 prompt tokens • 512 output tokens • 3 runs per task",
     ["Coding","Prose"],
     [wk["c1_coding_128_512"]["mean_e2e_tps"],wk["c1_prose_128_512"]["mean_e2e_tps"]],
     380,"Throughput: end-to-end output tok/s (three-run mean)",
     ["#227c9d","#d9773c"],"Coding and prose are different prompt workloads; not controlled engine comparisons.")
make("qwen4-prefill.svg","Qwen4-35B | Effective prompt prefill",
     "Input size vs prompt tokens / complete API time • 1 generated token",
     [f'{r["actual_prompt_tokens"]/1000:.1f}k' for r in pre],
     [r["effective_prompt_tokens_per_second"] for r in pre],
     7000,"Effective prefill: prompt tokens per second",foot="End-to-end API measurement, not isolated kernel prefill throughput.")
make("qwen38-historical.svg","Qwen3.8-27B | Historical decode results",
     "GPU0 baseline from Oct 29, 2026 • NOT repeated after NVMe migration",
     ["C1 coding","C4 aggregate","C1 4096"],
     [120.37,287.87,124.19],
     340,"Throughput: server decode / aggregate tok/s (distinct metric definitions)",
     ["#478b75","#c48a39","#478b75"],"C4 is aggregate throughput; C1 values are server-only decode rates.")
print("CREATED",len(list(OUT.glob("*.svg"))),"SVGs")
