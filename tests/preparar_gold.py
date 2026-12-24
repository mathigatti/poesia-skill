"""Corpus clonados -> data/gold.jsonl. Uso: python -I preparar_gold.py <carpeta de corpus> <salida>"""
import glob, json, re, sys, html
base, sal = sys.argv[1:3]
out = open(sal, "w")
def pon(**k): out.write(json.dumps(k, ensure_ascii=False) + "\n")
for f in sorted(glob.glob(base + "/CorpusSonetosSigloDeOro/**/*.xml", recursive=True)):
    t = open(f, errors="ignore").read()
    if "manually checked" not in t: continue
    v = [(html.unescape(x).strip(), len(m)) for m, x in re.findall(r'<l [^>]*met="([^"]+)"[^>]*>([^<]+)', t)]
    pon(fuente="sonetos", id=f.split("/")[-2] + "/" + f.split("/")[-1], forma="soneto", versos=[a for a, _ in v], silabas=[b for _, b in v])
for f in sorted(glob.glob(base + "/CorpusGeneral*/**/*.xml", recursive=True)):
    t = open(f, errors="ignore").read()
    if "revisados manualmente" not in t: continue
    for ty, cuerpo in re.findall(r"<lg([^>]*)>(.*?)</lg>", t, re.S):
        v = re.findall(r'<l [^>]*met="([^"]+)"[^>]*>\s*<!--(.*?)-->', cuerpo, re.S)
        ty = re.search(r'type="([^"]*)', ty)
        if v: pon(fuente="general", id=f.split("/")[-2] + "/" + f.split("/")[-1], forma=ty.group(1) if ty else "", versos=[b.strip() for _, b in v], silabas=[a.count("|") for a, _ in v])
for n in ("14765", "15066"):
    t = open(f"{base}/g{n}.txt", encoding="utf-8-sig").read().replace("\r", "")
    t = t.split("*** START")[1].split("*** END")[0]
    for e in re.split(r"\n\s*\n", t):
        v = [re.sub(r"^\s*\d+\s+|\s+\d+$|_", "", x).strip() for x in e.strip().split("\n")]
        v = [x for x in v if x and not re.fullmatch(r"\d+", x)]
        if len(v) == 6 and all(8 < len(x) < 50 for x in v):
            pon(fuente="fierro", id="fierro" + n, forma="sextina hernandiana", versos=v, silabas=[8] * 6)
