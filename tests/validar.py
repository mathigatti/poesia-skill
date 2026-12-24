"""python3 validar.py <modelo> <parte 0-3> : pipeline final con temas nuevos"""
import sys, json; R = __file__.rsplit("/", 2)[0]; sys.path[:0] = [R, R + "/tests"]
from concurrent.futures import ThreadPoolExecutor
from poema import *; from temas import temas
mod, parte = sys.argv[1], int(sys.argv[2])
T = temas(48, seed=2026); J = [(f, T[i * 8 + parte * 2 + j]) for i, f in enumerate(FORMAS) for j in range(2)]
def g(x):
    try: return {"forma": x[0], "tema": x[1], **generar(*x, mod)}
    except Exception as e: return {"forma": x[0], "tema": x[1], "error": str(e)[:200]}
json.dump(list(ThreadPoolExecutor(2).map(g, J)), open(f"{R}/data/val_{mod}_{parte}.json", "w"), ensure_ascii=False)
