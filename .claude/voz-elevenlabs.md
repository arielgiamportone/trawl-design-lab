# Voz de Ariel en ElevenLabs: cómo generar narraciones

Instrucción permanente para cualquier proyecto o sesión. Guardala en la memoria del proyecto (o en su `CLAUDE.md`)
y aplicala cada vez que haya que generar una narración, un vídeo o un audio con la voz de Ariel Luján Giamportone.
Ariel aprobó esta configuración el 24/12/2026, después de comparar tres variantes. No la cambies salvo que él lo pida.

## Configuración

| Ajuste | Valor |
|---|---|
| Servicio | ElevenLabs, texto a voz |
| Voz | «ArielG», clon instantáneo de Ariel · `voice_id`: `DllydG30ovOvJTxuT2si` |
| Modelo | `eleven_v4` |
| Idioma | `language_code`: `es` |
| Estabilidad | `stability`: 0,7 |
| Similitud | `similarity`: 0,85 |
| Tomas | una por bloque (`generations_count`: 1) |

Con el conector de ElevenLabs (`creative_generate_speech`) los parámetros van así:

```json
{
  "model_id": "eleven_v4",
  "voice_id": "DllydG30ovOvJTxuT2si",
  "generations_count": 1,
  "model_parameters": {
    "language_code": "es",
    "voice_settings": { "stability": 0.7, "similarity": 0.85 }
  }
}
```

Si la voz no aparece con ese `voice_id`, buscala por nombre («ArielG») entre las voces propias del espacio de trabajo
antes de elegir otra. No la reemplaces por una voz de catálogo sin avisarle a Ariel.

## Cómo escribir el texto

1. **Bloques largos, nunca oraciones sueltas.** Un guion de tres o cuatro minutos va en tres o cuatro generaciones,
   cada una con varios párrafos separados por una línea en blanco. Generar cada oración por separado deja los finales
   con tono de pregunta: fue el defecto de la primera versión.
2. **Escritura normal.** Cifras en dígitos («835.000 toneladas», «85 %», «2027») y siglas tal cual («PDF», «CONIPE»,
   «INIDEP», «CFP», «UTN»). Nada de grafías fonéticas («pedeefe», «uteene», «Ceefepé»).
3. **Puntuación para el ritmo.** Comas y puntos marcan las pausas; punto y coma para enumeraciones largas.
4. **Sin etiquetas de audio** entre corchetes (`[excited]`, `[pause]`, etc.): la narración es neutra e informativa.
5. **Castellano rioplatense neutro**, en tono afirmativo.

## Qué no usar

- `eleven_multilingual_v2` con ajustes por defecto y un tramo por oración. Ariel lo descartó: dicción poco fluida y
  finales de oración ascendentes.
- `eleven_v3`: se probó y Ariel prefirió `eleven_v4`.

## Subtítulos y sincronización

Cada generación devuelve la lista `words`, con el inicio (`start`) y el fin (`end`) de cada palabra en segundos.
Usá esos tiempos para los subtítulos y para los cambios de imagen; no los estimes por el largo del texto. Las palabras
de `words` coinciden una a una con el texto enviado separado por espacios, así que se puede comprobar antes de montar.
Subtítulos de una o dos líneas, hasta 42 caracteres por línea, cortados en puntos y comas.

## Antes de entregar

- **Claude no puede escuchar el audio.** Decile siempre a Ariel que lo escuche entero antes de publicarlo o
  compartirlo, y señalá las siglas o nombres propios nuevos que conviene revisar.
- **Costo:** del orden de medio crédito de ElevenLabs por carácter (un guion de 3 min 50 s costó unos 1.560 créditos).
  No repitas una generación para «reintentar»: cada llamada se cobra de nuevo.
- **Si una palabra sale mal pronunciada,** corregí solo esa palabra (en `eleven_v4`, con su transcripción en AFI entre
  barras) y regenerá el bloque que la contiene, no todo el guion.
- **Dejá anotado** en el proyecto qué flujo de ElevenLabs contiene la narración, para poder volver a ella.

## Referencia

Primer uso: vídeo «Portal de datos pesqueros · idea para el CONIPE 2027» (3 min 49 s). Narración en el flujo de
ElevenLabs «Vídeo portal · CONIPE 2027 · narración».
