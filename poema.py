"""Genera poemas en español con métrica y rima verificadas.

python3 poema.py soneto "un colectivo vacío a la madrugada" [-m opus] [-v]
python3 poema.py soneto "tema" --mejor [-n 6]     # lento y más caro: varios borradores, jurado y reescritura
python3 poema.py --revisar soneto < poema.txt     # solo mide, sin llamar al LLM
"""
import argparse, collections, json, re, sys, time
from pathlib import Path
from llm import llm
from metrica import contar, costo, palabras, rima, ultima

MODELOS = {"haiku": "claude-haiku-4-5", "sonnet": "claude-sonnet-5-6", "opus": "claude-opus-5-6", "fable": "claude-fable-5-2"}
BANCO = json.loads((Path(__file__).parent / "data/rimas.json").read_text())
UMBRAL = 0.5     # licencia máxima: acepta 92% de versos clásicos y 0,1% de versos rotos

# metros por verso, esquema ('-' = suelto), tipo de rima, ejemplo
FORMAS = {
    "pareados": ([8] * 8, "aabbccdd", "consonante", "Canta el gallo en el corral,\nse despierta el animal;\nsale el sol por la ventana,\nhuele a pan en la mañana.\nMi abuelo calienta el mate,\nla abuela corta el tomate,\nllega el perro del vecino\ny se acuesta en el camino."),
    "redondilla": ([8] * 4, "abba", "consonante", "Hombres necios que acusáis\na la mujer sin razón,\nsin ver que sois la ocasión\nde lo mismo que culpáis"),
    "cuarteta": ([8] * 4, "abab", "consonante", "Yo soy un hombre sincero\nde donde crece la palma,\ny antes de morirme quiero\nechar mis versos del alma"),
    "seguidilla": ([7, 5, 7, 5], "-a-a", "asonante", "Pues andáis en las palmas,\nángeles santos,\nque se duerme mi niño,\ntened los ramos"),
    "romance": ([8] * 8, "-a-a-a-a", "asonante", "Siendo mozo Alvargonzález,\ndueño de mediana hacienda,\nque en otras tierras se dice\nbienestar y aquí opulencia,\nen la feria de Berlanga\nprendóse de una doncella,\ny la tomó por mujer\nal año de conocerla"),
    "lira": ([7, 11, 7, 7, 11], "abaBB".lower(), "consonante", "En una noche oscura,\ncon ansias, en amores inflamada,\n¡oh dichosa ventura!,\nsalí sin ser notada,\nestando ya mi casa sosegada."),
    "decima": ([8] * 10, "abbaaccddc", "consonante", "Yo sueño que estoy aquí\ndestas prisiones cargado,\ny soñé que en otro estado\nmás lisonjero me vi.\n¿Qué es la vida? Un frenesí.\n¿Qué es la vida? Una ilusión,\nuna sombra, una ficción,\ny el mayor bien es pequeño;\nque toda la vida es sueño,\ny los sueños, sueños son."),
    "soneto": ([11] * 14, "abbaabbacdcdcd", "consonante", "Detente, sombra de mi bien esquivo,\nimagen del hechizo que más quiero,\nbella ilusión por quien alegre muero,\ndulce ficción por quien penosa vivo.\nSi al imán de tus gracias atractivo\nsirve mi pecho de obediente acero,\n¿para qué me enamoras lisonjero,\nsi has de burlarme luego fugitivo?\nMas blasonar no puedes satisfecho\nde que triunfa de mí tu tiranía;\nque aunque dejas burlado el lazo estrecho\nque tu forma fantástica ceñía,\npoco importa burlar brazos y pecho\nsi te labra prisión mi fantasía."),
}
SISTEMA = "Sos un poeta con oído perfecto para la métrica del español. Imágenes concretas, sintaxis natural, sin ripios ni frases hechas. Escribís de inmediato, de oído, sin deliberar. Respondés solo con versos, uno por línea, sin título ni comentarios."

REGLA = ("Regla principal: cada verso es una unidad de sentido y termina donde uno haría una pausa al hablar. Nunca separes entre dos versos "
         "el verbo de su complemento, el sustantivo de su adjetivo, ni una preposición de lo que sigue. "
         "Mal: «El vecino abrió / la puerta del patio». Bien: «Abrió la puerta el vecino, / entró la luz en el patio».")


def describir(forma):
    m, e, tipo, _ = FORMAS[forma]
    med = f"{len(m)} versos de {m[0]} sílabas métricas" if len(set(m)) == 1 else f"{len(m)} versos de {'-'.join(map(str, m))} sílabas métricas"
    return f"{forma}: {med}, rima {tipo} {e}" + (" (- = verso suelto)" if "-" in e else "")


def prompt_borrador(forma, tema, ejemplo=True):
    p = f"Escribí un poema. Forma: {describir(forma)}.\nTema: {tema}."
    return p + (f"\n\nMolde métrico (copiá la forma, no el contenido):\n{FORMAS[forma][3]}" if ejemplo else "") + f"\n\n{REGLA}"


def partir(t):
    v = [re.sub(r"^\s*(\d+[.):]\s*|[-*•]\s+)", "", x).strip(" *") for x in t.split("\n")]
    return [x for x in v if palabras(x) and not x.startswith("#")]


def revisar(versos, forma):
    """-> {n: {"metro": (tiene, debe)} y/o {"rima": clave}}. Vacío = perfecto."""
    m, e, tipo, _ = FORMAS[forma]
    if len(versos) != len(m): return {-1: {"cantidad": len(versos)}}
    idx = 0 if tipo == "consonante" else 1
    ks = [rima(ultima(v))[idx] for v in versos]
    mal = collections.defaultdict(dict)
    for i, v in enumerate(versos):
        c = costo(v, m[i])
        if c is None or c > UMBRAL: mal[i]["metro"] = (contar(v), m[i])
    usadas = {}
    for l in dict.fromkeys(e.replace("-", "")):
        g = [i for i, x in enumerate(e) if x == l]
        votos = collections.Counter(ks[i] for i in g)
        # clave del grupo: la más votada, y ante empate la de versos que ya miden bien
        k = max(votos, key=lambda k: (k not in usadas, votos[k], sum(i not in mal for i in g if ks[i] == k)))
        usadas[k] = l
        vistas = set()
        for i in g:
            w = ultima(versos[i]).lower()
            if ks[i] != k or w in vistas: mal[i]["rima"] = k
            vistas.add(w)
    return dict(mal)


def sugerencias(clave, tipo, evitar, n=12):
    if tipo == "consonante": ws = BANCO.get(clave, [])
    else: ws = [w for f in BANCO.values() if rima(f[0])[1] == clave for w in f[:3]]
    return [w for w in ws if w not in evitar][:n]


def prompt_reparar(versos, forma, tema, mal, banco=True, alt=2):
    m, e, tipo, _ = FORMAS[forma]
    idx = 0 if tipo == "consonante" else 1
    fin = [ultima(v).lower() for v in versos]
    L = [f"Tema: {tema}. Poema ({describir(forma)}):"] + [f"{i+1}. {v}" for i, v in enumerate(versos)] + ["", "Hay que reescribir estos versos:"]
    for i, p in sorted(mal.items()):
        s = f"{i+1}: debe medir {m[i]}" + (f" (mide {p['metro'][0]})" if "metro" in p else "")
        if e[i] != "-":
            k = p.get("rima") or rima(fin[i])[idx]
            comp = [fin[j] for j in range(len(m)) if e[j] == e[i] and j != i and rima(fin[j])[idx] == k]
            s += f", rimar en {tipo} con {'/'.join(comp) or '-' + k}"
            sug = sugerencias(k, tipo, set(fin)) if banco else []
            if sug: s += f" (p. ej. {', '.join(sug)})"
        L.append(s)
    L.append(f"\n{REGLA}\n\nPara cada uno da {alt} alternativas que sigan la frase y el sentido de los versos vecinos. Las primeras alternativas de todos los versos tienen que funcionar juntas; las segundas también. Con la puntuación que corresponda. Formato, una por línea: número|verso. Escribí directo, nada más.")
    return "\n".join(L)


def aplicar(versos, forma, texto, mal):
    """Usa un conjunto entero si alguno cierra todo; si no, la primera alternativa válida de cada verso. Nunca empeora."""
    alts = collections.defaultdict(list)
    for a, b in re.findall(r"^\s*(\d+)\s*\|\s*(.+)$", texto, re.M): alts[int(a) - 1].append(b.strip())
    for j in range(max(map(len, alts.values()), default=0)):
        v = [alts[i][j] if i in mal and j < len(alts.get(i, [])) else x for i, x in enumerate(versos)]
        if not revisar(v, forma): return v
    v = list(versos)
    for i in sorted(mal):
        mejor = min([v[i]] + alts.get(i, []), key=lambda x: puntaje(v[:i] + [x] + v[i + 1:], forma))
        v[i] = mejor
    return v


def puntaje(versos, forma):
    r = revisar(versos, forma)
    return sum(len(p) for p in r.values())


def generar(forma, tema, modelo="opus", reparador=None, vueltas=2, ejemplo=True, banco=True, borrador=None):
    mod, rep = MODELOS[modelo], MODELOS[reparador or modelo]
    r = borrador or llm(prompt_borrador(forma, tema, ejemplo), SISTEMA, mod, "low")
    llamadas, v = [r], partir(r["texto"])
    mal = revisar(v, forma)
    while mal and len(llamadas) <= vueltas:
        if -1 in mal:
            r = llm(prompt_borrador(forma, tema, True), SISTEMA, rep, "low"); llamadas.append(r)
            n = partir(r["texto"]); v = n if -1 not in revisar(n, forma) else v
        else:
            r = llm(prompt_reparar(v, forma, tema, mal, banco), SISTEMA, rep, "low"); llamadas.append(r)
            v = aplicar(v, forma, r["texto"], mal)
        mal = revisar(v, forma)
    return {"versos": v, "mal": mal, "llamadas": len(llamadas), **{k: sum(x[k] for x in llamadas) for k in ("in", "out", "think", "usd", "api_s", "s")}}


def informe(versos, forma):
    m, e, tipo, _ = FORMAS[forma]
    mal = revisar(versos, forma)
    if -1 in mal: return f"Tiene {len(versos)} versos y van {len(m)}."
    L = []
    for i, p in sorted(mal.items()):
        s = f"{i+1}. {versos[i]}\n  "
        if "metro" in p: s += f" mide {p['metro'][0]}, debe medir {p['metro'][1]}."
        if "rima" in p:
            s += f" debe rimar en {tipo} -{p['rima']} sin repetir palabra: {', '.join(sugerencias(p['rima'], tipo, {ultima(v).lower() for v in versos}))}"
        L.append(s)
    return "\n".join(L) or "OK"


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--revisar" and sys.argv[2] in FORMAS:
        s = informe(partir(sys.stdin.read()), sys.argv[2]); print(s); sys.exit(s != "OK")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("forma", choices=FORMAS)
    ap.add_argument("tema", nargs="+")
    ap.add_argument("-m", "--modelo", choices=MODELOS, default="opus", help="fable requiere créditos de uso")
    ap.add_argument("--mejor", action="store_true", help="el mejor poema posible, sin apuro")
    ap.add_argument("-n", type=int, default=6, help="borradores en --mejor (más = mejor y más caro)")
    ap.add_argument("-v", action="store_true", help="muestra tokens, costo y tiempo")
    a = ap.parse_args()
    t = time.time()
    if a.mejor:
        from mejor import mejor
        r = mejor(a.forma, " ".join(a.tema), a.modelo, max(1, a.n), lambda s: print(f"[{s}]", file=sys.stderr, flush=True))
    else:
        r = generar(a.forma, " ".join(a.tema), a.modelo)
    print("\n".join(r["versos"]))
    if r["mal"]: print("\n[quedaron fallas]", {i + 1: p for i, p in r["mal"].items()}, file=sys.stderr)
    if a.v: print(f"\n[{r['llamadas']} llamadas, {r['out']} tokens de salida, US${r['usd']:.4f}, {time.time() - t:.1f}s]", file=sys.stderr)
