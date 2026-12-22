---
name: director-ascent
description: El proceso estándar de Ascent para pasar de un guion a imágenes y prompts de video con la misma calidad en todo el equipo (método de Alfred) - 1) entender el guion, el pedido y la referencia en una ficha, 2) el storyboard visual (POLA MADRE de la creadora, escenas UGC con el producto, b-roll, producto, antes y después, 3D, pizarra) con plantillas LOCK fijas, que el editor genera a mano en Flow copiando y pegando (o Claude en automático para los editores con experiencia), 3) los prompts de video formato ESCENA/B-ROLL/CTA listos para copiar en Flow. Todo se ve y se elige en el Centro de control de Ascent (una página en la computadora de la persona). Se instala sola en Windows y Mac y se actualiza sola. Usar cuando llegue un guion, una referencia o un pedido de imágenes, storyboard, creadora, polaroid, escenas, producto, antes y después, prompts de video o de clips, el centro de control, Flow, o instalar y actualizar estas herramientas.
---

# Director Ascent · el proceso de Ascent, igual para todos

Se llama con **`/director-ascent`** (o sola, cuando la persona pasa un guion, una referencia o pide imágenes).

Responder en español, corto y simple: la persona es editor, no programador. **Una cosa por vez**: decirle solo lo que
tiene que hacer ahora. Nunca pegar prompts largos en el chat: van al centro de control con un botón Copiar.

**Esta skill no genera videos.** Los clips los genera la persona a mano en Flow con los prompts que le deja la skill.
**La única excepción es el modo Google Vids, que está escondido:** solo si la persona dice «vamos con Google Vids», Claude genera los clips en Vids con la cuenta de ella → [recetas/vids.md](recetas/vids.md). Sin esa frase no se ofrece ni se nombra. **Prohibido generar videos con Higgsfield o con cualquier otra herramienta**, también en ese modo.

**REGLA Nº 1: el guion no se toca.** Va palabra por palabra en la ficha, los prompts y la tarjeta de voz. Nunca
agregar, sacar, resumir ni «mejorar» palabras; si algo parece mal, se le avisa al editor y se espera. Solo se cambia
lo que el editor pida explícitamente (REGLAS.md, «Regla Nº 1»).

## 0 · Al empezar (cada sesión, cada trabajo nuevo y cada paso)

```bash
SF="$HOME/.claude/skills/storyboard-flow"; H="$SF/herramientas"; PY="$(cat "$SF/local/python.txt" 2>/dev/null)"
"$PY" "$H/actualizar.py" --rapido
```

- Si `local/python.txt` no existe o el comando falla: la skill no está instalada. Seguir [INSTALAR.md](INSTALAR.md).
- Correr `actualizar.py --rapido` **también al arrancar cada trabajo nuevo y antes de cada paso** (ficha, imágenes,
  videos): tarda un segundo y busca como mucho cada 10 minutos. Así los arreglos le llegan al editor solos, sin que
  tenga que pedir nada.
- Si dice `ACTUALIZADA`: volver a leer este archivo y REGLAS.md **antes de seguir**, y contarle a la persona en una línea
  qué cambió.
- Si dice `REINSTALAR`: correr el instalador que indica y seguir.
- Leer entero [REGLAS.md](REGLAS.md) y `local/REGLAS.md` antes de escribir un solo prompt.
- **Reglas de la marca:** si el trabajo es de una marca con archivo en `marcas/` (Ramón Ramírez, MenLab, Nyxelia…) o en
  `local/marcas/`, leerlo en el paso 1. Sus reglas van **dentro del prompt de cada plano**, no solo en la ficha. Si el
  guion choca con una regla de la marca, el guion no se toca: se avisa y queda en las notas del editor.
- El **modo** de esta máquina: `"$PY" "$H/modo.py"` lo dice en una línea. **Mirarlo antes de cada paso** (la persona
  lo puede haber cambiado desde el centro de control). No se le pregunta: se usa el que está.

### Los modos (21-12 Jeis: cambiar de modo tiene que ser fácil)

| Modo | Imágenes (Flow) | La creadora (Higgsfield) | Videos | Comando |
|---|---|---|---|---|
| **Manual** («a mano») | la persona, con tarjetas | la persona, con tarjeta | a mano | `modo.py manual` |
| **Semimanual** («semi», «semiautomático») | **Claude solo** | la persona, con tarjeta | a mano | `modo.py semimanual` |
| **Automático** («auto», «todo») | **Claude solo** | Claude, con el conector | a mano | `modo.py todo` |

- La persona cambia de modo **de dos formas, cuando quiera, también a mitad de un trabajo**: tocando **A mano / Semi /
  Auto** arriba en el centro de control, o diciéndolo en el chat con cualquier palabra («pasemos a semi», «hacelo a
  mano», «ponelo en automático»). Claude corre el comando **sin preguntar nada** y le confirma en una línea.
- **Al cambiar con un trabajo empezado, lo que falta sigue con el modo nuevo, sin que lo pida**: a mano →
  `manual.py prompts "<tanda>" <ids que faltan>` y el link al paso «1 · Generar»; a semi o automático →
  `flow.py "<tanda>" <ids que faltan>`.
- `modo.py automatico` (a secas) pasa las imágenes a Flow y deja Higgsfield como estaba.

### La memoria del trabajo: `notas.md` (14-12 Jeis)

En un chat largo, Claude Code resume la conversación para poder seguir, y en el resumen se pierden detalles: una
corrección de calidad, el modelo que se venía usando, lo que ya se probó. Por eso **lo que se decide no puede vivir
solo en el chat**:

- **Apenas la persona corrige o decide algo, se anota** en `notas.md` de la carpeta del trabajo, una línea con la
  fecha: correcciones («se veían falsas: más reales, lugares de clase media alta»), elecciones («voz: la del C04»),
  lo que ya se probó y funcionó o no («videos con Omni 1.2 Flash a 360p, anda»), en qué va el trabajo
  («aprobadas H1-H3, faltan los B»). Lo que sirve para todos los trabajos de esta máquina, además en `local/REGLAS.md`.
- **Antes de cada paso, y siempre después de que el chat se resumió** (o si hay dudas de algo que «ya se habló»),
  volver a leer `ficha.md` y `notas.md` del trabajo y `local/REGLAS.md`. Nunca tratar como nuevo algo que ya está en
  las notas.
- Si el chat ya es muy largo (muchas tandas o varios trabajos), sugerirle a la persona seguir en un chat nuevo: con
  la carpeta y `notas.md`, el chat nuevo arranca sabiendo todo.
- **El gancho lo hace solo** (`herramientas/gancho.py`, lo instala `actualizar.py` en `~/.claude/settings.json`): en
  cada mensaje busca versión nueva y, si la skill cambió desde que ese chat la leyó, le llega al chat el aviso de
  releer SKILL.md y REGLAS.md; cuando el chat se resume, le llegan las notas del trabajo. **Cuando llegue ese aviso,
  hacerlo antes de responder**, sin que nadie lo pida. Nadie tiene que decirle nada al chat.

## 1 · El proceso (siempre en este orden, con una aprobación en cada paso)

| Paso | Qué hace Claude | Qué hace la persona | Receta |
|---|---|---|---|
| **1 · Entender** | Lee guion, pedido y referencia; arma la **ficha** (formato, persona, producto, planos) | La confirma o corrige | [entender.md](recetas/entender.md) |
| **2a · La creadora** | Si es nueva: la POLA MADRE (4 opciones) | Elige una | [plantillas.md](recetas/plantillas.md) §A |
| **2b · Storyboard** | Escribe un prompt por plano con las plantillas LOCK y los deja para generar | Genera, baja y elige (modo manual) o solo elige (modo flow) | [manual.md](recetas/manual.md) · §4 |
| **3 · Videos** | Arma los prompts de cada clip con su imagen | Los genera a mano en Flow | [prompts-video.md](recetas/prompts-video.md) |
| **4 · Revisar y entregar** | Revisa cada clip, compara otra vez con la referencia y arma la carpeta «PARA EL EDITOR» | Le pasa la voz en off si hace falta | [entrega.md](recetas/entrega.md) |
| **5 · Montaje** | — | Edita con la skill de edición de Ascent | — |

Nunca saltear el paso 1. Nunca pasar al siguiente sin la aprobación del anterior.

Otras recetas, para pedidos sueltos: [polaroid.md](recetas/polaroid.md) (creadoras) · [ugc.md](recetas/ugc.md) ·
[producto.md](recetas/producto.md) · [antes-despues.md](recetas/antes-despues.md) · [edicion.md](recetas/edicion.md)
(«cambiale solo esto») · [storyboard.md](recetas/storyboard.md) (análisis plano por plano de una referencia) ·
**[adaptacion-fiel.md](recetas/adaptacion-fiel.md) (la referencia es la base: adaptación muy bien hecha, plano por
plano CALCAR / ADAPTAR / REEMPLAZAR; UGC y animadas)**.
Si hay recetas propias en `local/recetas/`, mirarlas primero.

## 2 · La carpeta del trabajo

La que diga la persona; si no dice, una nueva `<cliente> <G#> <dd-mm>` donde esté trabajando. Ahí van: el guion, la
referencia, `producto.png` (foto real), `creadora.jpg` (la POLA MADRE elegida), `ficha.md`, `notas.md` (la memoria del
trabajo, ver §0), `tanda.json`, y salen
`sb/` (lo generado), `aprobadas/` (lo elegido), `tarjetas.json` (imágenes para generar a mano), `prompts.json`
(prompts de video), `videos/` (los clips, `<ID>.mp4`), `entrega.json` (para armar la carpeta del editor) y **«ABRIR CENTRO DE CONTROL.html»**: con doble clic abre el centro de control de ese trabajo.

## 3 · La tanda (`tanda.json`)

```json
{"titulo": "MenLab G12 · storyboard", "out": "sb", "count": 2, "aspecto": "9:16", "creadora": "creadora.jpg",
 "refs": ["creadora.jpg"],
 "prompts": [
  {"id": "H1", "plano": 1, "refs": ["creadora.jpg"], "text": "POLA H1 — …plantilla B de plantillas.md…"},
  {"id": "B1", "plano": 5, "refs": ["producto.png"], "text": "B-ROLL B1 — …plantilla C…"}
 ]}
```

- Un prompt por plano de la ficha, `id` = el del plano (H1, C1, B1, CTA) y **`"plano": n` SIEMPRE, con el número de
  orden en que se ve en el video** (1, 2, 3…; los hooks primero). De ese número sale el orden de todo: el centro de
  control, las tarjetas, la hoja y la generación. Opcional `"frase": "…"` con el pedazo del guion de ese plano (sale
  debajo de cada imagen en la hoja del storyboard).
- **TODO SE MUESTRA Y SE ENTREGA EN ORDEN (21-12 Jeis: «no puede estar dando desordenado el storyboard»).** Nunca por
  hora de llegada ni por abecedario. Si Claude nombra imágenes en el chat, también en el orden del video. Los prompts
  de video (`prompts.json`) se escriben en el orden en que se ven.
- Los prompts van en `"text"` con las **plantillas LOCK** de `plantillas.md`, sin reescribir las partes fijas.
- **Cada prompt lleva solo sus referencias**: la creadora primero, el producto después; nada que no salga en cuadro.
- `count`: 2 (se elige una). Las imágenes salen como `<id>_1.jpg`, `<id>_2.jpg` y nunca pisan una anterior.

## 4 · Generar las imágenes según el modo

**Modo `manual` (por defecto):** `"$PY" "$H/manual.py" prompts "<trabajo>/tanda.json"` → el paso «1 · Generar» del
centro de control (link con `&vista=tarjetas`), vista «Una por una»: un botón copia en orden las referencias y el
prompt, la persona genera en Flow y toca **Descargar** en la que le gustó: **entra sola a la tarjeta abierta**, guardada y
elegida (también puede arrastrarla). Todo el detalle y lo que se le dice: [recetas/manual.md](recetas/manual.md).

**Modo `flow` (automático):** `"$PY" "$H/flow.py" "<trabajo>/tanda.json"` en segundo plano. Abre Flow **visible** una
sola vez (que la persona no cierre esa ventana) y genera toda la tanda; ~45 s por plano, 2 variantes, gratis. Repetir
algunos: `flow.py tanda.json H3 B2`. Códigos: 0 listo · 1 faltan · 2 sin sesión (iniciar sesión:
`cuentas.py entrar <cuenta>`, ver abajo; **Claude nunca escribe una clave**) · 3 cuenta marcada (esperar 30-60 min, no
insistir) · 5 tanda mal escrita · 6 falta instalar · **7 no generó nada y gflow quedó viejo**: 1º
`"$PY" "$H/gflow_actualizar.py"` (instala el gflow más nuevo, un minuto) y repetir la tanda; 2º solo si con la nueva
tampoco genera, `gflow_actualizar.py --volver` y seguir a mano con `manual.py prompts`. Avisar a Jeis cómo salió ·
**8 no generó nada y gflow ya es el último**: no insistir, seguir a mano con `manual.py prompts` y avisar a Jeis ·
**9 ninguna cuenta libre** (todas descansando; si están generando otra tanda, espera sola hasta 20 min) · **10 Flow no abrió el inicio**: la
cuenta no tiene la sesión de Flow iniciada → `cuentas.py entrar <cuenta>` (ver abajo) y repetir · **11 es la POLA
MADRE**: va en Higgsfield.

**Resolutivo (21-12 Jeis): si el automático no puede, la persona sigue a mano en ese mismo mensaje.** Cuando `flow.py`
imprime «PARA SEGUIR A MANO YA: <link>» (códigos 3, 8, 9, o faltaron imágenes), ya dejó las tarjetas de lo que falta:
**darle ese link ahí mismo**, con una línea de qué pasó y la opción («Flow frenó la cuenta 30-60 min. Podés esperar,
o seguir ya a mano acá: [Abrir el centro de control](…)»). Nunca dejarla esperando ni preguntarle si quiere el link.

**Varias cuentas a la vez (14-12 Jeis):** con más de una cuenta de Google conectada, cada tanda se reparte entre las
cuentas libres y se generan en simultáneo (una ventana de Chrome por cuenta): con 4 cuentas salen 2 storyboards a la
vez. Una cuenta nunca hace dos tandas al mismo tiempo, y si una falla, lo suyo pasa solo a las que andan.
- **A la persona, cada cuenta se le nombra por su Gmail** («la cuenta maria@gmail.com»), nunca por el nombre interno
  ni por un nombre inventado (21-12 Jeis). Las herramientas ya lo imprimen así.
- **Cada tanda usa TODAS las cuentas libres.** Nunca pasar `--perfil` salvo que la persona pida una cuenta puntual
  (error del 21-12: se generaba todo con una sola cuenta teniendo varias conectadas). `flow.py` arranca diciendo
  «CUENTAS de esta tanda» y por qué no entra cada una de las otras: decírselo a la persona en una línea. Una cuenta
  que se suma mientras una tanda ya está corriendo entra recién en la tanda siguiente.
- **Dos tandas a la vez** (dos storyboards): la primera usa las cuentas libres; la segunda **espera sola** y arranca
  cuando se liberan. No hay que relanzarla ni pasarla a mano: decirle a la persona «está en cola, arranca sola».
- `"$PY" "$H/cuentas.py"` lista las cuentas (con su Gmail) y cómo está cada una (lista / falta iniciar sesión / generando / descansando).
- **Sumar una cuenta** («sumá esta otra cuenta», «quiero usar 4 cuentas»): `cuentas.py agregar` en segundo plano (el
  nombre interno lo pone solo). Donde un comando pide `<nombre>`, vale el Gmail.
  **Iniciar sesión** en una cuenta que ya está (no tiene sesión, se desconectó, Flow no la deja entrar):
  `cuentas.py entrar <nombre>` en segundo plano. Los dos abren Chrome solos: a la persona solo se le dice «se abrió
  Chrome, entrá con tu cuenta de Google» (la clave la escribe ella, Claude nunca); si Flow muestra «Crear con Google
  Flow», lo toca ella y acepta. Cuando termina, la cuenta queda lista y la tanda se repite.
- `cuentas.py usar <N>`: cuántas cuentas usa como mucho cada tanda (0 = todas). `flow.py ... --cuentas N` para una sola tanda.
- **Si `flow.py` termina con «AVISAR A LA PERSONA»** (aunque haya salido LISTO): decírselo siempre, en una línea por
  cuenta, con lo que hay que hacer («la cuenta maria no tiene la sesión iniciada: te abrí Chrome, entrá con esa cuenta»). Si
  hay que volver a conectarla, Claude corre el comando que indica y la persona entra con su cuenta.

**La POLA MADRE va SÍ O SÍ en Higgsfield (Soul)**: 0,12 créditos, el look más real →
[recetas/higgsfield.md](recetas/higgsfield.md). **Soul (Higgsfield) es SOLO para las madres** (21-12 Jeis): una POLA MADRE por cada persona nueva del video, y nada más.
Todo lo demás, también los planos de cuerpo sin cara, va en Flow. **También cuando hay que repetirla o
corregirla** (error del 20-12: al pedir repetirla, Claude la pasó a Flow sin preguntar). `flow.py` se niega a
generarla (código 11); solo va a Flow si la persona lo pide con sus palabras. Si `modo.py` dice «Higgsfield: a mano», van como tarjeta
con `"donde": "higgsfield"` (ver [recetas/manual.md](recetas/manual.md)). Si dice «conectado», **antes de generarlos, comprobar Higgsfield de verdad**
(error del 12-12: Claude dijo «Higgsfield está desconectado» sin probar, y estaba conectado con 1.000 créditos):
1. Si las herramientas de Higgsfield no están cargadas, cargarlas: `ToolSearch` con «higgsfield balance generate_image».
   Que no estén cargadas **no** quiere decir que esté desconectado. El panel «Conectores por reconectar» tampoco.
2. Llamar a `balance`. Plan pago y créditos → generar con Soul.
3. Solo si `balance` falla de verdad (o dice `free` / 0 créditos): **frenar y avisarle a la persona antes de generar
   nada** («Higgsfield no responde: ¿lo conectás o lo hago con Flow?») y esperar su respuesta. Nunca pasar a Flow por
   cuenta propia ni dar por desconectado algo que no se probó.

**El link al centro de control va SIEMPRE, sin que lo pidan** (error del 12-12: hubo que pedirlo). En el mismo
mensaje en que se lanza una generación, se arman tarjetas, llegan imágenes o se arman los prompts de video, va el link
directo a ese paso, con nombre:
`[Abrir el centro de control](http://localhost:8794/?t=…&vista=tarjetas|prompts)` (la herramienta lo imprime; si no,
`"$PY" "$H/tablero.py" "<trabajo>"`). Se llama «el centro de control», nunca «localhost», «tablero» ni «previsualización».
Recordarle también que en la carpeta del trabajo tiene «ABRIR CENTRO DE CONTROL.html» para volver cuando quiera.

**Siempre, después de generar:** armar la hoja (`"$PY" "$H/hoja.py" "<trabajo>/sb" "<trabajo>/hoja.jpg"`), mirarla con
REGLAS.md en la mano (manos, etiqueta legible y al derecho, lugar, luz, que no se vea el celular, **ni texto ni
subtítulos**) y repetir lo que falla **antes** de que la persona pierda tiempo.
**La hoja es para que revise Claude: a la persona no se le manda la hoja** (error del 20-12: se le dio «la hoja
completa» en vez del centro de control). La persona mira, elige y pide cambios en el centro de control, que ya está en
orden. Cuando el storyboard está aprobado: `"$PY" "$H/hoja.py" --storyboard "<trabajo>"` deja `STORYBOARD.jpg`, las
aprobadas en orden, numeradas y con su frase, para el editor.

## 5 · El centro de control (lo que usa la persona)

Una página en su computadora, siempre en la misma dirección: **http://localhost:8794**. El inicio muestra todos sus trabajos; cada trabajo tiene las imágenes llegando en vivo y, si hay referencia, la vista **«Plano por plano»** (dentro del paso 1 · Imágenes) con cada plano al lado de sus candidatas.

Lo que la persona hace sola ahí, sin pasar por Claude (con un clic, o con el teclado sobre una imagen):

| Tecla | Qué hace |
|---|---|
| **E** (o ✓) | Elegir: se copia **al instante** a `aprobadas/` (si la saca, se borra la copia) |
| **T** | **Otra toma igual**: en modo flow el centro de control la genera sola; en modo manual queda anotada en `otra_toma.json` y Claude la agrega a las tarjetas cuando la persona dice «listo» |
| **X** | Descartar |
| **R** | Pedir un cambio: escribe qué cambiar. **Esto sí lo hace Claude** |
| ← → · **C** | Pasar · comparar con la referencia |

**No hay botón de guardar** (Jeis 25-11: lo mínimo de pasos): elegir ya deja la imagen en `aprobadas/`. La persona también
puede elegir hablando («me quedo con la 3, la 5 y la 8; a la 6 cambiale la mano»): marcarlo con `/api/seleccion` o
`seleccion.py` igual que si lo hubiera tocado ella.

Arriba de cada trabajo el centro de control muestra **dos pasos**: **1 · Imágenes** (elegir) y **2 · Videos** (los prompts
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
Para sumar al centro de control cualquier carpeta (o si no abre): `"$PY" "$H/tablero.py" "<carpeta>"`.

## 6 · Si algo falla

| Síntoma | Qué hacer |
|---|---|
| Una imagen sale con el producto de otro o con la persona de la referencia | La referencia de encuadre metió de más: aclarar «copiá SOLO el encuadre y la pose» o recortar el cuadro guía |
| Sale con franjas arriba y abajo | Una referencia no es 9:16: recortarla a 9:16 antes |
| Sale con una interfaz de app (usuario, íconos) | Recortar arriba y abajo manteniendo 9:16 y sacar del prompt palabras como WhatsApp, Instagram o historia |
| Modo flow: una cuenta dice «Flow no le abrió el inicio» (código 10) | La cuenta no tiene la sesión de Flow iniciada: `cuentas.py entrar <cuenta>` en segundo plano, la persona entra con su cuenta (y toca «Crear con Google Flow» si sale) |
| Modo flow: no llega nada o dice `UNUSUAL_ACTIVITY` | Flow marcó la cuenta: esperar 30-60 min. Mientras, se puede seguir en modo manual con las tarjetas (`manual.py prompts`) |
| Cambió algo de Flow y nada anda | Avisarle a Jeis con el mensaje exacto. El modo manual sigue andando siempre |

## 7 · Adaptar la skill a cada uno

- **Lo propio va en `local/`** y una actualización nunca lo toca: `local/REGLAS.md` (reglas y gustos de esta máquina), `local/recetas/*.md` (recetas propias), `local/config.json` (`modo` manual/flow, `perfil` de Flow, `puerto` del centro de control, `cache` para mudar las miniaturas a otro disco).
- Si la persona marca un error («salió con tres brazos», «se ve pobre»): sumarlo como fila en `local/REGLAS.md` en ese momento, para no repetirlo.
- Si esa regla le sirve a todo el equipo: decirle a la persona que se la pase a Jeis. Las reglas de la casa (REGLAS.md) las publica solo Jeis.
- **No editar los archivos de la skill ni hacer commit en esta carpeta.** Si alguien los edita igual, el actualizador guarda una copia en `local/respaldo/` antes de traer la versión nueva.
- Para Jeis (publicar una versión, sumar a un editor): [MANTENER.md](MANTENER.md).
