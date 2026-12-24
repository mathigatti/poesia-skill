import json, glob, collections, sys
from statistics import mean, median
R = __file__.rsplit("/", 2)[0]
for m in ("opus", "sonnet"):
    D = [d for f in glob.glob(f"{R}/data/val_{m}_*.json") for d in json.load(open(f))]; E = [d for d in D if "error" in d]; D = [d for d in D if "error" not in d]
    print(f"\n{m}: perfectos {sum(not d['mal'] for d in D)}/{len(D)} errores {len(E)} {E[:1]} | 1ra {mean(d['llamadas']==1 for d in D):.0%} | llamadas {mean(d['llamadas'] for d in D):.2f} | out {mean(d['out'] for d in D):.0f} (think {mean(d['think'] for d in D):.0f}) | US${mean(d['usd'] for d in D):.4f} | s mediana {median(d['s'] for d in D):.1f} max {max(d['s'] for d in D):.1f}, api {mean(d['api_s'] for d in D):.1f}")
    for f in dict.fromkeys(d["forma"] for d in D):
        X = [d for d in D if d["forma"] == f]; print(f"  {f:11} {sum(not d['mal'] for d in X)}/{len(X)}  out {mean(d['out'] for d in X):.0f}  US${mean(d['usd'] for d in X):.4f}  {mean(d['s'] for d in X):.1f}s")
