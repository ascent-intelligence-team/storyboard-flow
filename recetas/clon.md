# Receta · MODO CLON: la referencia es el video base (14-12 Jeis)

La referencia funciona por algo, y es lo que el cliente quiere: **su referencia, con su producto**. En modo clon no se
«interpreta» la referencia: se calca plano por plano y se cambia **solo** lo que es de la otra marca. Sirve para
cualquier formato: UGC a cámara, b-roll, animadas (3D, Pixar, 2D, motion graphics, pizarra), podcast, mixto.

## Cuándo va

- **Animadas y formatos con estilo propio (3D, Pixar, 2D, motion, pizarra, personaje): SIEMPRE clon**, salvo que el
  editor pida otra cosa. Ahí el estilo, el personaje y el ritmo son lo que vende: si se «reinterpreta», se pierde.
- **UGC y el resto:** se le pregunta en la ficha, una línea: «¿La clono tal cual (mismos planos, mismo encuadre,
  mismo ritmo) o la adapto?». Si dice «clonala», «igual a la referencia», «calcala», «lo mismo pero con mi producto»:
  clon.
- Se anota en la ficha: `**Modo:** CLON` o `**Modo:** ADAPTAR`.

## Qué se copia y qué se cambia

| Se COPIA tal cual (de cada plano) | Se CAMBIA (solo esto) |
|---|---|
| Cantidad y orden de planos, y cuánto dura cada uno | El producto → el nuestro (foto real) |
| Encuadre, distancia, ángulo, composición, dónde está cada cosa | La marca, logos y empaques de la otra marca |
| Movimiento de cámara y de los elementos, transiciones | La persona → nuestra creadora (si el cliente tiene una) |
| Estilo visual: render, paleta de colores, luz, textura, grano | El texto que se dice → el del **guion**, palabra por palabra |
| El personaje animado (diseño, ropa, gestos, expresiones) | Lo que no se puede prometer (compliance) |
| Lugar, objetos, vestuario, gestos, ritmo | |

**El guion manda en las palabras, la referencia manda en la imagen** (Regla Nº 1: el guion no se toca). Si el guion
tiene más o menos frases que la referencia planos, se reparten por función (gancho con gancho, prueba con prueba,
oferta con oferta) y se le muestra al editor la tabla antes de generar. Nunca se cambian palabras para que entren.

Lo único que NO se calca: texto de la otra marca en pantalla (los carteles van en edición), su logo, su producto y
una persona real reconocible (si la referencia es una persona real, va nuestra creadora en su lugar, con la misma
pose, ropa parecida y el mismo lugar).

## 1 · Analizar más fino

```bash
"$PY" "$H/analizar_ref.py" "<ref.mp4>" "<trabajo>"
```

Por cada plano mirar **las dos**: `frames/planoN.jpg` (el cuadro del medio: encuadre) y `frames/planoN_mov.jpg`
(4 cuadros de punta a punta: qué se mueve, hacia dónde, cómo entra y sale). En la ficha, la tabla de planos lleva
una columna más: **«movimiento»** (ej. «push-in lento hacia la cara; levanta el dedo índice en el 2º cuadro; corte seco»).

Para animadas, escribir además **una vez** el **ESTILO LOCK** de la referencia, lo más concreto posible: tipo de
render (3D Pixar/clay/2D plano/vector/collage), materiales, paleta (3 a 5 colores con nombre), luz, fondo, grano,
proporciones del personaje, cómo son los ojos y la boca. Se pega idéntico en todos los prompts.

## 2 · Las imágenes (una por plano, siempre con el cuadro de la referencia)

Cada prompt lleva como referencias: **el cuadro del plano** (`frames/planoN.jpg`, recortado a 9:16 si hace falta) +
el producto (+ la creadora si hay persona). En modo clon **no hay variante B libre**: todas calcan.

```
CLON [ID] · plano [n] de la referencia
CLON LOCK — 10000% IGUAL A LA IMAGEN DE LA REFERENCIA (la [primera/segunda] imagen): mismo encuadre, misma distancia
y ángulo, misma composición (cada cosa en el mismo lugar del cuadro), misma pose y gesto, mismo fondo y objetos,
misma luz, misma paleta de colores, mismo estilo de imagen. Es la MISMA toma.
CAMBIAR SOLO ESTO: [el envase de la otra marca → EXACTAMENTE el producto de la [otra] imagen, etiqueta nítida,
legible y al derecho, tamaño real] · [la persona → EXACTAMENTE la mujer de la [otra] imagen, misma cara y pelo]
ESTILO LOCK: [el de la ficha, idéntico en todos]
NEGATIVE: sin texto, sin logos, sin el producto ni la marca de la referencia, sin cambiar el encuadre, sin cambiar el
estilo, [si es animada: sin foto real; si es UGC: sin look de estudio ni de stock].
```

En la tanda: `"refs": ["frames/plano3.jpg", "producto.png"]` (y la creadora si va). Si el cuadro tiene el producto
de la competencia grande en primer plano, igual se usa: el «CAMBIAR SOLO ESTO» lo reemplaza.

## 3 · Los videos (prompts-video.md, con estas diferencias)

- **Duración = la del plano en la referencia** (`ref.json` → `dura`), redondeada a 4, 6 u 8 s; si el guion de ese
  plano necesita más, manda el guion (palabras ÷ 3,3 + 1,2 s).
- **MOVIMIENTO = el de `planoN_mov.jpg`**, descripto concreto: qué hace la cámara, qué hace el personaje en cada
  momento, cómo termina. Ej.: «arranca de frente, levanta el dedo índice a la altura de la cara, inclina la cabeza a
  la derecha y sonríe; cámara fija con micro-temblor».
- Las **transiciones** de la referencia se anotan para el editor (van en edición, no en el clip).
- Animadas habladas: misma boca y forma de hablar que el personaje de la referencia; si hay narrador en off, boca
  cerrada (como en la referencia).

## 4 · Antes de mostrar

Poner al lado cada plano de la referencia y su imagen (vista «Plano por plano» del centro de control). Si un plano no
se parece a su cuadro (otro encuadre, otro estilo), se rehace ese con el CLON LOCK más fuerte: no se acepta «parecido».
