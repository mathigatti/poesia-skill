"""Banco de rimas: palabras frecuentes que además aparecen en poemas. Uso: python -I ... <corpus> <es_50k> <salida>"""
import sys, glob, re, json, collections, importlib.util
spec = importlib.util.spec_from_file_location("metrica", __file__.rsplit("/", 2)[0] + "/metrica.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
base, frec, sal = sys.argv[1:4]
voc, fin = collections.Counter(), collections.Counter()
for f in glob.glob(base + "/disco/txt/**/*.txt", recursive=True):
    for l in open(f, errors="ignore"):
        w = re.findall(r"[^\W\d_]+", l)
        voc.update(x for x in w if x.islower())
        if 4 < len(w) < 13 and w[-1].islower(): fin[w[-1]] += 1
F = {}
for l in open(frec):
    w, n = l.split(); F[w] = int(n)
fam = collections.defaultdict(list)
for w, n in F.items():
    if fin[w] >= 3 and voc[w] >= 5 and len(w) > 2 and w not in m.ATONAS: fam[m.rima(w)[0]].append((fin[w] * n ** .5, w))
fam = {k: [w for _, w in sorted(v, reverse=True)[:40]] for k, v in fam.items() if len(v) >= 5}
json.dump(fam, open(sal, "w"), ensure_ascii=False)
print(len(fam), "familias", sum(map(len, fam.values())), "palabras")
for k in ("ada", "ento", "una", "ielo", "elo", "ar", "ia", "ombra"): print(k, fam.get(k, [])[:14])
