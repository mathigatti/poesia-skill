# poesia-skill

Genera poemas en español con métrica y rima verificadas por código.

    python3 poema.py soneto "una heladera vieja durante un apagón" -v
    python3 poema.py decima "un pulpo" -m sonnet
    python3 poema.py soneto "un volcán en la frontera" --mejor   # el mejor poema posible, sin apuro
    python3 metrica.py < poema.txt        # sílabas, rima consonante y asonante por verso

    python3 poema.py --revisar soneto < poema.txt   # solo mide, sin LLM
    python3 recitar.py poema.txt poema.mp3          # audio con ElevenLabs, pausando por verso

Como skill de Claude Code: `git clone https://github.com/mathigatti/poesia-skill ~/.claude/skills/poesia`

Requiere Python 3 (sin dependencias) y, para generar desde la terminal, la CLI `claude`.

## Ejemplo
Un poema sobre este proyecto, en cuartetas: [texto](ejemplo/poema.txt) y 🔊 [audio (mp3)](ejemplo/poema.mp3).

> Tengo una máquina loca<br>
> que hace versos sin contar;<br>
> canta con toda la boca<br>
> y renguea al caminar.

## Formas

Cuarteta, redondilla, seguidilla, romance, lira, decima, soneto (se agregan en `FORMAS`).

## Cómo funciona
1. El LLM escribe el borrador sin razonar, con un poema clásico de molde.
2. `metrica.py` mide y busca rimas (~10.000 versos/s, gratis).
3. Si algo falla, el LLM reescribe solo esos versos (2 alternativas, con sugerencias de `data/rimas.json`). Hasta 2 vueltas.

### Modo `--mejor`
Escribe 6 borradores con enfoques distintos (`-n` para cambiarlo), un jurado del mismo modelo elige dos y los critica, se reescriben, y una votación final decide. Todo pasa por el mismo verificador.

| | Normal | `--mejor` |
|---|---|---|
| Tiempo | 3 a 9 s | 30 a 50 s |
| Costo (Opus, precio de lista) | ~US$0,015 | US$0,17 a 0,39 |

En 8 temas, comparando a ciegas y en los dos órdenes, Opus prefirió `--mejor` 16 de 16 veces y Sonnet 14 de 16 (`tests/comparar_mejor.py`). Son jueces automáticos, no personas.

`-m fable` usa Claude Fable 5.2, que requiere créditos de uso; no está probado.

`llm.py` usa `claude -p` sin herramientas.

## Tests
`data/gold.jsonl` no está en el repo por la licencia de los corpus. Para armarlo: clonar los dos corpus de bncolorado en una carpeta, bajar ahí los libros 14765 y 15066 de Gutenberg como `g14765.txt` y `g15066.txt`, y correr `python3 -I tests/preparar_gold.py <carpeta> data/gold.jsonl`.

- `tests/basicos.py`: casos sueltos. `tests/bench_metrica.py -e`: contra `data/gold.jsonl`, mostrando errores.
- `tests/validar.py`, `reparaciones.py`, `borradores.py`, `jueces.py`, `comparar_mejor.py`: llaman al LLM (cuestan).
- `preparar_gold.py`, `preparar_banco.py`: regeneran `data/` desde los corpus.

## Datos
CorpusSonetosSigloDeOro y CorpusGeneralPoesiaLirica (bncolorado; la anotación del de sonetos es CC BY-NC), DISCO (pruizf), Martín Fierro (Gutenberg), FrequencyWords (hermitdave).

## Licencia
- **Código, documentación y poema de ejemplo:** [MIT](LICENSE).
- **`data/rimas.json`:** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Es una lista derivada (palabras filtradas y agrupadas por rima) de [FrequencyWords](https://github.com/hermitdave/FrequencyWords) de Hermit Dave (CC BY-SA 4.0) y de [DISCO](https://github.com/pruizf/disco) de Ruiz Fabo, Bermúdez Sabel, Martínez Cantón y Calvo Tello (CC BY 4.0).
- **`ejemplo/poema.mp3`:** voz generada con ElevenLabs, sujeta a sus términos de uso. No está cubierto por la MIT.
- Los corpus usados en los tests no se distribuyen acá y tienen sus propias licencias.
