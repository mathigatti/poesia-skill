"""python3 reparaciones.py <borradores> <reparador> <banco 0|1> <alternativas>: repara borradores guardados y compara de a pares"""
import sys, json, collections; R = __file__.rsplit("/", 2)[0]; sys.path[:0] = [R, R + "/tests"]
from concurrent.futures import ThreadPoolExecutor
import poema; from poema import *
b, rep, banco, alt = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
orig = poema.prompt_reparar
poema.prompt_reparar = lambda *a: orig(*a[:4], bool(banco), alt)
D = json.load(open(f"{R}/data/borr_{b}.json"))
def g(d):
    try: return {**generar(d["forma"], d["tema"], rep, borrador={k: d[k] for k in ("texto", "in", "out", "think", "usd", "api_s", "s")}), "forma": d["forma"], "tema": d["tema"], "antes": partir(d["texto"])}
    except Exception as e: return {"error": str(e)[:200]}
S = list(ThreadPoolExecutor(2).map(g, D)); err = [s for s in S if "error" in s]; S = [s for s in S if "error" not in s]
json.dump(S, open(f"{R}/data/rep_{b}_{rep}_{banco}_{alt}.json", "w"), ensure_ascii=False)
f0 = sum(len(revisar(s["antes"], s["forma"])) for s in S); f1 = sum(len(s["mal"]) for s in S); a = lambda k: sum(s[k] for s in S) / len(S)
print(f"{b:9} rep={rep} banco={banco} alt={alt}: perfectos {sum(not revisar(s['antes'], s['forma']) for s in S)} -> {sum(not s['mal'] for s in S)}/{len(S)} | versos fallados {f0} -> {f1} | llamadas {a('llamadas'):.2f} out {a("out"):.0f} (think {a("think"):.0f}) US${a('usd'):.4f} api {a('api_s'):.1f}s total {a('s'):.1f}s | errores {len(err)} {err[:1]}")
