# Receta · Prompts de video (se generan a mano en Flow) · formato Alfred

**Esta skill no genera videos.** Los clips los genera la persona a mano en Flow. Claude le deja **los prompts listos
para copiar**, uno por clip, en el **paso 2 · Videos** del centro de control (agrupados, cada uno con su imagen y un
botón Copiar). **Los prompts nunca se pegan en el chat**: van en `prompts.json` y se pasa el link.

## Qué hace falta

- Las **imágenes aprobadas** (`aprobadas/`): cada clip arranca de una (su primer cuadro). Si no hay, primero el storyboard.
- El **guion** (la frase exacta de cada clip) y la **ficha** del paso 1 (qué es hablado, qué es b-roll, qué es VO).

## Reglas de todos los clips (no se discuten)

- **Una sola toma handheld fija** de principio a fin: leve tremor natural del pulso, sin cambios de ángulo, sin zooms,
  sin push-in/pull-back, sin cortes internos.
- **Cuerpo expresivo blindado**: cabeza que se inclina, cejas que marcan, hombros y manos que acompañan, parpadeo.
  Nunca cuerpo congelado moviendo solo la boca.
- **Mirada a cámara ~30%** del tiempo (el resto, abajo o al costado con sentido: pensando, recordando). En confesión o
  experto a cámara puede subir a 60-70%.
- **El diálogo es el del guion palabra por palabra** (Regla Nº 1): ni una palabra agregada, sacada o cambiada. En el
  AUDIO LOCK va siempre «Dice SOLO este texto, palabra por palabra, sin agregar ni sacar nada».
- **La voz va en lenguaje natural, al principio del prompt** (reporte del 12-12, G22): el AUDIO en bloque técnico LOCK
  da voz de locutora, robótica y lenta. Se describe **cómo habla**: «como una persona real contándole algo a un amigo,
  NO leyendo; arranca a hablar YA en el primer cuadro; ritmo rápido de TikTok, sin pausas largas; entonación que sube
  y baja». Y en el NEGATIVE: «NO hablar lento, NO pausas largas, NO voz robótica».
- **Duración según las palabras: segundos ≈ palabras ÷ 3,3 + 1,2** (mínimo 3, máximo 10; redondear para arriba).
  Si el clip dura más de lo que lleva decir la frase, Omni la estira con pausas. 17 palabras → 7 s, no 10.
- **La FICHA DE VOZ FIJA, copiada palabra por palabra en TODOS los clips de esa persona** (reporte G22 del 12-12):
  cada clip es una generación nueva y Omni inventa la voz de cero. Con una descripción corta («madrileña de 42 años,
  cálida») solo 2 de 6 clips sonaron como la misma mujer; con la ficha larga, todos. La ficha se escribe **una vez** en
  `ficha.md` (paso 1) y se pega idéntica, sin resumirla ni cambiarle una coma. Lleva:
  1. **un nombre para la voz** («LA VOZ DE CARMEN») y la frase «es SIEMPRE esta misma voz, idéntica en todos los clips
     del video, como si fuera la misma grabación»;
  2. mujer/hombre, edad, de dónde es;
  3. **registro** (medio-grave, medio, agudo), **timbre y textura** (cálido, redondo, algo de aire, ronquera leve…);
  4. **la fonética del acento**, concreta (ver abajo);
  5. **velocidad** («rápida y constante, unas 3 palabras por segundo»), **volumen** («medio, nunca grita ni susurra»);
  6. **actitud** («segura, cercana, sonríe un poco al hablar») y «entonación que sube y baja, nada de locutora ni de lectura»;
  7. **el sonido**: «micrófono de iPhone a un metro, con la reverberación suave de [la habitación]; nada seco de estudio».
  Y en el NEGATIVE de cada clip: «NO cambiar de voz; NO voz aguda ni chillona; NO voz de otra mujer/otro hombre».
  Ejemplo aprobado por Jeis (MenLab G22, España):
  > FICHA DE VOZ FIJA — «LA VOZ DE CARMEN» (es SIEMPRE esta misma voz, idéntica en todos los clips del video, como si fuera la misma grabación): mujer madrileña de 42 años, nacida y criada en Madrid. Registro MEDIO-GRAVE (más grave que aguda), timbre cálido, redondo y algo terroso, con un poquito de aire y una ronquera muy leve al final de las frases. Acento castizo de Madrid: la «s» bien marcada y sibilante, la «z» y la «c» de España (theta), la «j» fuerte, la «d» final casi muda («verdá», «Madrí»). Tuteo, nunca voseo. Velocidad rápida y constante, unas 3 palabras por segundo, como una madrileña que cuenta algo con confianza; volumen medio, nunca grita ni susurra. Actitud: segura, cercana y con un punto de ironía cómplice, sonríe un poco al hablar. Entonación que sube y baja de forma natural, nada de locutora ni de lectura. Sonido: micrófono de iPhone a un metro, con la reverberación suave de una habitación con madera; nada seco de estudio.
- **Primero 2 clips de prueba con la ficha**; si la persona dice que suenan a la misma voz, recién ahí el resto.
  Nadie puede medir automáticamente si «cambió la voz» (la altura da igual en todos): lo tiene que escuchar una persona.
- **Acento según el mercado del cliente** (está en la ficha), idéntico en todos los clips de esa persona:
  - **Argentina:** «argentina porteña de Buenos Aires, acento rioplatense marcado: la "ll" y la "y" como "sh", la "s" final aspirada, voseo ("vos tenés", "mirá"), entonación cantada que sube al final». Nunca neutro, mexicano, colombiano ni de España.
  - **España:** «madrileña, acento castizo de Madrid: la "s" marcada y sibilante, la "z" y la "c" de España (theta), la "j" fuerte, la "d" final casi muda; tuteo, nunca voseo» («norte de España» no convenció). Nunca latino.
  - Otro país: preguntarle al editor cómo describirlo antes de armar los prompts.
  Siempre segura, nunca sumisa.
  El texto es el **exacto** del guion. Si la persona habla, su voz va dentro del clip.
- **Si va voz en off aparte (ElevenLabs): prompt MUDO**, boca cerrada (reforzado en POSE, AUDIO y NEGATIVE), solo foley.
- **Cero texto, cero subtítulos, cero música, cero sonido de brillo/sparkle**: siempre en NEGATIVE.
- **Comprimir**: líneas seguidas con la misma persona y lugar que suman 10 s o menos van en UN clip, con el diálogo en una sola cita.
- Hablado: Omni, 8-10 s. Sin voz: Veo 3.1 Lite, 6 s. (Si Jeis indicó otro para ese trabajo, manda lo de Jeis.)
- Nunca nombrar en positivo el trípode, el celular o el soporte: solo «NO se ve».

## Plantillas (van en `"text"` de cada tarjeta, tal cual)

### ESCENA (habla a cámara, lip-sync)

```
ESCENA N

Video vertical 9:16, X segundos (palabras ÷ 3,3 + 1,2), selfie real de iPhone UGC casero. Habla como una persona real contándole algo a un amigo, NO leyendo: arranca a hablar YA en el primer cuadro, ritmo rápido de TikTok sin pausas largas. Dice SOLO este texto, palabra por palabra, sin agregar ni sacar nada: "[TEXTO EXACTO DEL GUION]"

[FICHA DE VOZ FIJA de ficha.md, pegada entera e idéntica en todos los clips]

STYLE LOCK: mantener 10000% el look de la imagen adjunta (primer cuadro).
MUJER/HOMBRE LOCK + OUTFIT LOCK + SET LOCK: la misma persona, ropa y lugar de la imagen adjunta.
PRODUCT LOCK: [si sale: el mismo producto de la imagen, etiqueta intacta, visible todo el clip].
POSE LOCK — CUERPO EXPRESIVO BLINDADO: [gestos]. NOT a static frozen body, NOT only the mouth and eyes moving.
MOVIMIENTO LOCK — UNA SOLA TOMA HANDHELD FIJA: una sola toma de principio a fin, leve tremor natural del pulso, sin zooms, sin cambios de ángulo, sin cortes.
FRAMING LOCK: [plano], vertical 9:16, leve ladeo natural mantenido. El teléfono NO se ve.
LUZ Y CALIDAD LOCK: la misma luz de la imagen, grano real de iPhone, colores naturales sin grading.
AUDIO: solo su voz (lip-sync) y el ambiente suave del lugar; énfasis natural en [palabras clave].
NEGATIVE: NO cambiar de voz; NO voz aguda ni chillona; NO voz de otra mujer/otro hombre; NO hablar lento; NO pausas largas; NO voz robótica ni de locutora; NO música; NO sparkle; NO estudio; NO filtro; NO otra persona; NO cuerpo congelado; NO multitoma; NO zooms; NO cortes; NO [acentos que no van]; NO texto; NO subtítulos; NO marca de agua.
```

### B-ROLL (sin diálogo, sin cara)

```
B-ROLL N

Video hiperrealista vertical 9:16, X segundos, captura real de iPhone UGC [POV cenital / macro] casero, sin diálogo, solo foley.

STYLE LOCK: captura casera honesta e imperfecta, el look de la imagen adjunta.
MANO LOCK: la misma mano de la imagen (mismo anillo/reloj/manga). Sin cara.
PRODUCT LOCK — 10000% EXACTO A LA IMAGEN: [producto], etiqueta intacta, una sola unidad, tamaño real.
POSE LOCK: [acción].
MOVIMIENTO LOCK — HANDHELD CON TREMOR: cámara en mano con micro-temblor constante del pulso, [movimiento suave].
AUDIO LOCK — SOLO FOLEY: sin voz; solo [sonidos de la acción].
NEGATIVE: NO diálogo; NO voz; NO música; NO sparkle; NO cámara estática; NO packshot de estudio; NO fondo negro; NO texto.
```

### PIXAR / 3D

Igual que ESCENA o B-ROLL con STYLE LOCK «animación 3D estilo Pixar, subsurface scattering, iluminación global»,
handheld con tremor aunque sea animado, planos distintos entre clips, NEGATIVE contra 2D/anime/cartoon plano.
**Con narrador en off: BOCA CERRADA** en todos los personajes.

### CTA (siempre al final; el texto, solo el del guion: si no hay, se pregunta o va sin voz)

Producto **centrado** en el cuadro, el **mismo set** del video, push-in sutil lento. **Sin texto en pantalla**: los
claims, la web y el botón van como placas en la edición. Diseño distinto en cada video.

## La tarjeta de VOZ (ElevenLabs)

Si hay voz en off, sumar un grupo `VO` con una tarjeta: el **guion completo en un solo párrafo** copiable, la voz
(mujer/hombre, edad, acento del mercado) y los segundos de cada clip.

## Cómo se arma `prompts.json` (en la carpeta del trabajo)

```json
{"titulo": "<Marca> <G#> · prompts de los clips",
 "nota": "Flow a mano: subí la imagen como primer cuadro, pegá el prompt y elegí el modelo que dice cada uno.",
 "grupos": [
  {"nombre": "Hooks", "nota": "hablados · Omni", "prompts": [
    {"id": "H1", "titulo": "ESCENA 1 · Hook 1 «…» · 8 s · Omni", "imagen": "aprobadas/P1A_1.jpg", "modelo": "Omni", "duracion": 8, "text": "ESCENA 1\n\n…"}]},
  {"nombre": "B-roll", "nota": "sin voz · Veo 3.1 Lite", "prompts": []},
  {"nombre": "CTA", "prompts": []},
  {"nombre": "VO", "prompts": []}
 ]}
```

- `id` corto y sin repetir; el `titulo` dice qué es, los segundos y el modelo.
- Entregar: `"$PY" "$H/tablero.py" "<trabajo>"` (si dice ARREGLAR, arreglar y repetir) y pasar el link con `&vista=prompts`:
  `[Abrir los prompts para copiar](http://localhost:8794/?t=<clave>&vista=prompts)`.

## Si un clip sale mal

1. Si no dijo **qué** salió mal, preguntarlo en una línea. No adivinar.
2. Si falló en algo que el prompt ya pedía bien (mano rara, cara deformada): generarlo una vez más igual.
3. Corregir **solo ese prompt** (mismo `id`), con `"nota": "Ahora: …"`. La pestaña lo marca «Corregido · copialo de nuevo».
4. Si el mismo error aparece en varios, se corrigen todos y se anota la regla en `local/REGLAS.md`.

## Lo que aprendimos (24-11)

- **Flow frena un clip con `UNSAFE_GENERATION`** aunque el texto sea inocente (G22: «Cuídate, no solo por ti, sino
  también por tu familia. Comenta MENLAB si quieres el enlace.»). Se parte en **dos clips con las mismas palabras**
  («Cuídate… familia.» y «Comenta MENLAB…»), sin cambiar ninguna.
- **Pausas en una coma** (0,6 a 1,2 s) pasan a veces: no se regenera, se recorta en la edición.

- El filtro de video de Flow mira la imagen de arranque: en planos de cuerpo, cuadro inicial con contexto y la persona
  vestida, nunca primeros planos de piel. Palabras neutras: «demostración estética casera», «natural y no sensual».

## Revisar antes de entregar

Cada clip contra su plano de la referencia (función y duración) · diálogo exacto · una sola toma · la MISMA ficha de voz pegada entera en cada clip hablado · segundos según las palabras
· NEGATIVE completo · CTA incluido · tarjeta VO si corresponde.
