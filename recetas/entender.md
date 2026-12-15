# Receta · Paso 1: entender el pedido (OBLIGATORIO antes de generar nada)

Lo que más baja la calidad no es el prompt: es arrancar sin entender qué pide el guion y qué tiene la referencia.
Este paso se hace **siempre**, sin que la persona lo pida, apenas llega un guion o una referencia (método de Alfred,
el editor con mejor calidad del equipo).

## 1 · Juntar todo, de una sola vez

Buscar primero en la carpeta del cliente; pedir solo lo que no aparece, todo en un mensaje:

- **El guion completo**: hooks, cuerpo, CTA y sobre todo las notas para el editor y las acotaciones entre paréntesis.
- **La referencia** (video). Si es un link, bajarla (Drive: `drive.usercontent.google.com/download?id=<id>&export=download&confirm=t`);
  si no se puede, que la persona la baje.
- **Foto real del producto.** Sin ella NO se arma nada con producto.
- **Foto de la creadora / personaje** si ya existe (POLA MADRE aprobada). Si es nuevo y no hay foto: se crea la POLA
  MADRE primero (ver `plantillas.md`) y se espera la aprobación.

## 2 · Analizar la referencia de inmediato

```bash
"$PY" "$H/analizar_ref.py" "<ref.mp4>" "<trabajo>"
```

Mirar `_tira.jpg`, los cuadros de `frames/` y la tira de movimiento de cada plano (`frames/planoN_mov.jpg`, 4
cuadros de punta a punta), **fase por fase**. Por cada plano: qué se ve, cómo está grabado (selfie,
POV, apoyado, macro, 3D, pizarra), qué dice, qué texto hay, cuánto dura y para qué sirve (gancho, problema, prueba,
producto, oferta).

## 3 · La ficha (se escribe en `ficha.md` del trabajo y se le muestra a la persona)

```markdown
# <Marca> <G#> · <título del guion>
**Formato:** UGC a cámara / pizarra / 3D / podcast / POV / mixto
**Persona:** quién habla (edad, mujer/hombre, estilo) · creadora existente o nueva
**Mercado y acento:** país del cliente → acento de la voz (Argentina: porteño · España: madrileño castizo · otro: preguntar)
**Ficha de voz fija:** el párrafo largo de la voz de la creadora (nombre de la voz, edad, registro, timbre, fonética
  del acento, velocidad, volumen, actitud y sonido de la sala; ver `prompts-video.md`). Se escribe una vez y va
  idéntica en todos los clips. Si la creadora ya tiene una ficha de voz de otro trabajo, se reusa tal cual.
**Producto:** cuál, foto: <archivo> · dónde tiene que aparecer
**De la referencia se copia:** estructura (qué promete en los primeros 3 s, orden, dónde la prueba y el precio),
  tipo de planos, ritmo · **NO se copia:** su marca, su persona, su producto
**Hooks:** H1 «…» · H2 «…» · H3 «…» (y qué cambia en el cuerpo si se usa cada uno)
**Planos del storyboard:** tabla nº · qué se ve · cómo se graba · texto del guion · duración · plano de la referencia
  y CALCAR / ADAPTAR / REEMPLAZAR con el porqué · movimiento (de `frames/planoN_mov.jpg`). La referencia es la base:
  adaptación fiel, ver `adaptacion-fiel.md`
**Cuidado (compliance):** lo que no se promete (curar enfermedades), antes/después, marcas de terceros
**Coherencia persona ↔ producto:** cómo se tiene que ver el que habla para que encarne el resultado del producto
(ver `adaptacion-fiel.md`). Si el guion describe un cuerpo que lo contradice («110 kilos, panza cervecera» para un
producto que baja la panza), **se marca acá y se le pregunta a la persona antes de generar**, con opciones: a) persona
en forma y la persona decide si cambia el texto (Claude nunca lo cambia solo, Regla Nº 1); b) punto medio: grandote,
con algo de panza, pero sano y con energía; c) un «antes» y un «después», si el formato lo permite
**Choques:** si la referencia hace A y el guion pide B, **manda el guion** (y se dice)
```

La persona confirma la ficha («dale» o corrige). **Recién ahí** se pasa al paso 2 (imágenes). Corregir la ficha es
gratis; corregir 30 imágenes no.

**El texto del guion va en la ficha copiado palabra por palabra** (Regla Nº 1 de REGLAS.md). Si una línea parece un
error o no se puede prometer, se marca en «Cuidado» y se le pregunta al editor: no se cambia por cuenta propia.

## 4 · Comprimir antes de generar

- Si 2 o más líneas seguidas comparten persona y lugar y suman 10 s o menos, van en **un solo plano** (y después en un
  solo clip de video).
- Cada plano del storyboard cambia algo de verdad (lugar, distancia, forma de grabarse o acción): nunca la misma foto repetida.
- El **CTA final** se incluye siempre como plano (producto centrado, mismo set), aunque el guion no lo detalle. Si el
  guion no trae texto de CTA, **no se inventa**: se le pregunta al editor qué dice o va sin voz.
