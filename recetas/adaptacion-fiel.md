# Receta · ADAPTACIÓN FIEL: la referencia es la base (14-12 Jeis)

La referencia funciona por algo, y es lo que el cliente quiere: **su referencia, con su producto**. Pero no es un
calco: el producto es otro, el guion es otro y el contexto es otro. Lo que se busca es **una adaptación muy bien
hecha**: quedarse lo más cerca posible de la referencia en todo lo que la hace funcionar, y adaptar con criterio
lo que no encaja. Sirve para cualquier formato: UGC, b-roll, animadas (3D, Pixar, 2D, motion, pizarra), podcast.

## Lo que se mantiene casi siempre (es lo que hace funcionar a la referencia)

- **La estructura y el ritmo:** orden de los planos, qué pasa en los primeros 3 s, cuánto dura cada plano, dónde va la
  prueba y dónde la oferta.
- **La forma de grabar:** selfie, POV, apoyado, macro, distancia y ángulo de cámara, movimiento.
- **El estilo visual:** en animadas, el tipo de render, la paleta, la luz, el personaje y sus gestos. Si la
  referencia es 3D con un personaje, el nuestro es 3D con un personaje del mismo estilo.
- **La energía:** expresiones, gestos, tono.

## Lo que se adapta, plano por plano

Por cada plano de la referencia, con el guion y el producto en la mano, una de tres:

- **CALCAR:** encaja tal cual con nuestro producto y nuestro guion → mismo encuadre, misma composición, mismo
  movimiento; cambia solo el producto, la marca y la persona.
- **ADAPTAR:** sirve la idea y el encuadre, pero algo no encaja (el producto se usa distinto, el lugar no tiene
  sentido, el guion dice otra cosa, compliance) → misma toma, mismo ritmo y misma función, con lo que cambia
  explicado en una línea («mismo POV cenital, pero sirviendo el café en vez de abrir el sobre»).
- **REEMPLAZAR:** ese plano no sirve para este producto → otra escena que cumpla **la misma función, con la misma
  forma de grabar y el mismo estilo**, para que no se note el cambio.

**El guion manda en las palabras** (Regla Nº 1: no se toca). Si tiene más o menos frases que planos la referencia, se
reparten por función (gancho con gancho, prueba con prueba, oferta con oferta) y se le muestra al editor.

Nunca se copia: el texto de la otra marca en pantalla, su logo, su producto, ni una persona real reconocible.

### B-roll de producto: ahí sí se calca (22-12, G57)

Cuando el plano es de producto (manos, mesa, frasco) y piden «como la referencia», no alcanza con el encuadre:

- El cuadro de la referencia va **en máxima calidad y sin el cartel**, como PRIMERA imagen: «recreá esta misma toma
  como foto real: mismo encuadre, mismas manos, misma luz. Cambia solo el producto».
- **Contar los objetos:** si hay dos frascos, van dos. Se anota por plano en la ficha.
- Los ingredientes de alrededor se cambian por **los de la fórmula del cliente**, en el mismo lugar del cuadro.
- Lo que en la referencia se ve viejo o barato no se hereda: madera lisa, mármol o nogal de una pieza.
- Los planos que pide el guion y no están en la referencia se hacen **editando los ya calcados**, para que sean el
  mismo lugar y las mismas manos.

Esto vale para el producto y su escena. Con personas sigue igual: no se copia la persona de la referencia.

**La persona también se adapta (14-12 Jeis, incidente G17):** el físico del que habla es parte del mensaje.
Primero, **entender para qué está ese cuerpo en el guion**:
- **Si es identificación** («si sos un tipo grandote con panza cervecera, esto es para vos»): el que mira tiene que
  verse en él. **Se mantiene el tipo de cuerpo** y se le saca solo lo que lo hace ver mal: descuido, lástima,
  exageración. En el G17: un grandote de verdad, con panza cervecera moderada, pero sano, contento y con energía.
- **Si es el resultado** (el que ya usó el producto y le funcionó): se tiene que ver como lo que promete el producto.

**Los dos extremos están mal.** Un vocero obeso o destruido para un producto que baja la panza dice «no funciona».
Pero pasarse al otro lado (marcado, con abdominales) rompe la identificación y contradice el guion. En el G17 pasaron
los dos errores. Se calca el formato de la referencia (lugar, trípode, plano, sin remera…), el texto del guion no se
toca, y el cuerpo se decide en la ficha, antes de generar una sola imagen.

## 1 · Analizar fino

```bash
"$PY" "$H/analizar_ref.py" "<ref.mp4>" "<trabajo>"
```

Por cada plano mirar `frames/planoN.jpg` (el encuadre) y `frames/planoN_mov.jpg` (4 cuadros de punta a punta: qué se
mueve, hacia dónde, cómo entra y sale). En la ficha, la tabla de planos suma dos columnas: **CALCAR / ADAPTAR /
REEMPLAZAR** (con el porqué en pocas palabras) y **movimiento**. El editor ve la tabla antes de generar: corregir la
tabla es gratis.

En animadas, escribir **una vez** el estilo de la referencia, lo más concreto posible (tipo de render, materiales,
paleta de 3 a 5 colores, luz, fondo, proporciones del personaje, ojos y boca) y pegarlo igual en todos los prompts.

## 2 · Las imágenes

- **CALCAR y ADAPTAR:** el cuadro del plano (`frames/planoN.jpg`, recortado a 9:16) va como guía de encuadre, igual que
  la variante A de `storyboard.md` («copiá el encuadre, la pose y la composición de la imagen de la referencia; NO
  copies su persona, su producto ni su marca»), más el producto y la creadora como siempre. En ADAPTAR, el prompt dice
  qué cambia.
- **REEMPLAZAR:** sin el cuadro guía; el prompt describe la escena nueva con la misma forma de grabar y el mismo estilo.
- Todo lo demás, con las plantillas y reglas de siempre (plantillas.md, REGLAS.md).

## 3 · Los videos (prompts-video.md, sumando esto)

- Duración: la del plano en la referencia (`ref.json` → `dura`) como punto de partida; si el texto del guion necesita
  más, manda el guion: palabras ÷ el ritmo de la referencia (`ref.json` → `ritmo`; ver `prompts-video.md`).
- Movimiento: el de `planoN_mov.jpg`, descripto concreto (qué hace la cámara, qué hace la persona o el personaje
  en cada momento, cómo termina), adaptado si el plano es ADAPTAR o REEMPLAZAR.
- Las transiciones de la referencia se anotan para el editor (van en edición).

## 4 · Antes de mostrar

Filtrar primero: no se le muestra a la persona ninguna imagen con fallas visibles (panza al aire si no se pidió, texto
inventado, celular en la mano sin motivo, interfaz de app, cuerpo que contradice el producto). Se descarta y se repite.

Antes de mostrar: `"$PY" "$H/hoja.py" --comparar "<trabajo>"` deja `_comparar.jpg`, la referencia arriba y lo nuestro
abajo, plano por plano. Mirarla: **si a simple vista no es la misma toma, se rehace** (encuadre, manos, luz y
cuántos objetos hay). La persona lo ve en la vista «Plano por plano» del centro de control.
