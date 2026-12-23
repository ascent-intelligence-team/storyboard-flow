# Receta · Paso 1: entender el pedido (OBLIGATORIO antes de generar nada)

Lo que más baja la calidad no es el prompt: es arrancar sin entender qué pide el guion y qué tiene la referencia.
Este paso se hace **siempre**, sin que la persona lo pida, apenas llega un guion o una referencia (método de Alfred,
el editor con mejor calidad del equipo).

## 1 · Juntar todo, de una sola vez

Buscar primero en la carpeta del cliente; pedir solo lo que no aparece, todo en un mensaje:

- **El guion completo**: hooks, cuerpo, CTA y sobre todo las notas para el editor y las acotaciones entre paréntesis.
- **La referencia** (video). Si es un link, bajarla (Drive: `drive.usercontent.google.com/download?id=<id>&export=download&confirm=t`);
  si no se puede, que la persona la baje.
- **Foto real del producto.** Sin ella NO se arma nada con producto. Tiene que ser una foto de verdad, no el render
  de la web: si solo hay render, se busca material filmado del cliente y, si no hay, **se hace la foto base** del
  producto antes del storyboard (`producto.md`). No se frena el trabajo esperando una foto.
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
**Marca:** <marca> · reglas en `marcas/<marca>.md` (leerlas ahora; van dentro de cada prompt)
**Formato:** UGC a cámara / pizarra / 3D / podcast / POV / mixto · y qué quiere decir para los clips (ver §6)
**Persona:** quién habla (edad, mujer/hombre, estilo) · creadora existente o nueva
**Mercado y acento:** país del cliente → acento de la voz (Argentina: porteño · España: madrileño castizo · otro: preguntar)
**Ficha de voz fija:** el párrafo largo de la voz de la creadora (nombre de la voz, edad, registro, timbre, fonética
  del acento, velocidad, volumen, actitud y sonido de la sala; ver `prompts-video.md`). Se escribe una vez y va
  idéntica en todos los clips. Si la creadora ya tiene una ficha de voz de otro trabajo, se reusa tal cual.
**Producto:** cuál, foto: <archivo> · **¿es una foto de verdad o un render?** · dónde tiene que aparecer · **mirar la
  web del producto** antes: qué es la oferta de verdad (si el 2x1 es UN frasco, se muestra uno), el precio y **cada
  número del guion** (ingredientes, días de garantía, cuotas). Si la web y el guion no coinciden, se le pregunta a la
  persona cuál va; no se elige solo · **la medida real** del producto (de la web), para escribirla en los prompts
**Otros envases en cuadro:** cada lata, paquete o frasco que no es del cliente, con su marca inventada (`producto.md`)
**Encima del video:** todo lo que la referencia pone encima (pop-ups con foto, íconos, comparaciones, carteles) y,
  para cada uno, si necesita una imagen o un clip propio. Un cuadrito con foto no se resuelve con un cartel de texto
**De la referencia se copia:** estructura (qué promete en los primeros 3 s, orden, dónde la prueba y el precio),
  tipo de planos, ritmo (con voz en off: «un plano cada X s», ver §5) · **NO se copia:** su marca, su persona, su producto
**Hooks:** H1 «…» · H2 «…» · H3 «…» (y qué cambia en el cuerpo si se usa cada uno)
**Planos del storyboard:** tabla nº · qué se ve · **cuántos objetos hay** (2 frascos, 1 vaso) · cómo se graba · texto del guion · duración · plano de la referencia
  y CALCAR / ADAPTAR / REEMPLAZAR con el porqué · movimiento (de `frames/planoN_mov.jpg`). La referencia es la base:
  adaptación fiel, ver `adaptacion-fiel.md`
**Cuidado (compliance):** lo que no se promete (curar enfermedades), antes/después, marcas de terceros
**Coherencia persona ↔ producto:** cómo se tiene que ver el que habla para que encarne el resultado del producto
(ver `adaptacion-fiel.md`). Primero, para qué está ese cuerpo en el guion: si es **identificación** con el público, se
mantiene el tipo de cuerpo sin lo que lo hace ver mal (G17: grandote con panza moderada, sano y con energía; ni obeso
ni marcado); si es **el resultado**, se ve como lo que promete el producto. Si hay dudas, **se pregunta antes de
generar**. El texto del guion no se toca (Regla Nº 1)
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

## 5 · Videos con voz en off (b-roll, animados, 3D): un plano por PEDAZO de frase (Nyxelia G1-G3, 21-12)

Lo de «comprimir» (§4) es para quien **habla a cámara**. Cuando el video va con **voz en off** y las imágenes solo
acompañan, es al revés: un clip de 5 a 10 s por frase queda lento y aburrido («escenas sueltas»). Nyxelia G1 quedó
dinámico con 36 planos para 75 s de voz; G2 y G3, con un clip por frase, no. La diferencia se decide **acá, en la
ficha**, antes del storyboard:

1. **Medir el ritmo de la referencia.** `analizar_ref.py` ya da los planos: duración ÷ cantidad de planos = segundos
   por plano (casi siempre entre 1,5 y 3). Ese número va en la ficha: «Ritmo: un plano cada X s».
2. **Partir el guion en pedazos de frase**, no en frases. Cada pedazo de 1 a 3 s lleva SU plano.
   «Si se te están marcando las arrugas, / mirá lo que pasa / cuando cambiás tus cremas por NYXELIA.» = 3 planos.
   Las palabras no se tocan (Regla Nº 1): juntando los pedazos tiene que salir el guion palabra por palabra.
3. **Cuántos planos van:** duración de la voz ÷ 2,5. Para 75 s, de 30 a 36. Si salen 15, está mal.
4. **Variar el tipo de plano** dentro de cada frase: general → macro (ojo, mano, piel) → producto o acción. Nunca dos
   planos seguidos iguales.
5. **Arco visual:** si hay antes y después, cada plano dice en qué etapa está (ANTES, SEMANA 3, DESPUÉS) y la piel,
   la luz y el gesto lo muestran.
6. **Cada plano hace algo** (barre las cremas, abre las cortinas, guiña). Nada de «se queda mirando».
7. En la tanda, `"plano"` con el orden del video y `"frase"` con su pedazo: así el centro de control y la hoja
   `STORYBOARD.jpg` salen en orden y con la frase debajo.

## 6 · El formato manda (18-12, Ramón G72-G75)

Antes de pensar los planos, decidir cuál de estos tres es el video. De eso sale qué clips se hacen:

| Formato | Qué se genera | Qué NO se hace |
|---|---|---|
| **Una sola toma hablando a cámara** (UGC, testimonio) | El guion partido en clips de 6 a 10 s, **con un gesto distinto cada uno**. El ritmo sale de los gestos y del producto | No lleva b-roll |
| **Voz en off sobre cortes rápidos** | Muchos clips cortos **mudos** (§5). La voz va aparte | Nadie habla en los clips |
| **Persona a cámara + planos de producto** | Clips hablados y, entre medio, b-roll mudo | — |

- **En el video de una sola toma, todas las imágenes salen de UNA imagen base**: se genera y se aprueba una, y las
  demás se **editan** desde esa («misma escena, solo cambia el gesto»). Generadas de cero, el fondo cambia de un plano
  a otro y se nota el corte.
- El formato se escribe en la ficha y en la cabecera de ORDEN.txt para el editor.
