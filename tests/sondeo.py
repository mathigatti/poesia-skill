import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from concurrent.futures import ThreadPoolExecutor
from llm import llm; from metrica import *
P = "Escribí una décima espinela (10 versos octosílabos, rima consonante abbaaccddc) sobre: un colectivo vacío a la madrugada. Respondé solo con los versos."
cfg = [("claude-haiku-4-5", None, False), ("claude-haiku-4-5", None, True), ("claude-haiku-5-5", None, False), ("claude-haiku-5-5", "low", True), ("claude-sonnet-5-6", None, False), ("claude-sonnet-5-6", "low", True), ("claude-opus-5-6", "low", True), ("claude-opus-5-6", "low", False)]
def f(c):
    try: return c, llm(P, "Sos poeta.", *c)
    except Exception as e: return c, str(e)
for c, r in ThreadPoolExecutor(8).map(f, cfg):
    if isinstance(r, str): print(c, "ERROR", r); continue
    v = [x.strip() for x in r["texto"].split("\n") if x.strip()]
    print(c, {k: round(x, 4) for k, x in r.items() if k != "texto"}, [contar(x) for x in v], esquema(v), "\n   ", " / ".join(v))
