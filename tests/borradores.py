"""python3 borradores.py <modelo> <0|1 ejemplo> <temas por forma>  -> data/borr_<modelo>_<ej>.json"""
import sys, json; R = __file__.rsplit("/", 2)[0]; sys.path[:0] = [R, R + "/tests"]
from concurrent.futures import ThreadPoolExecutor
from poema import *; from temas import temas
mod, ej, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
T = temas(n * len(FORMAS)); J = [(f, T[i * n + j]) for i, f in enumerate(FORMAS) for j in range(n)]
def g(x):
    try: return {"forma": x[0], "tema": x[1], **llm(prompt_borrador(*x, bool(ej)), SISTEMA, MODELOS[mod], "low")}
    except Exception as e: return {"error": str(e)[:200]}
D = list(ThreadPoolExecutor(1).map(g, J)); err = [d for d in D if "error" in d]; D = [d for d in D if "error" not in d]
json.dump(D, open(f"{R}/data/borr_{mod}_{ej}.json", "w"), ensure_ascii=False)
ok = met = tot = rim = nr = 0; por = {}
for d in D:
    v = partir(d["texto"]); m = revisar(v, d["forma"]); ok += not m; por.setdefault(d["forma"], []).append(int(not m))
    if -1 in m: continue
    tot += len(v); met += len(v) - sum("metro" in p for p in m.values()); k = len(FORMAS[d["forma"]][1].replace("-", "")); nr += k; rim += k - sum("rima" in p for p in m.values())
a = lambda k: sum(d[k] for d in D) / len(D)
print(f"{mod:6} ej={ej} perfectos {ok}/{len(D)} | versos en metro {met/tot:.0%} | rimas {rim/nr:.0%} | out {a('out'):.0f} (think {a('think'):.0f}) in {a('in'):.0f} | US${a('usd'):.4f} | api {a('api_s'):.1f}s total {a('s'):.1f}s |", {k[:4]: f"{sum(x)}/{len(x)}" for k, x in por.items()}, "errores", len(err), err[:1])
