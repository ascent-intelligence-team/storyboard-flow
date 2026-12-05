---
name: storyboard-flow
description: Todas las imágenes de Ascent con Google Flow, rápido y sin gastar créditos - polaroids de creadoras, el storyboard completo de un video a partir de una referencia, escenas UGC de la creadora con el producto, tomas de producto, antes y después, y ediciones de una imagen ya aprobada. Escribe los prompts en JSON, los pega todos seguidos en una sola cuenta de Flow (16 imágenes en un minuto y medio), los muestra en vivo en la Previsualización de Ascent (una página en la computadora de la persona) donde elige con un clic, y repite solo lo que haga falta. No genera videos - para los clips deja los prompts en JSON listos para copiar (con un botón, agrupados y con su imagen) y la persona los genera a mano. Se instala sola en Windows y Mac, se actualiza sola y cada editor la puede adaptar. Usar cuando se pidan imágenes, storyboard, polaroid, creadora, escenas UGC, escenas o tomas de producto, antes y después, adaptar o analizar una referencia, prompts de video o de clips para copiar, la previsualización, el pegador, Flow, o instalar y actualizar estas herramientas.
---

# storyboard-flow · todas las imágenes de Ascent, en minutos

Responder en español, corto y simple. **Velocidad ante todo**: lo que puede ir solo va solo, y en segundo plano.

**Esta skill es solo de imágenes.** Los videos los genera cada persona a mano; para eso la skill le deja los
prompts listos para copiar (receta `prompts-video.md`). Nunca generar video desde acá.

## 0 · Al empezar (cada sesión)

```bash
SF="$HOME/.claude/skills/storyboard-flow"; H="$SF/herramientas"; PY="$(cat "$SF/local/python.txt" 2>/dev/null)"
"$PY" "$H/actualizar.py" --rapido
```

- Si `local/python.txt` no existe o el comando falla: la skill no está instalada en esta máquina. Seguir [INSTALAR.md](INSTALAR.md).
- Si dice `ACTUALIZADA`: volver a leer este archivo, REGLAS.md y METODOLOGIA.md, y contarle a la persona en una línea qué cambió.
- Si dice `REINSTALAR`: correr el instalador que indica y seguir.
- Antes de escribir un solo prompt, leer enteros [REGLAS.md](REGLAS.md) (lo que Jeis aprobó y rechazó),
  [METODOLOGIA.md](METODOLOGIA.md) (la Metodología de Creativos Ganadores: los 4 principios, la ficha de marca, cómo se
  escriben los prompts, las reglas de video y el checklist) y `local/REGLAS.md` (lo de esta máquina). Si chocan, manda REGLAS.md.
- Si el trabajo es de una marca y en la carpeta del cliente hay `ficha-marca.md`, leerla también y respetarla.

## 1 · Qué pide la persona y qué receta se lee

| Pedido | Receta |
|---|---|
| Marca nueva, o una marca sin `ficha-marca.md` en su carpeta | [METODOLOGIA.md](METODOLOGIA.md) §2: armar la ficha de marca con la persona **antes** de la primera imagen (pedir todo lo que falte en un solo mensaje) |
| «Necesito una creadora», «armame las polaroids» | [recetas/polaroid.md](recetas/polaroid.md) |
| «Hacé el storyboard de este video», «adaptá esta referencia» | [recetas/storyboard.md](recetas/storyboard.md) |
| «Escenas UGC de la creadora con el producto» | [recetas/ugc.md](recetas/ugc.md) |
| «Tomas del producto», «unboxing», «original contra trucho» | [recetas/producto.md](recetas/producto.md) |
| «Antes y después» | [recetas/antes-despues.md](recetas/antes-despues.md) |
| «Cambiale solo esto», «hacé esta captura igual con lo nuestro» | [recetas/edicion.md](recetas/edicion.md) |
| «Dame los prompts de los clips», «prompts de video» | [recetas/prompts-video.md](recetas/prompts-video.md) · **no se genera el video**: se dejan los prompts para copiar |

Si el pedido no entra en ninguna, usar el circuito de abajo con la receta más parecida.
Si hay recetas propias en `local/recetas/`, mirarlas primero.

## 2 · El circuito (igual para todo)

1. **Pedir lo que falta, todo junto y una sola vez.** Cada receta dice qué hace falta. Primero buscar en la carpeta del cliente (foto del producto, creadora ya aprobada); preguntar solo lo que no aparece.
2. **Carpeta del trabajo.** La que diga la persona. Si no dice: una carpeta nueva `<cliente> <tema> <dd-mm>` donde esté trabajando. Ahí van las referencias (`creadora.jpg`, `frasco.png`), las tandas y las carpetas de salida.
3. **Escribir la tanda** (`tanda.json`, formato abajo) siguiendo la receta y REGLAS.md.
4. **Lanzar el pegador en segundo plano** y pasarle a la persona el link de la previsualización. No esperar mirando: seguir con lo próximo.
5. **Revisar lo que llegó** con la hoja (abajo) y repetir las fallas obvias (tres brazos, etiqueta cambiada, lugar pobre) antes de que la persona pierda tiempo en ellas.
6. **La persona elige en la previsualización.** Cuando dice «listo» o «ya elegí», leer lo marcado con `seleccion.py` y hacer los cambios que pidió.
7. **Entregar.** Las elegidas quedan en `aprobadas/`. Abrirle la carpeta si la pide.

## 3 · La tanda

```json
{"titulo": "Nyxelia G3 · storyboard", "out": "sb", "count": 2, "aspecto": "9:16",
 "refs": ["creadora.jpg", "frasco.png"],
 "prompts": [
  {"id": "P1A", "plano": 1, "refs": ["creadora.jpg", "frames/plano1.jpg"],
   "json": {"encuadre": "…", "creadora": "…", "escena": "…", "lugar": "…", "luz": "…", "camara": "…"}},
  {"id": "PR1", "refs": ["frasco.png"], "json": {"producto": "…", "escena": "…", "camara": "…"}},
  {"id": "X1", "refs": [], "text": "prompt en texto libre, si no hace falta JSON"}
 ]}
```

- `titulo`: cómo se llama el trabajo en la previsualización (cliente y tema, que se entienda). `out`: carpeta donde caen las imágenes. `count`: imágenes por prompt (1 a 4; 2 es lo normal).
- `aspecto`: `9:16` (por defecto), `16:9`, `1:1`, `4:3` o `3:4`.
- `refs` de arriba = las referencias por defecto. Las `refs` de un prompt las **reemplazan**: `[]` es «sin referencias».
  **Cada prompt lleva solo las referencias que van**: la creadora no va en una macro del frasco; el frasco no va donde no hay frasco.
- `id`: corto y sin espacios. Las imágenes salen como `<id>_1.jpg`, `<id>_2.jpg`… y **nunca pisan una anterior**: si se repite un prompt, sigue la numeración.
  En un storyboard los ids son `P<plano><letra>` (`P3A`, `P3B`) y llevan `"plano": 3`: así la previsualización los pone al lado de su plano de la referencia. Para todo lo demás, otra letra (`C1` creadoras, `U1` UGC, `PR1` producto, `A01`/`D01` antes y después).
- Los prompts van en JSON con campos claros (uno por cosa: quién, qué hace cada mano, producto, lugar, luz, cámara). Flow los entiende mejor que un párrafo.
- Hasta **16 prompts por tanda**. Si hay más, dividir en tandas: Flow marca la cuenta cuando recibe demasiado de golpe (ver «Para que Flow no marque la cuenta»).

## 4 · Lanzar, mirar y repetir

```bash
"$PY" "$H/pegador.py" "<trabajo>/tanda.json" --validar     # opcional: revisa la tanda sin abrir Flow
"$PY" "$H/pegador.py" "<trabajo>/tanda.json"               # SIEMPRE en segundo plano (run_in_background)
"$PY" "$H/pegador.py" "<trabajo>/tanda.json" P3A P7B       # repetir solo esos prompts
"$PY" "$H/hoja.py" --ultima "<trabajo>"                    # hoja con lo que trajo la última tanda → mirarla
```

El pegador abre Flow fuera de pantalla, sube cada referencia una sola vez, pega todos los prompts seguidos y baja cada imagen apenas llega. Abre sola la previsualización y dice su dirección (`previsualización: http://localhost:8794/?t=…`).
**Ese link se le pasa a la persona enseguida y con nombre**: `[Abrir la previsualización](http://localhost:8794/?t=…)`. Al hablar con la persona se dice «la previsualización», nunca «localhost» ni «tablero».

Tiempos medidos (23-11): abrir Flow ~15 s · cada referencia nueva ~9 s (una vez por trabajo) · cada prompt 1 a 3 s · las imágenes llegan 20 a 40 s después. **8 prompts con referencias, 16 imágenes: 91 s.** Repetir dos prompts: 54 s.

Cómo termina (última línea y código de salida):

| Código | Qué pasó | Qué se hace |
|---|---|---|
| 0 `LISTO` | Llegó todo | Revisar con la hoja y avisar |
| 1 `FALTAN` | Algún prompt no llegó (ya lo reintentó una vez) | Si el motivo dice `UNSAFE`, Flow lo rechazó por contenido: reescribir ese prompt. Si no, repetir con los ids que indica |
| 2 `SIN SESIÓN` | El perfil no está dentro de Flow | La persona entra: ver INSTALAR.md, paso 3. **Claude nunca escribe una clave** |
| 3 `CUENTA MARCADA` | Flow frenó el perfil por «actividad inusual» y no había perfil de repuesto libre. El pegador cortó al instante | **No insistir** (cada intento empeora la marca). Decirle a la persona a qué hora se puede seguir (lo dice el mensaje) y relanzar entonces los ids que faltan. Lo que ya llegó no se pierde |
| 4 `PERFIL EN USO` | Ya hay otro pegador con ese perfil | Esperar a que termine. Nunca dos pegadores con el mismo perfil |
| 5 `TANDA MAL ESCRITA` | Falta una referencia, un id repetido… | Corregir lo que lista y relanzar |
| 6 `FALTA INSTALAR` | El entorno no está | INSTALAR.md |

**Revisar antes de mostrar.** Mirar la hoja con REGLAS.md y el checklist de METODOLOGIA.md §8 en la mano (tamaño del producto contra las manos, cantidad de unidades contada, packaging 1:1, misma cara que la pola, lugar coherente): brazos y manos, etiqueta del producto (forma, texto, no espejada), lugar de clase media alta, luz, texto colado, que parezca grabado con un celular, que coincida con el plano. Lo que falla se repite ya, sin preguntar, con el prompt corregido. En un storyboard grande conviene además un subagente revisor al que se le da la hoja y REGLAS.md **sin** contarle qué se buscaba.

## 5 · La previsualización (lo que usa la persona)

Una página en su computadora, siempre en la misma dirección: **http://localhost:8794**. El inicio muestra todos sus trabajos; cada trabajo tiene las imágenes llegando en vivo y, si hay referencia, la vista **«Plano por plano»** (dentro del paso 1 · Imágenes) con cada plano al lado de sus candidatas.

Lo que la persona hace sola ahí, sin pasar por Claude (con un clic, o con el teclado sobre una imagen):

| Tecla | Qué hace |
|---|---|
| **E** (o ✓) | Elegir: se copia **al instante** a `aprobadas/` (si la saca, se borra la copia) |
| **T** | **Otra toma igual**: la previsualización vuelve a generar ese mismo prompt por su cuenta (junta las que se pidan seguidas en una sola tanda) |
| **X** | Descartar |
| **R** | Pedir un cambio: escribe qué cambiar. **Esto sí lo hace Claude** |
| ← → · **C** | Pasar · comparar con la referencia |

**No hay botón de guardar** (Jeis 25-11: lo mínimo de pasos): elegir ya deja la imagen en `aprobadas/`. La persona también
puede elegir hablando («me quedo con la 3, la 5 y la 8; a la 6 cambiale la mano»): marcarlo con `/api/seleccion` o
`seleccion.py` igual que si lo hubiera tocado ella.

Arriba de cada trabajo la previsualización muestra **dos pasos**: **1 · Imágenes** (elegir) y **2 · Videos** (los prompts
para copiar). No se bloquean: se va y se vuelve cuando quiera. Con la persona se habla de «el paso 2 · Videos».

Cuando la persona dice «listo» (no hace falta que copie nada):

```bash
"$PY" "$H/seleccion.py" "<trabajo>"             # qué marcó: elegidas, cambios pedidos (con su nota) y descartadas
"$PY" "$H/seleccion.py" "<trabajo>" --aplicar   # guarda las elegidas y anota los cambios pedidos en repetir.json
```

Por cada cambio de `repetir.json`: corregir ese prompt en la tanda según la nota, relanzar solo ese id y, cuando llegó, borrar `repetir.json`.

**Paso 2 · Videos (los prompts para copiar).** Cuando la persona dice «listo» con las imágenes elegidas, o pide «los prompts
de los clips», se arma `prompts.json` **solo con las de `aprobadas/`** (ver `recetas/prompts-video.md`) y el paso 2 se llena: los prompts agrupados, cada uno con su imagen, el botón **Copiar prompt**, **Copiar imagen** y **Marcar hecho**.
Es la forma de pasarle prompts a la persona para que genere a mano (los de video, o cualquier otro): **nunca se pegan
veinte prompts en el chat**. El link directo es el del trabajo con `&vista=prompts` al final.
Si un clip sale mal o la persona lo quiere distinto, lo dice en el chat («el H2, más seria»): se corrige **solo ese
prompt** en `prompts.json` con el mismo `id` y la pestaña lo marca sola como «Corregido · copialo de nuevo».
Para sumar a la previsualización una carpeta que no pasó por el pegador (o si no abre): `"$PY" "$H/tablero.py" "<carpeta>"`.

## 6 · Para que sea rápido

- Todo lo que se pueda en **una sola tanda**: abrir Flow cuesta 15 s cada vez.
- Las referencias se suben una vez por trabajo y quedan anotadas: repetir prompts no las vuelve a subir.
- Mientras el pegador corre, adelantar lo que sigue (la próxima tanda, la hoja, el mensaje para la persona).
- Dos variantes por prompt (`count: 2`) alcanzan. Más variantes = más espera y más riesgo de que Flow marque la cuenta.
- Las imágenes **no gastan créditos**. Los videos sí, y por eso no se generan desde esta skill.

## 7 · Para que Flow no marque la cuenta

Flow frena un perfil un rato cuando recibe mucho en poco tiempo. Pasó las dos veces igual (23-11): una tanda de 16 a 20
imágenes y **otra tanda a los 3 minutos**. La marca dura entre 15 minutos y más de una hora, y no cobra nada.

- **Ritmo de persona (2.4.0).** El pegador deja una pausa al azar de 6 a 12 s entre un prompt y el siguiente: pegar uno por
  segundo es lo que hace un robot, y la prueba del 24-11 (cuenta nueva, ~34 imágenes en 18 min pegando de a uno por segundo)
  terminó marcada. Con la pausa, cuatro tandas seguidas no marcaron. Cuesta unos 45 s a 1 min en una tanda de 14 prompts, y
  no se siente porque las imágenes llegan mientras se sigue pegando. La previsualización dice «con ritmo de persona». Se
  cambia con `"pausa": [min, max]` en `local/config.json` (`[0, 0]` la apaga). **No apagarla.**
- **Una tanda grande con todo, y después dejar descansar**: mientras la persona mira y elige, la cuenta se enfría. Lo que la dispara es encadenar tandas seguidas.
- Después de una tanda de más de 10 imágenes, esperar unos 10 minutos antes de la siguiente. Las repeticiones chicas (2 o 3 prompts) juntarlas en una sola.
- **Un perfil de repuesto ayuda**: si en `local/config.json` hay `"perfiles": ["trabajo", "trabajo2"]`, el pegador reparte las tandas entre los perfiles y, si Flow marca uno, sigue solo con el otro (probado el 23-11: terminó la tanda sin que nadie hiciera nada). Al marcado lo deja descansar 20 minutos, y más si lo vuelven a marcar. Cómo dejarlo listo: INSTALAR.md, «Un perfil de repuesto».
- **Pero el repuesto no reemplaza el descanso.** Flow también mira el uso total de la máquina: el mismo 23-11, con más de 100 imágenes en el día, al repuesto lo marcó a su tercer pedido. En un día de mucho uso, bajar el ritmo.
- Si termina en `CUENTA MARCADA`: no relanzar enseguida (el pegador igual se niega mientras los perfiles descansan y dice a qué hora se puede seguir). La previsualización también lo muestra, y las «otra toma» que se pidan quedan en cola y salen solas a esa hora.

## 8 · Si algo falla

| Síntoma | Qué hacer |
|---|---|
| El log dice `CARTEL de Flow` y no llega nada | Un aviso de Flow tapó el editor. El pegador lo cierra solo; si se repite, que la persona abra Flow una vez en ese perfil y acepte el aviso |
| `mención rápida … falló: camino lento` | Normal de vez en cuando: usa el camino lento y sigue |
| Una imagen sale con el producto de otro o con la persona de la referencia | La referencia de encuadre metió de más: aclarar «copiá SOLO el encuadre y la pose» o recortar el cuadro guía |
| Sale con franjas arriba y abajo | Una referencia no es 9:16: recortarla a 9:16 antes |
| La previsualización dice «Tanda cortada» | Se cerró el proceso. Relanzar la misma tanda: lo que ya llegó no se pierde |
| Cambió algo de Flow y nada anda | `"$PY" "$H/doctor.py" --prueba`. Si falla, avisarle a Jeis con el mensaje exacto |

## 9 · Adaptar la skill a cada uno

- **Lo propio va en `local/`** y una actualización nunca lo toca: `local/REGLAS.md` (reglas y gustos de esta máquina), `local/recetas/*.md` (recetas propias), `local/config.json` (`perfil` de Flow, `perfiles` de repuesto, `puerto` de la previsualización, `cache` para mudar las miniaturas a otro disco).
- Si la persona marca un error («salió con tres brazos», «se ve pobre»): sumarlo como fila en `local/REGLAS.md` en ese momento, para no repetirlo.
- Si esa regla le sirve a todo el equipo: decirle a la persona que se la pase a Jeis. Las reglas de la casa (REGLAS.md) las publica solo Jeis.
- **No editar los archivos de la skill ni hacer commit en esta carpeta.** Si alguien los edita igual, el actualizador guarda una copia en `local/respaldo/` antes de traer la versión nueva.
- Para Jeis (publicar una versión, sumar a un editor): [MANTENER.md](MANTENER.md).
