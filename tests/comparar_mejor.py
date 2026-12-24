"""Modo normal contra --mejor en temas nuevos, a ciegas y en los dos órdenes. -> data/mejor.json"""
import sys, json, os, time, collections; R = __file__.rsplit("/", 2)[0]; sys.path[:0] = [R, R + "/tests"]
from concurrent.futures import ThreadPoolExecutor
from poema import *; from mejor import mejor, CRITERIO, JURADO; from temas import temas
T = list(zip(["decima", "soneto", "cuarteta", "romance", "lira", "soneto", "redondilla", "decima"], temas(8, seed=99)))
hechos = []
def avance():
    f = os.path.expanduser("~/.claude/progress/comparar-mejor.json"); json.dump({"name": "comparar-mejor", "done": len(hechos), "total": len(T), "ts": time.time()}, open(f + ".tmp", "w")); os.replace(f + ".tmp", f)
def g(x):
    f, t = x
    a = generar(f, t); t0 = time.time(); b = mejor(f, t); b["s"] = time.time() - t0
    V = []
    for j in ("opus", "sonnet"):
        for inv in (0, 1):
            p = [a["versos"], b["versos"]][::-1 if inv else 1]
            r = llm(f"Tema: {t}. Forma: {f}.\n\n[1]\n" + "\n".join(p[0]) + "\n\n[2]\n" + "\n".join(p[1]) + f"\n\n{CRITERIO}\n¿Cuál es mejor? Respondé solo 1 o 2.", JURADO, MODELOS[j], "low")["texto"]
            V.append((j, ("2" in r) != bool(inv)))
    hechos.append(1); avance(); print(f"{f:10} mejor gana {sum(v for _, v in V)}/4  US${b['usd']:.2f} {b['s']:.0f}s  mide bien: {not revisar(b['versos'], f)}  | {t}")
    return {"forma": f, "tema": t, "normal": a, "mejor": b, "votos": V}
avance(); S = list(ThreadPoolExecutor(4).map(g, T)); json.dump(S, open(R + "/data/mejor.json", "w"), ensure_ascii=False)
for j in ("opus", "sonnet"): print(j, "prefiere --mejor:", sum(v for s in S for k, v in s["votos"] if k == j), "de", 2 * len(S))
