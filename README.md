# poesia-skill

Genera poemas en español con métrica y rima verificadas por código.

    python3 poema.py soneto "una heladera vieja durante un apagón" -v
    python3 poema.py decima "un pulpo" -m sonnet
    python3 metrica.py < poema.txt        # sílabas, rima consonante y asonante por verso

    python3 poema.py --revisar soneto < poema.txt   # solo mide, sin LLM
    python3 recitar.py poema.txt poema.mp3          # audio con ElevenLabs, pausando por verso

Como skill de Claude Code: `git clone git@github.com:mathigatti/poesia-skill.git ~/.claude/skills/poesia`

Requiere Python 3 (sin dependencias) y, para generar desde la terminal, la CLI `claude`.

En `ejemplo/` hay un poema en cuartetas sobre este proyecto, con audio.

Formas: cuarteta, redondilla, seguidilla, romance, lira, decima, soneto (se agregan en `FORMAS`).

## Cómo funciona
1. El LLM escribe el borrador sin razonar, con un poema clásico de molde.
2. `metrica.py` mide y busca rimas (~10.000 versos/s, gratis).
3. Si algo falla, el LLM reescribe solo esos versos (2 alternativas, con sugerencias de `data/rimas.json`). Hasta 2 vueltas.

`llm.py` usa `claude -p` sin herramientas.

## Tests
`data/gold.jsonl` no está en el repo por la licencia de los corpus. Para armarlo: clonar los dos corpus de bncolorado en una carpeta, bajar ahí los libros 14765 y 15066 de Gutenberg como `g14765.txt` y `g15066.txt`, y correr `python3 -I tests/preparar_gold.py <carpeta> data/gold.jsonl`.

- `tests/basicos.py`: casos sueltos. `tests/bench_metrica.py -e`: contra `data/gold.jsonl`, mostrando errores.
- `tests/validar.py`, `reparaciones.py`, `borradores.py`, `jueces.py`: llaman al LLM (cuestan).
- `preparar_gold.py`, `preparar_banco.py`: regeneran `data/` desde los corpus.

## Datos
CorpusSonetosSigloDeOro y CorpusGeneralPoesiaLirica (bncolorado; la anotación del de sonetos es CC BY-NC), DISCO (pruizf), Martín Fierro (Gutenberg), FrequencyWords (hermitdave).
