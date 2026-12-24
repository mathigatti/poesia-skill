"""Modo lento: varios borradores con enfoques distintos, jurado, reescritura de finalistas y votación final."""
import collections, random, re, sys
from concurrent.futures import ThreadPoolExecutor
from llm import llm
import poema as P

ENFOQUES = [
    "una escena concreta que avanza en el tiempo, contada con objetos y gestos",
    "primera persona, íntima, hablándole a alguien",
    "humor seco: una situación absurda contada con total seriedad",
    "una sola metáfora sostenida de principio a fin",
    "un detalle mínimo que al final cambia el sentido de todo lo anterior",
    "tono de copla popular: directo, musical, con remate memorable",
    "mirada extrañada, como quien ve la cosa por primera vez",
    "melancólico y sobrio, sin nombrar nunca la emoción",
]
CRITERIO = ("Criterio: que se entienda a la primera lectura y cada frase tenga sentido literal; imágenes propias y precisas; "
            "fidelidad al tema; cierre fuerte. Castigá palabras puestas para rimar, frases forzadas, "
            "clichés y vaguedades. Falta grave: que un final de verso parta la frase (verbo / complemento, sustantivo / adjetivo).")
JURADO = "Sos un jurado de poesía en español, severo y concreto."


def numerados(ps):
    return "\n\n".join(f"[{i+1}]\n" + "\n".join(p) for i, p in enumerate(ps))


def mejor(forma, tema, modelo="opus", n=6, avisar=lambda s: None):
    mod, gasto = P.MODELOS[modelo], []

    def pedir(prompt, sistema):
        r = llm(prompt, sistema, mod, "medium", True)
        gasto.append(r)
        return r["texto"]

    def pulir(prompt):
        """Escribe con el prompt dado y repara hasta que mida bien; None si no llega."""
        try:
            r = P.generar(forma, tema, modelo, vueltas=3, borrador=llm(prompt, P.SISTEMA, mod, "low"))
        except RuntimeError as e:
            avisar(f"un borrador falló: {e}")
            return None
        gasto.append(r)
        return None if r["mal"] else r["versos"]

    def votar(ps, votos=3):
        """Borda con el orden mezclado en cada voto -> índices de mejor a peor."""
        def voto(s):
            o = list(range(len(ps))); random.Random(s).shuffle(o)
            t = pedir(f"Tema: {tema}. Forma: {forma} (la métrica ya está verificada, no la juzgues).\n\n{numerados([ps[i] for i in o])}\n\n{CRITERIO}\n"
                      "Ordenalos de mejor a peor. Respondé solo los números separados por comas.", JURADO)
            ks = [int(k) - 1 for k in re.findall(r"\d+", t)]
            return [o[k] for k in dict.fromkeys(ks) if 0 <= k < len(ps)]
        pts = collections.Counter({i: 0 for i in range(len(ps))})
        for orden in ex.map(voto, range(votos)):
            for pos, i in enumerate(orden): pts[i] += len(ps) - pos
        return [i for i, _ in pts.most_common()]

    def reescribir(v):
        txt = "\n".join(v)
        c = pedir(f"Tema: {tema}. Forma: {forma}.\n\n{txt}\n\n{CRITERIO}\nNombrá los 2 o 3 puntos más débiles, citando el verso, y qué haría falta. Máximo 80 palabras.", JURADO)
        return pulir(P.prompt_borrador(forma, tema) + f"\n\nEsta es tu versión anterior:\n{txt}\n\nCrítica recibida:\n{c}\n\nEscribí la versión definitiva: conservá lo que funciona y resolvé la crítica, aunque tengas que rehacer estrofas.")

    with ThreadPoolExecutor(4) as ex:
        avisar(f"{n} borradores...")
        ps = [p for p in ex.map(pulir, [P.prompt_borrador(forma, tema) + f"\n\nEnfoque: {ENFOQUES[i % len(ENFOQUES)]}." for i in range(n)]) if p]
        if not ps: raise RuntimeError("ningún borrador cumplió la forma")
        avisar(f"{len(ps)} válidos, elige el jurado...")
        fin = [ps[i] for i in votar(ps)[:2]] if len(ps) > 1 else ps
        avisar("reescribiendo finalistas...")
        fin += [p for p in ex.map(reescribir, fin) if p and p not in fin]
        avisar(f"votación final entre {len(fin)}...")
        g = votar(fin)[0] if len(fin) > 1 else 0
    return {"versos": fin[g], "mal": {}, "borradores": ps, "llamadas": sum(r.get("llamadas", 1) for r in gasto),
            **{k: sum(r[k] for r in gasto) for k in ("in", "out", "think", "usd", "api_s")}}
