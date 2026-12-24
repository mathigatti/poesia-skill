"""Recita un poema con ElevenLabs respetando el verso: pausa al final de cada verso que cierra con puntuación,
sin cortes en las comas internas ni donde la frase sigue en el verso siguiente (encabalgamiento).

python3 recitar.py poema.txt salida.mp3 [--voz VOICE_ID|alias] [--modelo eleven_v4] [--verso 0.45] [--estrofa 0.95]

Key en $ELEVENLABS_API_KEY o ~/.config/elevenlabs_key. Necesita ffmpeg.
"""
import argparse, array, base64, json, os, re, subprocess, urllib.request
from pathlib import Path

HZ = 24000


def para_leer(verso):
    """Sin comas internas."""
    v = verso.strip()
    cuerpo, fin = re.match(r"(.*?)([.,;:!?…]*)$", v).groups()
    return re.sub(r"\s+", " ", cuerpo.replace(",", "")) + fin


def pedir(texto, voz, modelo):
    key = os.environ.get("ELEVENLABS_API_KEY") or Path("~/.config/elevenlabs_key").expanduser().read_text().strip()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps?output_format=pcm_{HZ}",
        data=json.dumps({"text": texto, "model_id": modelo, "language_code": "es",
                         "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=90))
    return array.array("h", base64.b64decode(d["audio_base64"])), d["alignment"]


def silencio(pcm, a, b, paso=240):
    """Tramo callado más largo entre los segundos a y b, en muestras."""
    pico = max(map(abs, pcm)) * 0.02
    mejor, ini = (0, 0), None
    i0, i1 = int(max(a, 0) * HZ), min(int(b * HZ), len(pcm))
    for i in range(i0, i1 + paso, paso):
        t = pcm[i:i + paso] if i < i1 else None
        if t and (sum(x * x for x in t) / len(t)) ** .5 < pico:
            ini = i if ini is None else ini
        elif ini is not None:
            if i - ini > mejor[1] - mejor[0]: mejor = (ini, min(i, i1))
            ini = None
    return mejor


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("poema"); ap.add_argument("salida")
ap.add_argument("--voz", default=os.environ.get("ELEVENLABS_VOICE", "rita"))
ap.add_argument("--modelo", default="eleven_v4")
ap.add_argument("--verso", type=float, default=0.45)
ap.add_argument("--estrofa", type=float, default=0.95)
a = ap.parse_args()
alias = Path("~/.claude/skills/tts/voces_eleven.json").expanduser()
voz = json.loads(alias.read_text()).get(a.voz, a.voz) if alias.exists() else a.voz

estrofas = [[para_leer(v) for v in e.split("\n") if v.strip()] for e in re.split(r"\n\s*\n", Path(a.poema).read_text().strip())]
# sin signo al final la frase sigue: se lee de corrido
texto = "\n\n".join(re.sub(r"(?<=\w)\n", " ", "\n".join(e)) for e in estrofas)
pcm, al = pedir(texto, voz, a.modelo)
C, I, F = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
assert "".join(C) == texto, "la alineación no coincide con el texto"

sal, pos = array.array("h"), 0
for m in re.finditer(r"[^\w\n]*\n+", texto):
    ult, sig = m.start() - 1, m.end()
    pausa = a.estrofa if "\n\n" in m.group() else a.verso
    x, y = silencio(pcm, I[ult], F[sig])
    if x == y: x = y = int(I[sig] * HZ)
    print(f"{x/HZ:6.2f}s  pausa original {(y-x)/HZ:.2f} -> {pausa:.2f}  {texto[:m.start()].split(chr(10))[-1]}")
    sal += pcm[pos:x] + array.array("h", bytes(2 * int(pausa * HZ)))
    pos = y
sal += pcm[pos:]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(HZ), "-ac", "1", "-i", "-", "-b:a", "96k", a.salida], input=sal.tobytes(), check=True)
print(a.salida, f"{len(sal)/HZ:.1f}s")
