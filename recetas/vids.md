# Receta · Modo Google Vids (ESCONDIDO: solo si la persona lo pide)

**Se activa únicamente cuando la persona dice «vamos con Google Vids»** (o «hacelo con Vids», «generá los clips en
Vids»). Sin esa frase no se ofrece, no se nombra y los videos siguen siendo prompts para copiar a mano.
Al activarlo se anota en `notas.md` del trabajo: «videos: Google Vids (pedido por <persona> el <fecha>)». Vale para
ese trabajo; en el siguiente hay que volver a pedirlo.

## Las reglas (Jeis 21-12, no se discuten)

- **Los videos se generan SOLO en Google Vids.** Prohibido generar videos con Higgsfield, con Flow en automático o con
  cualquier otro modelo o herramienta. Si Vids falla, se queda sin segundos o rechaza un clip: **se frena y se le
  avisa a la persona**. Nunca se pasa a otra herramienta por cuenta propia; lo que falta sigue a mano con los prompts
  del paso 2 · Videos.
- **Lo que no se baja, se pierde.** Vids no guarda los clips que no se insertan en el video (el 21-12 se perdieron
  casi todos por cerrar la pestaña). **La pestaña no se cierra, no se recarga y no se navega a otro lado** hasta que
  `vids.py recoger` diga `TODO BAJADO` y los clips estén revisados. Decírselo a la persona al empezar: «no cierres la
  pestaña de Vids hasta que te avise».
- **Primero 1 o 2 clips de prueba**; con el ok de la persona, el resto. «No podemos quemar créditos a lo loco».
- **Antes de la tanda, mirar los segundos que le quedan a la cuenta** (el panel lo muestra; una cuenta estaba en 0).
  `vids.py preparar` dice cuántos segundos gasta la tanda. Si no alcanza: avisar y esperar. No cambiar de cuenta solo.
- Con el storyboard **aprobado y en orden**. Sin aprobación no se genera ningún clip.
- Claude nunca escribe claves ni resuelve captchas. Si Chrome pregunta si se permiten varias descargas, lo acepta la persona.

## Qué hace falta

- La extensión de Claude en Chrome (las herramientas `claude-in-chrome`), con la cuenta de Google que tiene Vids abierta.
- `prompts.json` del trabajo armado como siempre (`prompts-video.md`), con su imagen de `aprobadas/` y la duración
  de cada clip. Vids acepta de 3 a 15 s por clip. Ajustes: **Animar · Omni · 720p · vertical · 1 variante**.

## Paso a paso

1. **Preparar:** `"$PY" "$H/vids.py" preparar "<trabajo>"` (o con ids para repetir algunos). Deja `_vids/` con las
   imágenes a 720×1280 y `vids.json`. A cada prompt le pone `ESCENA <id>` en la primera línea: por eso cada clip se
   reconoce solo al bajarlo. Imprime los segundos que gasta y la lista de archivos para subir.
2. **Abrir Vids** en una pestaña nueva: `https://docs.google.com/videos/create`. Sacar una captura y **leer el Gmail
   de la cuenta abierta** (la posición /u/N cambia): decírselo a la persona. Elegir formato **vertical**, cerrar la
   bienvenida, abrir el panel **Vídeo de IA** (arriba a la derecha) y el modo **Animar**. Mirar los segundos disponibles.
3. **Pegar el ayudante:** leer `herramientas/vids.js` y ejecutarlo entero con `javascript_tool` en esa pestaña. Después
   `VIDS.cargador()`.
4. **Subir los archivos:** `find` «cargador-local» → `file_upload` con las rutas que imprimió `preparar` (primero
   `vids.json`; de a 25 como mucho). Comprobar con `VIDS.cargado()`: que no falte ninguna imagen.
5. **Enviar, de a uno:** un clic real en el cuadro del prompt (con `find`, no por coordenadas a ciegas) y después
   `await VIDS.enviar("<id>")`. Devuelve `enviado …` o `NO ENVIADO …` con el motivo. El ayudante **comprueba antes de
   generar** que la imagen quedó cargada, que el prompt entró entero, los segundos y que esté en 720p.
   - Los 2 de prueba primero. Esperar, bajar, revisar (paso 6 a 8) y mostrárselos a la persona.
   - Con su ok, el resto **en el orden del video**. Vids genera toda la cola a la vez: 39 clips ≈ 10 minutos con una
     sola pestaña (con 5 pestañas dio lo mismo).
   - `NO ENVIADO … no veo la imagen cargada`: sacar una captura. Solo si la miniatura se ve, repetir con
     `VIDS.enviar("<id>", {sinComprobarImagen: true})`.
   - Si Vids cambió y el ayudante no encuentra un botón: mirar con una captura, hacer ese paso con clics reales y
     avisarle a Jeis qué cambió. No adivinar a ciegas.
6. **Bajar apenas salen:** cada 1 o 2 minutos `await VIDS.bajar()` (baja lo terminado que falte, como
   `VIDS-<clave>-<id>.mp4`) y `VIDS.estado()` (enviados, listos, lo que sigue generando, avisos de límite o rechazo).
7. **Traerlos al trabajo:** `"$PY" "$H/vids.py" recoger "<trabajo>"` los mueve de Descargas a `videos/<ID>.mp4`.
   Mientras diga `FALTAN`, volver al paso 6. **Recién con `TODO BAJADO` se puede cerrar la pestaña.**
8. **Revisar todos** antes de decir que están: `"$PY" "$H/revisar_clips.py" "<trabajo>"` y lo que sigue en
   [entrega.md](entrega.md).

## Si algo sale mal

| Qué pasa | Qué hacer |
|---|---|
| «goes against our terms» / rechazo | No insistir con el mismo prompt. Reescribir en palabras neutras (`prompts-video.md`, «Si un clip sale mal»). Esqueletos, calaveras y huesos no pasan: avisar a la persona |
| «0 s left» / límite alcanzado | Frenar. Avisar cuántos clips faltan y cuántos segundos hacen falta. No cambiar de cuenta ni de herramienta solo |
| Un clip hablado se comió palabras | Repetir ese id con la frase repetida al final del prompt: «MUY IMPORTANTE: la última frase completa, «…»» (salió bien al primer reintento) |
| Un clip no es de su imagen | La imagen no se había cargado. Repetir ese id |
| Al girar el frasco inventa otra etiqueta | Generarlo al revés con `"invertir": true` (`producto.md`, «Si el frasco gira») |
| Se mueve algo que no tenía que moverse (la cortina volaba) | Decir qué queda quieto: «cortinas, sillón y planta QUIETOS, no hay viento» |
| `preparar` dice «va a hablar LENTO» | Bajar los segundos de ese clip a los que indica (en `duracion` y en el texto) y preparar de nuevo. Solo si el guion pide hablar despacio: `"ritmo": "lento"` |
| Un clip salió hablando lento o se comió una palabra | Lento: repetirlo con un segundo menos. Se comió una palabra: un segundo más |
| La pestaña ya tenía clips de un trabajo anterior | El ayudante los anota al pegarlo y no los baja (`VIDS.estado()` → `yaEstaban`). Lo mejor: pestaña nueva por trabajo |
| La pestaña se cerró o se recargó | Lo no bajado se perdió. `vids.py estado` dice cuáles faltan; se preparan y se envían de nuevo solo esos |

Consumo medido: 50 clips ≈ 330 s de Vids. Con las imágenes bien hechas, los 9 clips del G57 salieron a la primera
(36 s): las vueltas se gastan en la imagen, que en Flow es gratis, y no en el clip.
