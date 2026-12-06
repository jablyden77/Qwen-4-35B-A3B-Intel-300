#!/usr/bin/env python3
import argparse, concurrent.futures, json, time, urllib.request
p=argparse.ArgumentParser()
p.add_argument("--base-url",required=True)
p.add_argument("--model",required=True)
p.add_argument("--concurrency",type=int,nargs="+",default=[1,4,8,12,16])
p.add_argument("--output-tokens",type=int,default=1024)
a=p.parse_args()
def run(i):
 body={"model":a.model,"messages":[{"role":"user","content":"Write a detailed engineering explanation of GPU performance, batching, and cache design. Example "+str(i)}],"temperature":0.7,"max_tokens":a.output_tokens,"ignore_eos":True,"chat_template_kwargs":{"enable_thinking":False}}
 req=urllib.request.Request(a.base_url.rstrip("/")+"/v1/chat/completions",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
 with urllib.request.urlopen(req,timeout=180) as r: j=json.load(r)
 return int(j.get("usage",{}).get("completion_tokens",0))
for c in a.concurrency:
 t=time.monotonic();ok=[];errors=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=c) as executor:
  for f in [executor.submit(run,i) for i in range(c)]:
   try:ok.append(f.result())
   except Exception as exc:errors.append(str(exc))
 elapsed=time.monotonic()-t
 print(json.dumps({"concurrency":c,"success":len(ok),"errors":errors,"output_tokens":sum(ok),"elapsed":round(elapsed,3),"aggregate_tok_s":round(sum(ok)/elapsed,2)}))
