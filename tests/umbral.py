import sys, json, random; R = __file__.rsplit("/", 2)[0]; sys.path.insert(0, R)
import poema; from poema import *; from metrica import *
random.seed(3); B, M = [], []
for l in open(R + "/data/gold.jsonl"):
    p = json.loads(l)
    if p["fuente"] != "sonetos": continue
    for v, s in zip(p["versos"], p["silabas"]):
        w = v.split()
        if s != 11 or len(w) < 4: continue
        i = random.randrange(1, len(w) - 1); k = len(silabas(w[i])[0])
        B.append(costo(v, 11) if costo(v, 11) is not None else 9)
        if k == 1:                       # el error típico del LLM es de ±1: sacar o duplicar un monosílabo
            for r in (w[:i] + w[i+1:], w[:i] + ["tan"] + w[i:]):
                r = " ".join(r); c = costo(r, 11); M.append((c if c is not None else 9, contar(r)))
M = [c for c, n in M if n != 11]
D = [d for m in ("sonnet_0", "sonnet_1", "opus_0", "opus_1") for d in json.load(open(f"{R}/data/borr_{m}.json"))]
for u in (0, .35, .5, .6, .7, .8, 1.0):
    poema.UMBRAL = u
    print(f"umbral {u}: buenos {sum(b<=u for b in B)/len(B):.1%}  rotos ±1 {sum(b<=u for b in M)/len(M):.1%}  borradores sin fallas {sum(not revisar(partir(d['texto']), d['forma']) for d in D)}/{len(D)}")
poema.UMBRAL = .5
print([(v, contar(v), FORMAS[d["forma"]][0][i], round(costo(v, FORMAS[d["forma"]][0][i]) or 9, 2)) for d in D for i, v in enumerate(partir(d["texto"])) if "metro" in revisar(partir(d["texto"]), d["forma"]).get(i, {})][:40])
