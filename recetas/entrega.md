# Receta · De los clips a la carpeta del editor (revisar, comparar, entregar)

Cuando los clips ya están en `videos/<ID>.mp4` (los generó la persona a mano, o Claude en modo Google Vids).
Nada se le dice «listo» a la persona sin haber hecho los pasos 1 y 2.

## 1 · Revisar cada clip

```bash
"$PY" "$H/revisar_clips.py" "<trabajo>"
```

Deja `videos/_revision/revision.md` y las hojas `cuadros_NN.jpg`. **Mirar todas las hojas** (primera columna: la
imagen aprobada; después 5 cuadros del clip):

1. **Medidas y segundos**: 720×1280 y lo pedido.
2. **Que el clip sea de su imagen**: el primer cuadro igual a la imagen aprobada.
3. **Lo que dice** (clips hablados): whisper contra la frase del guion. Si marca palabras que faltan, escucharlo: a
   veces es whisper. Si de verdad faltan, el clip se rehace (la frase del guion no se toca).
4. **Los cuadros**: cara o ropa que cambia, manos raras, objetos que cambian de mano, bocas hablando en los mudos,
   cosas que se despegan, producto deformado, texto que aparece.
5. **La etiqueta del producto**: mirar de cerca varios cuadros. Si se reescribe, rehacer con el producto quieto.
6. Lo que se salva cortando se anota para el orden («usar solo 0-2 s»). Lo que no, se rehace con su mismo `id`.

Si no hay whisper en esa máquina, los hablados se escuchan uno por uno. En los clips mudos whisper «escucha» frases
inventadas sobre el silencio: es normal, no se revisan con whisper.

## 2 · Volver a comparar contra la referencia

Con los clips hechos, mirar otra vez la tira de la referencia (`_tira.jpg`, `frames/`) plano por plano: ¿falta una
escena, un pop-up con foto, un cuadrito? Lo que falta se genera. Lo que no se va a rehacer se avisa en las notas del
editor. (En Ramón, este paso encontró un pop-up con foto y una marca falsa en escena que la ficha no había visto.)

## 3 · La voz en off (si el formato la lleva)

- El texto se le pasa a la persona en **un bloque para copiar**: hooks y cuerpo, un párrafo cada uno, con los números
  en palabras («cuarenta», «dos por uno», «punto com»). Las palabras son las del guion.
- Decir siempre **qué voz**: sexo, edad, acento y tono («hombre porteño de 40 a 50, como un amigo que cuenta una
  historia, sin locutor») y dónde van las pausas.
- Cuando llega: se guarda en `voz/` cortada por parte (`h1`, `h2`, `h3`, `cuerpo`) y se revisa contra el guion.
- Nunca se clona la voz ni la cara de una persona real.

## 4 · La carpeta «PARA EL EDITOR»

Claude escribe `entrega.json` en el trabajo (el formato está arriba de `herramientas/para_editor.py`) y corre:

```bash
"$PY" "$H/para_editor.py" "<trabajo>"
```

Queda `PARA ENVIAR AL EDITOR/<MARCA G##> · PARA EL EDITOR/` con:

```
1 CLIPS HABLADOS/   01 H1 <frase corta>.mp4 …        (los que hablan a cámara, con su audio)
1 VOZ EN OFF/       h1, h2, h3, cuerpo               (si es voz en off)
2 B-ROLL/           NN <qué se ve>.mp4               (mudos si hay voz en off)
3 POP-UP/           material para los cuadritos flotantes
ORDEN.txt · NOTAS PARA EL EDITOR.txt · REFERENCIA/ · GUION · PRODUCTO/ · STORYBOARD.jpg
```

- **Un solo número por video, en el orden en que se ve** (hablados 01, 02, 04… y b-roll 03, 05…): el editor ve el
  orden sin abrir nada. La herramienta los numera sola según `entrega.json`.
- **`cabecera`** (arriba de ORDEN.txt): el formato y el ritmo. En un video dinámico: «RITMO: muy dinámico. Un clip por
  pedazo de frase, el plano cambia cada 1 a 3 s. Cortar cada clip a lo que dura su frase».
- **`nota`** de cada clip: el cartel que va ahí, «usar solo 0-2 s», el pop-up.
- **`notas`**: formato, qué cartel va en qué segundo, qué pop-up, las reglas de la marca (`marcas/`) y **cada punto
  del guion que choca con una regla** (el guion no se toca: se avisa acá y a la persona).
- Las notas son respetuosas y concretas. Nunca «por tu calidad».
- La herramienta agrega sola lo de siempre: sin animación en el segundo 0, audio a -14 LUFS, archivo con el nombre del guion.
- Si falta un clip, no arma nada y dice cuál.

Si la persona quiere ver cómo queda: una **previa** con los clips en orden, aclarando que no es la edición.
**Nada al cliente ni a Drive sin el ok de Jeis.** La carpeta la arma Claude; el video lo edita el editor.
