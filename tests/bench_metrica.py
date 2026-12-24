import json, sys, random, collections, time
R = __file__.rsplit("/", 2)[0]; sys.path.insert(0, R)
from metrica import *
G = [json.loads(l) for l in open(R + "/data/gold.jsonl")]
C = collections.Counter; tot, nat, lic, ctx, n0 = C(), C(), C(), C(), 0
err = []; random.seed(1); t0 = time.time()
for p in G:
    f = p["fuente"]
    pares = [(v, s) for v, s in zip(p["versos"], p["silabas"]) if len(palabras(v)) > 1]
    # contexto: el metro (o par de metros) del poema sale del propio conteo, sin mirar el gold
    c = C(contar(v) for v, _ in pares); top = [m for m, k in c.most_common(2) if k >= .15 * len(pares)]
    for v, s in pares:
        r = analizar(v); tot[f] += 1; nat[f] += contar(v) == s
        lic[f] += r.get(s, 9) <= 1.0
        g = min(r, key=lambda m: r[m] + (0 if m in top else 1.3)); ctx[f] += g == s
        if g != s: err.append((f, s, g, dict(sorted(r.items())), v))
for f in tot: print(f"{f:8} n={tot[f]:6}  conteo natural {nat[f]/tot[f]:.1%} | acepta el metro real con licencia leve {lic[f]/tot[f]:.1%} | con contexto del poema {ctx[f]/tot[f]:.1%}")
print(f"{sum(tot.values())/(time.time()-t0):.0f} versos/s")
# versos rotos: quitar o repetir una palabra de versos de 11 -> ¿los deja pasar como 11?
fa = {0: 0, .5: 0, 1.0: 0}; ok = C(); n = 0
for p in G:
    if p["fuente"] != "sonetos": continue
    for v, s in zip(p["versos"], p["silabas"]):
        w = v.split()
        if s != 11 or len(w) < 4 or random.random() > .3: continue
        i = random.randrange(1, len(w) - 1); k = len(silabas(w[i])[0])
        if k < 2: continue
        roto = " ".join(w[:i] + w[i + 1:]); n += 1
        for u in fa:
            fa[u] += (costo(roto, 11) if costo(roto, 11) is not None else 9) <= u; ok[u] += (costo(v, 11) if costo(v, 11) is not None else 9) <= u
print("umbral de licencia -> acepta buenos / acepta rotos:", {u: (f"{ok[u]/n:.1%}", f"{fa[u]/n:.1%}") for u in fa}, "n", n)
# rima
b = C()
for p in G:
    v = p["versos"]
    if p["fuente"] == "sonetos" and len(v) == 14:
        for tipo in ("consonante", "asonante"): b["son " + tipo] += esquema(v[:8], tipo) in ("ABBAABBA", "ABABABAB")
        b["son"] += 1
    if p["fuente"] == "fierro":
        for tipo in ("consonante", "asonante"): b["fie " + tipo] += esquema(v, tipo) in ("-AABBA",) or esquema(v, tipo) == "AAABBA"
        b["fie"] += 1
print(dict(b))
if "-e" in sys.argv:
    for e in random.sample(err, 45): print(*e)
