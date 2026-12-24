"""Métrica y rima del español.

contar("Cultivo una rosa blanca") -> 8
costo(verso, 11) -> 0 si mide 11 naturalmente; >0 si necesita licencias; None si no llega.
"""
import re
import unicodedata
from functools import lru_cache

VOC = "aeiouáéíóúïü"
TILDE = str.maketrans("áéíóúïü", "aeiouiu")
ATONAS = set("""el la los las lo un una unos unas al del a ante bajo con contra de desde en entre hacia hasta
para por sin sobre tras y e o u ni que si pero mas sino aunque porque pues como cuando donde cual quien cuyo cuya
cuyos cuyas me te se le les nos os mi mis tu tus su sus nuestro nuestra nuestros nuestras vuestro vuestra
don doña fray san tan""".split())


def limpiar(p):
    p = unicodedata.normalize("NFC", p.lower())
    return p.translate(str.maketrans("àèìòùâêîôûäëö", "áéíóúaeiouaeo"))


def _nucleos(p):
    """Parte una palabra en vocales sueltas marcadas: (letra, pos). La u muda (que, gui) y la h no cuentan."""
    p = re.sub(r"qu(?=[eiéí])", "q", p)
    p = re.sub(r"gu(?=[eiéí])", "g", p)
    p = p.replace("gü", "gw")
    p = re.sub(r"y(?![aeiouáéíóú])", "i", p)
    return p


def _hiato(a, b):
    """¿Dos vocales contiguas dentro de palabra van en sílabas distintas?"""
    fa, fb = a in "aeoáéó", b in "aeoáéó"
    if a in "íúï" or b in "íúï":
        return not (a in "íú" and b in "iu") and not (a in "iu" and b in "íú")
    if fa and fb:
        return True
    return a == b


@lru_cache(maxsize=200_000)
def silabas(palabra):
    """-> (lista de sílabas, índice de la tónica)"""
    p = _nucleos(limpiar(palabra))
    p = re.sub(r"[^a-zñáéíóúïüç]", "", p)
    if not re.search(f"[{VOC}]", p):
        return ([p] if p else [], 0)
    # grupos: cada sílaba es una lista de vocales; la h intervocálica no impide diptongo (prohi-bir)
    vs = [m.start() for m in re.finditer(f"[{VOC}]", p)]
    grupos = [[vs[0]]]
    for i, j in zip(vs, vs[1:]):
        medio = p[i + 1:j]
        junta = medio == "" or (medio == "h" and p[i] in "aeoáéó" and p[j] in "iuíú")
        if junta and not _hiato(p[i], p[j]):
            grupos[-1].append(j)
        else:
            grupos.append([j])
    cortes = [0]
    for g, h in zip(grupos, grupos[1:]):
        cons = p[g[-1] + 1:h[0]]
        n = len(cons)
        if n == 0:
            c = h[0]
        elif n == 1:
            c = h[0] - 1
        else:
            dig = cons[-2:] in ("ch", "ll", "rr") or (cons[-1] in "lr" and cons[-2] in "bcdfgkpt" and cons[-2:] != "dl") \
                or cons[-2:] == "gw"
            c = h[0] - (2 if dig else 1)
        cortes.append(c)
    cortes.append(len(p))
    sils = [p[a:b] for a, b in zip(cortes, cortes[1:])]
    if len(sils) > 3 and p.endswith("mente"):       # fácilmente: el acento que cierra es el de -mente
        return sils, len(sils) - 2
    for i, s in enumerate(sils):
        if re.search("[áéíóú]", s):
            return sils, i
    if len(sils) == 1:
        return sils, 0
    # la y final (Uruguay, estoy) hace aguda; por eso se mira la palabra original
    llana = re.search(r"[aeiouïü][ns]?$", p) and not re.search(r"y$", limpiar(palabra))
    return sils, len(sils) - (2 if llana else 1)


def palabras(verso):
    return re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", verso.replace("’", "")))


ABIERTA = {"a": 3, "o": 2, "e": 2, "i": 1, "u": 1}


def _vocal_ini(s):
    s2 = s[1:] if s.startswith("h") else s
    if not s2 or s2[0] not in VOC:
        return None
    if re.match(r"(ie|ue|ié|ué|ua|uá)", s2) :      # hierba, hueso: arrancan con consonante
        return None
    return s2[0].translate(TILDE)


def _vocal_fin(s):
    return s[-1].translate(TILDE) if s and s[-1] in VOC else None


@lru_cache(maxsize=50_000)
def analizar(verso):
    """-> dict con {cuenta_metrica: costo}. Costo 0 = lectura natural."""
    toks = [(m.group(), m.end()) for m in re.finditer(r"[^\W\d_]+", unicodedata.normalize("NFC", verso))]
    if not toks:
        return {}
    unid, juntas = [], []            # sílabas y lo que hay entre una y la siguiente
    for k, (w, fin) in enumerate(toks):
        s, t = silabas(w)
        if not s:
            continue
        wl = limpiar(w)
        tonica = wl not in ATONAS or k == len(toks) - 1
        if unid:
            ant = toks[k - 1]
            pausa = bool(re.search(r"[.;:!?…—()]", verso[ant[1]:fin - len(w)]))
            juntas.append(("palabra", pausa))
        for i, x in enumerate(s):
            if i:
                juntas.append(("dentro", False))
            unid.append((x, tonica and i == t, w))
    # licencias
    ult = max((i for i, u in enumerate(unid) if u[1]), default=len(unid) - 1)
    # estados: fusionada (¿la sílaba actual ya venía pegada?), cuenta -> costo
    est = {(1, False): 0.0}
    for i, (tipo, pausa) in enumerate(juntas):
        a, b = unid[i], unid[i + 1]
        nuevo = {}

        def pon(n, f, c):
            if c < nuevo.get((n, f), 99):
                nuevo[(n, f)] = c
        vf, vi = _vocal_fin(a[0]), _vocal_ini(b[0])
        if tipo == "palabra" and len(a[2]) > 1 and a[2][-1] in "yY":   # hay un -> ha-yun: no hay sinalefa
            vf = None
        for (n, f), c in est.items():
            if tipo == "palabra" and vf and vi:
                # tres vocales pegadas: la del medio no puede ser más cerrada que las dos de afuera
                puede = True
                if f and re.fullmatch(r"h?[aeiouáéíóú]", a[0]):
                    va = _vocal_fin(unid[i - 1][0])
                    if va and ABIERTA[vf] < min(ABIERTA[va], ABIERTA[vi]) or (vf in "ou" and a[2].lower() in "ou"):
                        puede = False
                sep = 1.0
                if b[1]:
                    sep = 0.35 if i + 1 == ult else 0.7
                if pausa:
                    sep = min(sep, 0.6)
                if puede:
                    pon(n, True, c)
                    pon(n + 1, False, c + sep)
                else:
                    pon(n + 1, False, c)
            elif tipo == "dentro" and vf and b[0][0] in VOC + "h" and _vocal_ini(b[0]):
                pon(n + 1, False, c)
                acento = b[0][0] in "íú" or a[0][-1] in "íú"
                if i + 1 != ult + 1 or not acento:          # sinéresis
                    pon(n, True, c + (1.6 if acento else 0.8 if (a[1] or b[1]) else 0.6))
            else:
                pon(n + 1, False, c)
        # diéresis: su-a-ve, vi-o-le-ta
        m = re.search(r"[iu][aeoáéóiuíú]", b[0])
        if m and not re.search(r"[qg]u[ei]", b[0]):
            for (n, f), c in list(nuevo.items()):
                if c + 1.2 < nuevo.get((n + 1, False), 99):
                    nuevo[(n + 1, False)] = c + 1.2
        est = nuevo
    ajuste = {0: 1, 1: 0}.get(len(unid) - 1 - ult, -1)
    sal = {}
    for (n, f), c in est.items():
        sal[n + ajuste] = min(c, sal.get(n + ajuste, 99))
    return sal


def contar(verso):
    r = analizar(verso)
    return min(r, key=r.get) if r else 0


def costo(verso, metro):
    return analizar(verso).get(metro)


# ---------- rima ----------
def _fon(s):
    """Grafía -> fonética rioplatense (seseo, yeísmo, b=v)."""
    s = s.replace("ch", "C").replace("ll", "Y").replace("rr", "R").replace("h", "")
    s = re.sub(r"g(?=[eiéí])", "j", s)
    s = re.sub(r"c(?=[eiéí])", "s", s)
    s = s.replace("z", "s").replace("v", "b").replace("qu", "k").replace("q", "k").replace("c", "k")
    s = re.sub(r"y(?=[aeiouáéíóú])", "Y", s)
    return s.replace("x", "ks").replace("y", "i").replace("w", "u")


@lru_cache(maxsize=200_000)
def rima(palabra):
    """-> (consonante, asonante)"""
    p = limpiar(palabra)
    s, t = silabas(p)
    if not s:
        return "", ""
    # g/gu y c/qu ya resueltos en silabas(); g+e queda ambigua, así que se reconstruye desde el original
    orig = re.sub(r"[^a-zñáéíóúïüç]", "", p)
    orig = re.sub(r"gu(?=[eiéí])", "G", orig)
    orig = _fon(orig).replace("G", "g")
    n_voc = sum(len(re.findall(f"[{VOC}]", x)) for x in s[t + 1:])
    ton = s[t]
    vs = [m.start() for m in re.finditer(f"[{VOC}]", ton)]
    # núcleo de la tónica: tilde > vocal abierta > última cerrada
    nuc = next((i for i in vs if ton[i] in "áéíóú"), None)
    if nuc is None:
        nuc = next((i for i in vs if ton[i] in "aeo"), vs[-1] if vs else 0)
    n_voc += len([i for i in vs if i > nuc])
    pos = [m.start() for m in re.finditer(f"[{VOC}]", orig)]
    if not pos:
        return orig, ""
    cola = orig[pos[max(0, len(pos) - 1 - n_voc)]:].translate(TILDE)
    v_ton = ton[nuc].translate(TILDE) if vs else ""
    if t == len(s) - 1:
        aso = v_ton
    else:
        u = [c for c in s[-1] if c in VOC]
        ab = [c for c in u if c in "aeoáéó"]
        fin = (ab or u or [""])[-1].translate(TILDE)
        aso = v_ton + {"i": "e", "u": "o"}.get(fin, fin)
    return cola, aso


def ultima(verso):
    w = palabras(verso)
    return w[-1] if w else ""


def riman(a, b, tipo="consonante"):
    ra, rb = rima(ultima(a)), rima(ultima(b))
    return ra[0] == rb[0] if tipo == "consonante" else ra[1] == rb[1]


def esquema(versos, tipo="consonante"):
    """Letras del esquema detectado; '-' para versos sueltos."""
    k = [rima(ultima(v))[0 if tipo == "consonante" else 1] for v in versos]
    letras, sal = {}, []
    for x in k:
        if k.count(x) < 2:
            sal.append("-")
        else:
            sal.append(letras.setdefault(x, chr(65 + len(letras))))
    return "".join(sal)


if __name__ == "__main__":
    import sys
    vs = [v.strip() for v in sys.stdin if v.strip()]
    e, a = esquema(vs), esquema(vs, "asonante")
    for v, x, y in zip(vs, e, a):
        print(f"{contar(v):>3} {x} {y.lower()}  {v}")
