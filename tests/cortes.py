"""¿Qué hace que corte frases entre versos? Compara condiciones con un juez a ciegas.
Los moldes de FORMAS ya son los de versos cerrados; la condición "actual" original usaba otros en décima y lira."""
import sys, json, re; R = __file__.rsplit("/", 2)[0]; sys.path[:0] = [R, R + "/tests"]
from concurrent.futures import ThreadPoolExecutor
from statistics import mean
import poema; from poema import *; from temas import temas
REGLA = ("\n\nRegla principal: cada verso es una unidad de sentido y termina donde uno haría una pausa al hablar. Nunca separes entre dos versos "
         "el verbo de su complemento, el sustantivo de su adjetivo, ni una preposición de lo que sigue. "
         "Mal: «Una máquina escribía / de oído, cada mañana». Bien: «Una máquina cantaba, / otra contaba con dedos».")
MOLDE = {"decima": "Yo sueño que estoy aquí\ndestas prisiones cargado,\ny soñé que en otro estado\nmás lisonjero me vi.\n¿Qué es la vida? Un frenesí.\n¿Qué es la vida? Una ilusión,\nuna sombra, una ficción,\ny el mayor bien es pequeño;\nque toda la vida es sueño,\ny los sueños, sueños son.",
         "lira": "En una noche oscura,\ncon ansias, en amores inflamada,\n¡oh dichosa ventura!,\nsalí sin ser notada,\nestando ya mi casa sosegada."}
print("moldes", [revisar(partir(m), f) for f, m in MOLDE.items()])
J = list(zip(["decima", "soneto", "cuarteta", "decima", "romance", "lira"] * 2, temas(12, seed=314)))
COND = ["actual", "sin diccionario", "claude solo", "regla", "regla sin dicc."]
def g(x):
    (f, t), c = x
    p = prompt_borrador(f, t, c != "claude solo").replace("\n\n" + poema.REGLA, "")
    if c.startswith("regla"):
        if f in MOLDE: p = p.replace(FORMAS[f][3], MOLDE[f])
        p += REGLA
    try:
        b = llm(p, SISTEMA, MODELOS["opus"], "low")
        if c == "claude solo": v = partir(b["texto"]); r = {**b, "versos": v, "mal": revisar(v, f)}
        else: r = generar(f, t + ("." + REGLA if c.startswith("regla") else ""), "opus", borrador=b, banco="sin" not in c)
        k = llm("\n".join(f"{i+1}. {v}" for i, v in enumerate(r["versos"])) + "\n\nMarcá los versos cuyo final corta la frase de modo raro para un oyente común: separa verbo y complemento, sustantivo y adjetivo, o preposición y término. "
                "No marques los que terminan en pausa natural ni los seguidos por una oración que empieza con que, y, cuando, donde, etc.\nRespondé dos líneas: cortes: <números separados por comas, o ninguno>\ncalidad: <1 a 10, exigente>", "Sos editor de poesía en español.", MODELOS["sonnet"], "low")["texto"]
        l = re.search(r"cortes:\s*(.*)", k, re.I).group(1); q = int(re.search(r"calidad:\D*(\d+)", k, re.I).group(1))
        return {"c": c, "f": f, "t": t, "v": r["versos"], "mal": len(r["mal"]), "cortes": [int(n) for n in re.findall(r"\d+", l)], "q": q, "usd": r["usd"], "ll": r.get("llamadas", 1)}
    except Exception as e: return {"c": c, "error": repr(e)[:150]}
S = list(ThreadPoolExecutor(12).map(g, [(j, c) for j in J for c in COND]))
json.dump(S, open(R + "/data/cortes.json", "w"), ensure_ascii=False)
for c in COND:
    X = [s for s in S if s["c"] == c and "error" not in s]; e = [s["error"] for s in S if s["c"] == c and "error" in s]
    print(f"{c:16} cortes {sum(len(s['cortes']) for s in X)}/{sum(len(s['v']) for s in X)} versos | poemas sin cortes {sum(not s['cortes'] for s in X)}/{len(X)} | miden bien {sum(not s['mal'] for s in X)}/{len(X)} | calidad {mean(s['q'] for s in X):.1f} | llamadas {mean(s['ll'] for s in X):.2f} US${mean(s['usd'] for s in X):.3f}", e[:1])
for s in S[:5] + S[15:20]:
    if "error" not in s: print(f"\n## {s['c']} | {s['f']} | {s['t']} | cortes {s['cortes']}\n" + "\n".join(s["v"]))
