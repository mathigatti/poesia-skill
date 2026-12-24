"""python3 jueces.py: puntaje a ciegas 1-10 de tema, sentido y calidad poética"""
import sys, json, random, collections, re; R = __file__.rsplit("/", 2)[0]; sys.path[:0] = [R, R + "/tests"]
from concurrent.futures import ThreadPoolExecutor
from statistics import mean, stdev
from poema import *
def carga(n): return {(d["forma"], d["tema"]): d for d in json.load(open(f"{R}/data/{n}.json"))}
A = {"sonnet crudo": {k: d["antes"] for k, d in carga("rep_sonnet_1_sonnet_1_2").items()}}
for n, f in {"sonnet+sonnet": "rep_sonnet_1_sonnet_1_2", "opus+opus": "rep_opus_1_opus_1_2", "opus+sonnet": "rep_opus_1_sonnet_1_2", "haiku+sonnet": "rep_haiku_1_sonnet_1_2"}.items(): A[n] = {k: d["versos"] for k, d in carga(f).items()}
K = [k for k in A["sonnet crudo"] if all(k in v for v in A.values())]
def g(x):
    k, juez = x; o = list(A); random.Random(str(x)).shuffle(o)
    p = f"Tema pedido: {k[1]}. Forma: {k[0]}.\n\n" + "\n\n".join(f"[{i+1}]\n" + "\n".join(A[n][k]) for i, n in enumerate(o))
    p += "\n\nPuntuá cada poema de 1 a 10 (usá todo el rango, sé exigente; 5 = mediocre). Ignorá la métrica. Una línea por poema, sin nada más: número|tema|sentido|poesia (tema = respeta el tema; sentido = gramática y coherencia entre versos; poesia = imágenes, sin ripios)"
    try: r = llm(p, "Sos jurado de un concurso de poesía, severo y justo.", MODELOS[juez], "low")
    except Exception as e: return []
    return [(juez, o[int(a) - 1], k[0], int(b), int(c), int(d)) for a, b, c, d in re.findall(r"^\s*\[?(\d)\]?\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)", r["texto"], re.M)]
N = [z for l in ThreadPoolExecutor(8).map(g, [(k, j) for k in K for j in ("opus", "sonnet")]) for z in l]
json.dump(N, open(R + "/data/jueces.json", "w"))
for n in A:
    print(f"{n:14}", " | ".join(f"{j}: tema {mean(z[3] for z in N if z[:2]==(j,n)):.1f} sentido {mean(z[4] for z in N if z[:2]==(j,n)):.1f} poesía {mean(z[5] for z in N if z[:2]==(j,n)):.1f} (n={sum(z[:2]==(j,n) for z in N)})" for j in ("opus", "sonnet")))
