---
name: poesia
description: Escribir poemas en español con métrica y rima exactas (soneto, décima, lira, romance, pareados, cuarteta, redondilla, seguidilla), o medir sílabas y rimas de un poema existente. Usar cuando pidan un poema, versos, una copla o letra con forma fija en español, contar sílabas métricas o revisar rimas.
---

# Poesía en español

No cuentes sílabas razonando: es lento, caro y sale mal. Escribí de oído y dejá que el script mida.

1. Elegí la forma. Si no la piden: pareados o cuartetas, que son octosílabos con rima fácil de oír. Décima o soneto solo si los piden o el tono lo justifica.
2. Escribí el borrador de una, con imágenes concretas, sintaxis natural y sin ripios. Que cada verso cierre una idea: no separes el verbo de su objeto ("escribía / versos"). Medilo (`S` es la carpeta de esta skill):
   ```bash
   python3 $S/poema.py --revisar soneto <<'FIN'
   ...versos...
   FIN
   ```
3. Si no dice `OK`, reescribí solo los versos marcados, cuidando que sigan la frase de los vecinos, y volvé a medir. Las rimas sugeridas son opcionales.
4. Antes de entregar, releé el sentido: el script no lo ve.

| Forma | Sílabas | Rima |
|---|---|---|
| pareados | 8 (8 versos) | aabbccdd consonante |
| redondilla | 8 | abba consonante |
| cuarteta | 8 | abab consonante |
| seguidilla | 7-5-7-5 | -a-a asonante |
| romance | 8 (8 versos) | -a-a-a-a asonante |
| lira | 7-11-7-7-11 | ababb consonante |
| decima | 8 | abbaaccddc consonante |
| soneto | 11 | abba abba cdc dcd consonante |

- Poemas de varias cuartetas o redondillas: revisá cada estrofa por separado.
- Medir un poema libre o de otra forma: `python3 $S/metrica.py < poema.txt` (sílabas, rima consonante, rima asonante, verso).
- Generar muchos poemas desde la terminal: `python3 $S/poema.py soneto "tema" [-m sonnet] [-v]`. Hace llamadas aparte con `claude -p`.
- Recitarlo: `python3 $S/recitar.py poema.txt salida.mp3 [--voz VOICE_ID]` (ElevenLabs, gasta créditos). Pausa en los finales de verso con puntuación, no en las comas internas ni en los encabalgamientos; no le pases el poema crudo a un TTS común.
- Si piden el mejor poema posible o calidad por sobre velocidad: `python3 $S/poema.py soneto "tema" --mejor` (30 a 50 s, unos US$0,30 con Opus). Más borradores con `-n 10`.
- La rima usa pronunciación rioplatense (seseo y yeísmo).
