---
name: director-ascent-manual
description: Director Ascent Manual - el proceso estándar de Ascent para pasar de un guion a imágenes y prompts de video con la misma calidad en todo el equipo (método de Alfred), para los editores del equipo - a mano por defecto, con las imágenes en automático como opción (con la cuenta de Google de cada uno) y los videos siempre a mano - 1) entender el guion, el pedido y la referencia en una ficha, 2) el storyboard (POLA MADRE de la creadora en Higgsfield Soul, escenas UGC con el producto, b-roll, producto, antes y después, 3D, pizarra) con plantillas LOCK fijas, que el editor genera en Flow copiando y pegando desde el Centro de control, 3) los prompts de video formato ESCENA/B-ROLL/CTA listos para copiar en Flow. Claude nunca genera videos: da todo listo para copiar y pegar. Se instala sola en Windows y Mac y se actualiza sola. Usar cuando llegue un guion, una referencia o un pedido de imágenes, storyboard, creadora, polaroid, escenas, producto, antes y después, prompts de video o de clips, el centro de control, Flow, Higgsfield, o instalar y actualizar estas herramientas.
---

# Director Ascent Manual · el proceso de Ascent, a mano

Se llama con **`/director-ascent-manual`** (o sola, cuando la persona pasa un guion, una referencia o pide imágenes).

Es la versión del equipo. Arranca **a mano**: Claude escribe todo (ficha, prompts de imagen, prompts de video) y lo
deja en el **centro de control**, donde la persona copia, pega en Flow (o en Higgsfield), genera y descarga lo que le
gustó (entra solo a su tarjeta).

**Imágenes en automático (opcional, 14-12 Jeis):** generar imágenes en Flow con Nano Banana es gratis con cualquier
cuenta de Google, así que cada editor puede conectar **su propia cuenta** y dejar que Claude genere las imágenes solo.
Jeis no da acceso a ninguna cuenta. **Los videos, siempre a mano.**

Responder en español, corto y simple: la persona es editor, no programador. **Una cosa por vez**: decirle solo lo que
tiene que hacer ahora. Nunca pegar prompts largos en el chat: van al centro de control con un botón Copiar.

**Esta skill nunca genera videos**, ni con Flow ni con Higgsfield: siempre son tarjetas para copiar.
**La única excepción es el modo Google Vids, que está escondido:** solo si la persona dice «vamos con Google Vids», Claude genera los clips en Vids con la cuenta de ella → [recetas/vids.md](recetas/vids.md). Sin esa frase no se ofrece ni se nombra. **Prohibido generar videos con Higgsfield o con cualquier otra herramienta**, también en ese modo.
 Las imágenes las
genera Claude solo únicamente si `modo.py` dice «automático» (ver §4b). Si la persona pide «generá las imágenes vos» y
está en manual: ofrecerle pasar a automático con su cuenta (§4b). Higgsfield, solo si lo conectó y pidió usarlo (§4).

**REGLA Nº 1: el guion no se toca.** Va palabra por palabra en la ficha, los prompts y la tarjeta de voz. Nunca
agregar, sacar, resumir ni «mejorar» palabras; si algo parece mal, se le avisa al editor y se espera. Solo se cambia
lo que el editor pida explícitamente (REGLAS.md, «Regla Nº 1»).

## 0 · Al empezar (cada sesión, cada trabajo nuevo y cada paso)

```bash
SF="$HOME/.claude/skills/director-ascent-manual"; H="$SF/herramientas"; PY="$(cat "$SF/local/python.txt" 2>/dev/null)"
"$PY" "$H/actualizar.py" --rapido
```

- Si `local/python.txt` no existe o el comando falla: la skill no está instalada. Seguir [INSTALAR.md](INSTALAR.md).
- Correr `actualizar.py --rapido` **también al arrancar cada trabajo nuevo y antes de cada paso** (ficha, imágenes,
  videos): tarda un segundo y busca como mucho cada 10 minutos.
- Si dice `ACTUALIZADA`: volver a leer este archivo y REGLAS.md **antes de seguir**, y contarle en una línea qué cambió.
- Si dice `REINSTALAR`: correr el instalador que indica y seguir.
- Leer entero [REGLAS.md](REGLAS.md) y `local/REGLAS.md` antes de escribir un solo prompt.
- **Reglas de la marca:** si el trabajo es de una marca con archivo en `marcas/` (Ramón Ramírez, MenLab, Nyxelia…) o en
  `local/marcas/`, leerlo en el paso 1. Sus reglas van **dentro del prompt de cada plano**, no solo en la ficha. Si el
  guion choca con una regla de la marca, el guion no se toca: se avisa y queda en las notas del editor.
- `"$PY" "$H/modo.py"` dice el modo de esta máquina en una línea. **Mirarlo antes de cada paso** (la persona lo
  puede haber cambiado desde el centro de control).

### Los modos (21-12 Jeis: cambiar de modo tiene que ser fácil)

| Modo | Imágenes (Flow) | La creadora (Higgsfield) | Videos | Comando |
|---|---|---|---|---|
| **Manual** («a mano», como arranca) | la persona, con tarjetas | la persona, con tarjeta | a mano | `modo.py manual` |
| **Semimanual** («semi», «semiautomático», «automático») | **Claude solo**, con la cuenta de Google de la persona | la persona, con tarjeta | a mano | `modo.py semimanual` |

- La persona cambia de modo **de dos formas, cuando quiera, también a mitad de un trabajo**: tocando **A mano / Semi**
  arriba en el centro de control, o diciéndolo en el chat con cualquier palabra («pasemos a semi», «hacelo a mano»).
  Claude corre el comando **sin preguntar nada** y le confirma en una línea. La primera vez en semimanual, ver §4b.
- **Al cambiar con un trabajo empezado, lo que falta sigue con el modo nuevo, sin que lo pida**: a mano →
  `manual.py prompts "<tanda>" <ids que faltan>` y el link al paso «1 · Generar»; a semimanual →
  `flow.py "<tanda>" <ids que faltan>`.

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
| **1 · Entender** | Lee guion, pedido y referencia; arma la **ficha** (formato, persona, producto, planos, ficha de voz) | La confirma o corrige | [entender.md](recetas/entender.md) |
| **2a · La creadora** | Si es nueva: el prompt de la POLA MADRE, como tarjeta para Higgsfield Soul | La genera, pega la elegida en la tarjeta | [plantillas.md](recetas/plantillas.md) §A · [manual.md](recetas/manual.md) |
| **2b · Storyboard** | Un prompt por plano con las plantillas LOCK, como tarjetas | Genera en Flow y pega la que le gustó en cada tarjeta | [manual.md](recetas/manual.md) |
| **3 · Videos** | Los prompts de cada clip con su imagen | Los genera en Flow | [prompts-video.md](recetas/prompts-video.md) |
| **4 · Revisar y entregar** | Revisa cada clip, compara otra vez con la referencia y arma la carpeta «PARA EL EDITOR» | Le pasa la voz en off si hace falta | [entrega.md](recetas/entrega.md) |
| **5 · Montaje** | — | Edita con la skill de edición de Ascent | — |

Nunca saltear el paso 1. Nunca pasar al siguiente sin la aprobación del anterior.

Otras recetas, para pedidos sueltos: [polaroid.md](recetas/polaroid.md) (creadoras) · [ugc.md](recetas/ugc.md) ·
[producto.md](recetas/producto.md) · [antes-despues.md](recetas/antes-despues.md) · [edicion.md](recetas/edicion.md)
(«cambiale solo esto») · [storyboard.md](recetas/storyboard.md) (análisis plano por plano de una referencia) ·
**[adaptacion-fiel.md](recetas/adaptacion-fiel.md) (la referencia es la base: adaptación muy bien hecha, plano por
plano CALCAR / ADAPTAR / REEMPLAZAR; UGC y animadas)**.
Si hay recetas propias en `local/recetas/`, mirarlas primero. Donde una receta diga «modo flow», «flow.py» o
«pegador», no aplica en esta versión: siempre se hace con tarjetas.

## 2 · La carpeta del trabajo

La que diga la persona; si no dice, una nueva `<cliente> <G#> <dd-mm>` donde esté trabajando. Ahí van: el guion, la
referencia, `producto.png` (foto real), `creadora.jpg` (la POLA MADRE elegida), `ficha.md`, `tanda.json`, y salen
`sb/` (lo que la persona trajo), `aprobadas/` (lo elegido), `tarjetas.json` (imágenes para generar), `prompts.json`
(prompts de video), `videos/` (los clips que soltó) y **«ABRIR CENTRO DE CONTROL.html»**: con doble clic abre el
centro de control de ese trabajo.

## 3 · La tanda (`tanda.json`)

```json
{"titulo": "MenLab G12 · storyboard", "out": "sb", "aspecto": "9:16", "creadora": "creadora.jpg",
 "prompts": [
  {"id": "H1", "plano": 1, "refs": ["creadora.jpg"], "text": "POLA H1 — …plantilla B de plantillas.md…"},
  {"id": "B1", "plano": 5, "refs": ["producto.png"], "text": "B-ROLL B1 — …plantilla C…"}
 ]}
```

- Un prompt por plano de la ficha, `id` = el del plano (H1, C1, B1, CTA) y **`"plano": n` SIEMPRE, con el número de
  orden en que se ve en el video** (1, 2, 3…; los hooks primero). De ese número sale el orden de todo: el centro de
  control, las tarjetas, la hoja y la generación. Opcional `"frase": "…"` con el pedazo del guion de ese plano.
- **TODO SE MUESTRA Y SE ENTREGA EN ORDEN (21-12 Jeis: «no puede estar dando desordenado el storyboard»).** Nunca por
  hora de llegada ni por abecedario. Si Claude nombra imágenes en el chat, también en el orden del video. Los prompts
  de video (`prompts.json`) se escriben en el orden en que se ven.
- Los prompts van en `"text"` con las **plantillas LOCK** de `plantillas.md`, sin reescribir las partes fijas.
- **Cada prompt lleva solo sus referencias**: la creadora primero, el producto después; nada que no salga en cuadro.
- La POLA MADRE lleva `"donde": "higgsfield"` y ninguna referencia. **Soul es solo para las madres** (una por cada
  persona nueva del video); todo lo demás, también los planos de cuerpo sin cara, va en Flow.

## 4 · Las tarjetas (siempre a mano)

`"$PY" "$H/manual.py" prompts "<trabajo>/tanda.json"` → el paso «1 · Generar» del centro de control. Todo el
detalle y lo que se le dice a la persona: [recetas/manual.md](recetas/manual.md).

**La creadora nueva va primero y sola**: una tanda con solo la POLA MADRE (`"donde": "higgsfield"`), la persona la
genera en Higgsfield → Soul y pega la elegida en la tarjeta; esa imagen se copia como `creadora.jpg` y **recién
ahí** se escribe el resto de la tanda.
**La POLA MADRE va SÍ O SÍ en Higgsfield, también cuando hay que repetirla o corregirla** (error del 20-12: al pedir
repetirla, Claude la pasó a Flow sin preguntar). `flow.py` se niega a generarla (código 11); solo va a Flow si la
persona lo pide con sus palabras.

**Higgsfield conectado (opcional):** si la persona conectó el conector de Higgsfield y pide que Claude genere la
creadora, `modo.py higgsfield conectado` y seguir [recetas/higgsfield.md](recetas/higgsfield.md). Antes de generar,
comprobarlo de verdad: cargar las herramientas (`ToolSearch` «higgsfield balance generate_image») y llamar a
`balance`. Si falla, frenar y preguntarle; nunca darlo por desconectado sin probar. **Nunca generar videos con
Higgsfield.**

**El link al centro de control va SIEMPRE, sin que lo pidan.** En el mismo mensaje en que se arman tarjetas o
prompts de video, va el link directo a ese paso, con nombre:
`[Abrir el centro de control](http://localhost:8794/?t=…&vista=tarjetas|prompts)` (la herramienta lo imprime; si no,
`"$PY" "$H/tablero.py" "<trabajo>"`). Se llama «el centro de control», nunca «localhost», «tablero» ni «previsualización».
Recordarle también que en la carpeta del trabajo tiene «ABRIR CENTRO DE CONTROL.html».

**Cuando la persona dice «listo»:** armar la hoja (`"$PY" "$H/hoja.py" "<trabajo>/sb" "<trabajo>/hoja.jpg"`), mirarla con
REGLAS.md en la mano (manos, etiqueta legible y al derecho, lugar, luz, que no se vea el celular, **ni texto ni
subtítulos**) y, si algo falla, corregir ese prompt y decirle cuál regenerar.
**La hoja es para que revise Claude: a la persona no se le manda la hoja** (error del 20-12). La persona mira, elige y
pide cambios en el centro de control, que ya está en orden. Con el storyboard aprobado:
`"$PY" "$H/hoja.py" --storyboard "<trabajo>"` deja `STORYBOARD.jpg` (las aprobadas en orden, numeradas) para editar.

## 5 · El centro de control (lo que usa la persona)

Una página en su computadora: **http://localhost:8794**. Arriba de cada trabajo, dos pasos: **1 · Generar** y
**2 · Videos**. Los dos con la vista **«Una por una»**:

- Un botón grande (o la barra espaciadora) copia en orden lo que hay que pegar: las referencias, después el prompt.
- «Abrir Flow con el control flotante» abre Flow y deja un panel chico siempre encima (botón de copiar y zona para pegar): la persona no cambia de ventana.
- La imagen que le gustó: toca **Descargar** en Flow y **entra sola a la tarjeta abierta** (el centro de control mira
  la carpeta Descargas; «Cambiar carpeta» elige otra; «Quitar la última» deshace). También puede arrastrarla.
  Queda guardada en `sb/` y **elegida** (copia en `aprobadas/`).
- En Videos, el clip que descarga queda solo en `videos/<ID>.mp4`.

## 4b · Imágenes en automático (opcional)

Solo si la persona lo pide o ya hizo un par de trabajos a mano sin problemas. Es el modo **semimanual** («pasemos a
semimanual»): las imágenes las genera Claude solo en Flow; la POLA MADRE (Higgsfield) y los videos siguen a mano.

1. `"$PY" "$H/modo.py" semimanual` (o la persona toca «Semi» en el centro de control)
2. `"$PY" "$H/doctor.py" --sesion` → si falta iniciar sesión: `"$PY" "$H/cuentas.py" entrar <perfil>` en segundo
   plano; se abre Chrome y la persona entra con **su** cuenta de Google. Claude nunca escribe una clave.
3. Desde ahí, las tandas de imágenes van con `"$PY" "$H/flow.py" "<trabajo>/tanda.json"` en segundo plano (abre Flow
   visible una vez; que no cierre esa ventana). Códigos: 0 listo · 1 faltan (repetir esos) · 2 sin sesión · 3 cuenta
   marcada (esperar 30-60 min, no insistir) · 7 y 8 no generó nada · 9 ninguna cuenta libre · 10 la cuenta no tiene
   la sesión de Flow iniciada (`cuentas.py entrar <cuenta>` y repetir) · 11 es la POLA MADRE: va en Higgsfield.
   **Resolutivo (21-12 Jeis): si el automático no puede, la persona sigue a mano en ese mismo mensaje.** Cuando
   `flow.py` imprime «PARA SEGUIR A MANO YA: <link>» (códigos 3, 8, 9, o faltaron imágenes), ya dejó las tarjetas de
   lo que falta: **darle ese link ahí mismo**, con una línea de qué pasó («Flow frenó la cuenta 30-60 min. Podés
   esperar, o seguir ya a mano acá: [Abrir el centro de control](…)»). Nunca dejarla esperando.
4. **Si sale 7 (gflow quedó viejo), primero se actualiza gflow:** decirle «Flow cambió; actualizo la herramienta, es
   un minuto», correr `"$PY" "$H/gflow_actualizar.py"` y repetir la tanda. **Solo si con la nueva tampoco genera** (o
   sale 8): `gflow_actualizar.py --volver`, decirle «seguimos a mano mientras Jeis lo arregla», correr
   `manual.py prompts` con esa misma tanda y pedirle que le avise a Jeis. Para dejarlo en manual: `modo.py manual`.
5. La POLA MADRE sigue yendo por Higgsfield (§4), y los videos siempre con tarjetas.

**Varias cuentas a la vez (14-12 Jeis):** con más de una cuenta de Google conectada, cada tanda se reparte entre las
cuentas libres y se generan en simultáneo (una ventana de Chrome por cuenta): con 4 cuentas salen 2 storyboards a la
vez. Una cuenta nunca hace dos tandas al mismo tiempo, y si una falla, lo suyo pasa solo a las que andan.
- **A la persona, cada cuenta se le nombra por su Gmail** («la cuenta maria@gmail.com»), nunca por el nombre interno
  ni por un nombre inventado (21-12 Jeis). Las herramientas ya lo imprimen así.
- **Cada tanda usa TODAS las cuentas libres.** Nunca pasar `--perfil` salvo que la persona pida una cuenta puntual
  (error del 21-12: se generaba todo con una sola cuenta teniendo varias conectadas). `flow.py` arranca diciendo
  «CUENTAS de esta tanda» y por qué no entra cada una de las otras: decírselo a la persona en una línea. Una cuenta
  que se suma mientras una tanda ya está corriendo entra recién en la tanda siguiente.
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
- «Ver todas» muestra la cuadrícula de tarjetas.

Si un prompt sale mal o la persona lo quiere distinto, lo dice en el chat («el H2, más seria»): se corrige **solo ese
prompt** con el mismo `id` y la tarjeta se marca sola «Corregido · copialo de nuevo».

Los prompts de video: cuando la persona tiene las imágenes y pide «los prompts de los clips», se arma `prompts.json`
**solo con las de `aprobadas/`** (ver `recetas/prompts-video.md`). Primero **2 clips de prueba**; si la voz suena
igual en los dos, recién ahí el resto.

## 6 · Si algo falla

| Síntoma | Qué hacer |
|---|---|
| El botón no copia la imagen | El centro de control abre la carpeta con la imagen: que la arrastre a Flow |
| Descargó y no entró a la tarjeta | Mirar abajo de la zona qué carpeta está mirando («Cambiar carpeta») y que diga «Lo que descargues entra solo». O arrastrarla |
| Entró una imagen que no era | «Quitar la última» |
| El automático no genera (código 7) | 1º `gflow_actualizar.py` y repetir. 2º si tampoco: `--volver`, a mano con `manual.py prompts`, avisar a Jeis |
| Descargas se llena de archivos | En la barra de descargas, pasar de «Copia» a «Mueve» |
| Una imagen sale con el producto de otro o con la persona de la referencia | Aclarar «copiá SOLO el encuadre y la pose» o recortar el cuadro guía |
| Sale con franjas arriba y abajo | Una referencia no es 9:16: recortarla a 9:16 antes |
| Sale con una interfaz de app (usuario, íconos) | Recortar arriba y abajo manteniendo 9:16 y sacar del prompt palabras como WhatsApp, Instagram o historia |
| Cambió algo de Flow y nada anda | Avisarle a Jeis con el mensaje exacto |

## 7 · Adaptar la skill a cada uno

- **Lo propio va en `local/`** y una actualización nunca lo toca: `local/REGLAS.md`, `local/recetas/*.md`, `local/config.json`.
- Si la persona marca un error («salió con tres brazos», «se ve pobre»): sumarlo como fila en `local/REGLAS.md` en ese momento.
- Si esa regla le sirve a todo el equipo: decirle que se la pase a Jeis. Las reglas de la casa las publica solo Jeis.
- **No editar los archivos de la skill ni hacer commit en esta carpeta.**
