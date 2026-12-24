"""Mismo tema y forma, distintos modelos/razonamiento, sin reparar: costo, fallas y puesto en un jurado a ciegas."""
import sys, json, random, re, collections; R = __file__.rsplit("/", 2)[0]; sys.path[:0] = [R, R + "/tests"]
from concurrent.futures import ThreadPoolExecutor
from poema import *
CFG = {"opus": ("claude-opus-5-6", "low", False), "opus-medio": ("claude-opus-5-6", "medium", True), "fable": ("claude-fable-5-2", "low", False), "fable-medio": ("claude-fable-5-2", "medium", True)}
J = [("decima", "un pulpo en la cola del banco"), ("soneto", "la abuela que guarda un secreto"), ("romance", "el último tren en pleno invierno")]
def g(x):
    (f, t), n = x
    try: r = llm(prompt_borrador(f, t), SISTEMA, *CFG[n])
    except Exception as e: return x, {"error": str(e)[:150]}
    return x, r
D = dict(ThreadPoolExecutor(9).map(g, [(j, n) for j in J for n in CFG]))
for n in CFG:
    X = [(j, D[j, n]) for j in J]
    print(n, [(r["error"] if "error" in r else f"{len(revisar(partir(r['texto']), j[0]))} fallas {r['out']}tok US${r['usd']:.3f} {r['s']:.0f}s") for j, r in X])
def jz(x):
    j, juez, s = x; o = [n for n in CFG if "error" not in D[j, n]]; random.Random(s).shuffle(o)
    r = llm(f"Tema: {j[1]}\n\n" + "\n\n".join(f"[{i+1}]\n{D[j, n]['texto']}" for i, n in enumerate(o)) + "\n\nOrdenalos de mejor a peor como poemas. Respondé solo los números separados por comas.", "Sos un jurado de poesía exigente.", MODELOS[juez], "low")
    return [o[int(k) - 1] for k in re.findall(r"\d", r["texto"])[:len(o)]]
P = collections.defaultdict(list)
for o in ThreadPoolExecutor(8).map(jz, [(j, z, s) for j in J for z in ("opus", "sonnet") for s in (1, 2)]):
    for i, n in enumerate(o): P[n].append(i + 1)
print("puesto medio:", {n: round(sum(v) / len(v), 2) for n, v in P.items()})
for n in CFG: print(f"\n## {n}\n{D[J[0], n].get('texto')}")
