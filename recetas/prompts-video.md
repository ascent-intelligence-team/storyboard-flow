# Receta · Prompts de video (para generar a mano)

**Esta skill no genera videos.** Los videos los genera la persona a mano (en Flow, o donde le indique Jeis).
Lo que hace Claude es dejarle **los prompts listos para copiar**, uno por clip, en el
**paso 2 · Videos** de la previsualización: agrupados, cada uno con su imagen y un botón Copiar.

**Los prompts nunca se pegan en el chat.** Se escriben en `prompts.json` y se pasa el link.

## Qué hace falta (pedir solo lo que no esté)

- Las **imágenes aprobadas** del trabajo (la carpeta `aprobadas/`: se llena sola cuando la persona elige con ✓ o E): cada clip
  arranca de una (su primer cuadro). Un prompt por imagen aprobada, en el orden del guion. Si todavía no hay, primero el storyboard.
- El **guion**: qué frase dice cada clip hablado.
- Cuáles clips son **hablados** y cuáles **sin voz** (producto, b-roll).

## Cómo se arma `prompts.json` (en la carpeta del trabajo)

```json
{"titulo": "Nyxelia G3 · prompts de los clips",
 "nota": "Se generan a mano en Flow: subí la imagen como primer cuadro, pegá el prompt y elegí el modelo que dice cada uno.",
 "grupos": [
  {"nombre": "Hooks", "nota": "Hablan a cámara · misma creadora", "prompts": [
    {"id": "H1", "titulo": "Hook 1 · «No compres NYXELIA»", "imagen": "aprobadas/P1A_2.jpg", "modelo": "Omni", "duracion": 8,
     "json": {"personaje": "…", "accion": "…", "dialogo": "…", "voz": "…", "camara": "…", "manos": "…", "sonido": "…", "reglas": "…"}}]},
  {"nombre": "Producto y b-roll", "nota": "Sin voz", "prompts": [
    {"id": "P1", "titulo": "Agarra el frasco de la isla", "imagen": "aprobadas/P4B_1.jpg", "modelo": "Veo 3.1 Lite", "duracion": 6,
     "json": {"toma": "…", "accion": "…", "mano": "…", "producto": "…", "reglas": "…"}}]}
 ]}
```

- **Grupos** con nombre claro (Hooks, Cuerpo, Producto y b-roll, Cierre): la persona los abre y cierra.
- Cada prompt: `id` corto, `titulo` que se entienda de un vistazo, `imagen` (ruta dentro del trabajo), `modelo` y `duracion` sugeridos, y el `json` (o `text`).
- El botón Copiar copia el JSON en una línea, tal cual hay que pegarlo.
- Los `id` no se repiten. Al sumar el trabajo (ver «Entregar») la herramienta avisa si hay un id repetido, un prompt sin título o una imagen que no existe: se arregla antes de pasar el link.

## Cómo se escribe cada prompt

**Clips hablados** (la persona habla en la generación; su audio es la voz del video):

```json
{"personaje": "La misma mujer del cuadro inicial: misma cara, mismo pelo, misma ropa. Persona real, NO actriz.",
 "accion": "Arranca con gesto de «pará» con la mano abierta. Mira a la cámara casi todo el tiempo.",
 "dialogo": "No compres NYXELIA. Yo la compré dos veces y no era la que vi en internet.",
 "voz": "Mujer argentina de 50 años de Buenos Aires, acento porteño natural, voz media, cálida y firme, tono de contarle a una amiga, ritmo ágil sin pausas largas. Dice SOLO el texto, sin agregar palabras. Es la MISMA voz en todos los clips.",
 "camara": "Selfie con el brazo estirado (el celular NO se ve), leve movimiento natural de mano, mismo encuadre del cuadro inicial.",
 "manos": "Exactamente dos brazos: uno estirado hacia la cámara, la otra mano gesticula. Cinco dedos naturales.",
 "sonido": "Solo su voz y el ambiente suave del lugar. Sin música.",
 "reglas": "Sin texto en pantalla ni subtítulos. La cara no se deforma. Una sola toma continua, look de iPhone UGC."}
```

- **Una frase por clip**: unas 15 a 20 palabras para 8 segundos. Si la frase es más larga, se parte en dos clips.
- El bloque `voz` es **idéntico en todos los clips** de esa persona (copiado letra por letra): así suena igual.
- El `dialogo` es el texto exacto del guion. Nada de «dice algo como…».
- **Nunca nombrar en positivo** el trípode, el celular o el soporte: Flow los dibuja. Solo «NO se ve».

**Clips sin voz** (producto, b-roll):

```json
{"toma": "Macro del frasco sobre la isla de mármol, cámara quieta.",
 "accion": "La mano entra por la derecha, agarra el frasco y lo acerca al lente.",
 "mano": "Mujer de 50 años, piel clara, uñas cortas nude, manga de cárdigan beige. Una sola mano, cinco dedos.",
 "producto": "EXACTAMENTE el frasco del cuadro inicial: etiqueta intacta y legible, una sola unidad, tamaño real (unos 9 cm).",
 "reglas": "Nada nuevo entra en cuadro. Sin texto, sin música. Una sola toma continua."}
```

- Producto sobre una mesada: **cámara quieta**. Si la cámara se acerca, aparecen unidades de más.
- La mano siempre descrita (de quién es), aunque la cara no salga.

**Modelo y duración** (sugeridos, van en `modelo` y `duracion`): lo hablado con Omni, 8 o 10 segundos; lo sin voz con el modelo más barato (Veo 3.1 Lite), 6 segundos. Si Jeis indicó otra cosa para ese trabajo, manda lo que dijo Jeis.

## Entregar

```bash
"$PY" "$H/tablero.py" "<trabajo>"     # imprime la dirección del trabajo y la de sus prompts; si dice ARREGLAR, arreglar y repetir
```

Pasarle el link con nombre, directo a la pestaña: `[Abrir los prompts para copiar](http://localhost:8794/?t=<clave>&vista=prompts)`
y explicarle en tres líneas:

- «**Copiar imagen**» y pegala (o subila) como primer cuadro donde generás.
- «**Copiar prompt**» y pegalo. Arriba de cada uno dice el modelo y los segundos.
- Cuando ese clip ya salió bien, «**Marcar hecho**». Si uno sale mal o lo querés distinto, decime cuál y qué cambiar, y te lo corrijo ahí mismo.

## Si un clip sale mal o lo quiere distinto

La persona lo dice en el chat con el código del prompt: «el H2 salió mal, se ríe todo el tiempo», «el P1 lo quiero más de cerca».

1. Si no dijo **qué** salió mal, preguntárselo en una línea (o pedirle una captura del clip). No adivinar.
2. Si el clip falló en algo que el prompt **ya pedía bien** (una mano rara, la cara se deformó): decirle que lo genere una vez más con el mismo prompt, porque Flow varía de una toma a otra. Recién si repite el error, se cambia el prompt.
3. Corregir **solo ese prompt** en `prompts.json`, con el **mismo `id`**. Los demás no se tocan, y el bloque `voz` queda idéntico.
4. Poner en su `nota` qué cambió, en pocas palabras: `"nota": "Ahora: seria, sin sonreír"`.
5. Avisarle en una línea: «Listo, el H2 ya está corregido en la pestaña: copialo de nuevo.»

La pestaña se actualiza sola, sin recargar: el prompt aparece marcado **«Corregido · copialo de nuevo»** y, si estaba
como hecho, vuelve a quedar pendiente. Cuando la persona lo copia otra vez, copia la versión nueva.

Si el mismo error aparece en varios prompts (todas sonríen de más, en todas se ve el celular), se corrigen todos los
que lo tengan y se anota la regla en `local/REGLAS.md` para no repetirlo en el próximo trabajo.

## Reglas de METODOLOGIA.md §6 que siempre aplican

- **Nunca pedir que el producto se transforme** (abrir, armar, llenar, servir): el clip arranca de un cuadro donde eso ya pasó.
- **Escala explícita** en el campo `producto` de cada clip («tamaño real, unos 18 cm, nunca cambia de forma»): el producto tiende a crecer.
- **Un solo gesto por clip.** Para acciones con trayectoria, primer y último cuadro.
- **Cada persona fijada con su imagen**; sumar al final `negativo`: sin gente nueva, sin producto gigante, sin manos que se deformen.
- **Clips hablados con producto:** el producto bien agarrado o fuera de cuadro, nunca flotando. Si falla dos veces,
  ese plano pasa a b-roll sin voz y la frase va en off.

## Revisar antes de entregar

Cada prompt tiene su imagen · los hablados llevan el diálogo exacto y el mismo bloque de voz · ninguna frase
pasa las 20 palabras · no se nombra trípode ni celular en positivo · las manos están descritas ·
los títulos se entienden sin abrir el prompt.

## Lo que aprendimos en la prueba del 24-11 (Nio Marine G01 y G02)

- **El filtro de video de Flow mira la imagen de arranque, no solo el texto.** Un primer plano de un muslo envuelto en film
  se rechazó dos veces aunque se reescribió el prompt; pasó al cambiar el primer cuadro por un plano más abierto con
  contexto (de la cintura para abajo, remera, el rollo de film en la mano, el living). En planos de cuerpo: cuadro inicial
  con contexto y la persona vestida, nunca primeros planos de piel.
- **Palabras neutras:** «demostración estética casera», «mujer adulta», «natural y no sensual». Nunca «aprieta»,
  «comprime» o «se tensa» sobre el cuerpo. Anatomía: «infografía médica educativa, sin sangre ni heridas».
- **El modelo, bien a la vista:** clip sin voz → **Veo 3.1 Lite** (el más barato); clip con voz → Omni. El `titulo` de la
  tarjeta lo dice («sin voz · Veo 3.1 Lite»), porque los editores eligen el modelo a mano.
- **Animación con voz en off:** sumar un grupo `VO` con una tarjeta que tiene el texto completo de la voz y los segundos
  de cada clip, para grabarla o generarla aparte.
- **Clips hablados con look de celular real (26-11):** lo que más pesa es el cuadro inicial (casa vivida premium, luz de
  costado, maquillaje leve, encuadre de selfie con el brazo a la vista). El prompt arranca con «UGC iPhone selfie vlog» y
  pide cámara frontal a mano sin estabilizador, autofoco que pulsa, procesamiento normal de iPhone sin gradación,
  sonido de micrófono de celular y una lista `evitar` (luz de estudio, cámara de cine, tono de teleprompter, piel retocada).
- **Multitoma (en prueba):** para clips más épicos, un campo `tomas` con 3 planos por segundos (`0-3`, `3-6`, `6-8`),
  «CORTE a…» en cada uno, mismo sujeto y estilo, 8 s, Veo 3.1 Fast (Lite suele dar un solo plano). Todavía falta ver el
  resultado: usarlo solo si la persona lo pide.

