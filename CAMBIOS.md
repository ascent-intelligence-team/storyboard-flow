# Cambios

Lo más nuevo arriba. Cada bloque es lo que ve el equipo cuando la skill se le actualiza.

## 3.4.2 · 22-12-2026

- **Los que hablan a cámara hablan fluido, ritmo de TikTok.** Segundos = palabras ÷ 3,5. `ritmo.py` lo comprueba antes de generar y Vids no deja pasar un clip que va a hablar lento. Lento solo si el guion lo pide.
- **Si no hay foto real del producto, se hace una:** dos fotos realistas a partir del render (de frente y en la mano), y esas son la referencia en todo el video. No se frena el trabajo esperando una foto.
- **Flow ya no acepta una tanda con el prompt vacío** (devolvía la referencia calcada).

## 3.4.1 · 22-12-2026

- **Regla nueva: ningún producto genérico en cuadro.** Latas, paquetes y frascos de al lado llevan una marca inventada con diseño de verdad; la comida va empaquetada. El paso a paso está en `producto.md`.
- **La foto del producto tiene que ser de verdad, no el render de la web.** Claude avisa si es un render y busca cuadros filmados.
- **Copiar la referencia en b-roll de producto:** se calca el cuadro y se cuentan los objetos. Antes de mostrar, `hoja.py --comparar` pone la referencia arriba y lo nuestro abajo.
- **Los segundos de los clips hablados salen del ritmo de la referencia**, y la revisión avisa si un clip habla lento.
- **Giro del producto al revés** (`"invertir": true`): el clip termina con la etiqueta bien.
- **Google Vids:** ya no vuelve a bajar los clips viejos que quedaron en la pestaña.
- **Antes de generar, se comparan los números del guion con la web** (ingredientes, días de garantía).

## 3.4.0 · 21-12-2026

- **Modo Google Vids (escondido).** Solo si decís «vamos con Google Vids», Claude genera los clips en Vids con tu cuenta, los baja y avisa cuáles faltan. La pestaña no se cierra hasta que diga TODO BAJADO. Los videos se generan solo en Vids: nunca con Higgsfield ni con otra herramienta.
- **Revisar los clips solo** (`revisar_clips.py`): medidas, segundos, lo que dice cada clip contra el guion y una hoja con 5 cuadros de cada uno.
- **La carpeta «PARA EL EDITOR» se arma sola** (`para_editor.py`): clips numerados en orden, ORDEN.txt y las notas.
- **Soul es solo para las madres**, una por cada persona nueva. Los planos de cuerpo sin cara ahora van en Flow.
- **Reglas por marca** en `marcas/` (Ramón Ramírez, MenLab, Nyxelia): se leen solo en los trabajos de esa marca y van dentro de cada prompt.
- **Dos tandas a la vez:** la segunda ya no falla por falta de cuenta; espera sola y arranca cuando se libera una.
- **Después de un chat largo**, también recupera las notas de los trabajos con subcarpetas (G1, G2, G3).
- **Reglas nuevas** (reporte de diciembre): el formato manda (una sola toma / voz en off / mixto); en un video de una sola toma todas las imágenes salen de una imagen base; listar lo que va encima del video; cómo pedirle personas a Soul; clips hablados (un gesto por clip, precios como se dicen, qué hacer si se come palabras).

## 3.3.9 · 21-12-2026

- El Gmail de cada cuenta se lee de lo que anota gflow al entrar: una cuenta que sí funcionaba aparecía «sin Gmail».

## 3.3.8 · 21-12-2026

- **El storyboard, siempre en orden.** El centro de control, las tarjetas, la hoja y la generación siguen el orden del video (el `"plano"` de la tanda), con el número adelante de cada imagen. Antes salían por hora de llegada. `hoja.py --storyboard` deja `STORYBOARD.jpg`: las aprobadas en orden, numeradas y con su frase.
- **Cambiar de modo, fácil.** Tres botones arriba en el centro de control (A mano / Semi / Auto) o decirlo en el chat con cualquier palabra. Al cambiar a mitad de un trabajo, lo que falta sigue con el modo nuevo.
- **Las cuentas, por su Gmail.** Nunca más nombres inventados. `cuentas.py agregar` ya no pide nombre y los comandos aceptan el Gmail.
- **Todas las cuentas a la vez, y lo dice.** Cada tanda arranca diciendo qué cuentas usa y por qué no entra cada una de las otras.
- **La creadora (POLA MADRE), solo en Higgsfield**, también al repetirla: `flow.py` se niega a generarla en Flow salvo que la persona lo pida.
- **Si el automático no puede, se sigue a mano en el momento:** deja las tarjetas de lo que falta y el link directo.
- **Reglas nuevas** (reporte Nyxelia G1-G3): con voz en off, un plano por pedazo de frase; la hoja no se le manda a la persona; imágenes con subtítulos copiados de la referencia; reflejos; mirar la web del producto; prompts de video (la acción arranca ya, ropa exacta, etiqueta quieta, sin esqueletos, números en palabras para la voz).

## 3.3.7 · 21-12-2026

- **La skill Editor IA también se actualiza sola.** Si la tenés instalada en una versión anterior a la 1.3.0, esta actualización la pone al día una vez (solo desde su repositorio oficial) y le deja su propio aviso automático. No hay que pedir nada. Si no la tenés, no cambia nada.

## 3.3.6 · 14-12-2026

- **G17, segundo error**: al corregir el creador obeso se pasó a uno marcado con abdominales, que rompía la identificación del guion. La regla ahora dice primero para qué está ese cuerpo en el guion: si es identificación, se mantiene el tipo de cuerpo sin lo que lo hace ver mal (grandote, panza moderada, sano y con energía); si es el resultado, se ve como lo que promete el producto. Ni obeso ni fitness.

## 3.3.5 · 14-12-2026

- **Reglas de Jeis del 12 y 14-12 que estaban solo en su máquina, ahora para todo el equipo** (solo las que no estaban): producto con la luz real de la escena (nunca pegado), productos de al lado con marca creíble (nunca genéricos), el frasco 3D exacto como referencia en escenas Pixar, composición 9:16 de borde a borde, casas vividas pero ordenadas, clips rechazados por «políticas» y dos mañas de Soul.

## 3.3.4 · 14-12-2026

- **Lecciones del incidente G17 (creador obeso)**: la persona que habla tiene que verse como el resultado que promete el producto (se calca el formato, se adapta el cuerpo); la ficha lo revisa y, si el guion describe otro cuerpo, se pregunta antes de generar; para corregir una cara elegida se edita esa imagen en vez de generar personas nuevas; Soul exagera el peso con «big/robust/heavy»; no se muestran imágenes con fallas visibles.

## 3.3.3 · 14-12-2026

- **Modo «semimanual»** (`modo.py semimanual`): las imágenes las genera Claude solo en Flow; la POLA MADRE (Higgsfield) y los videos, a mano con tarjetas. Alcanza con decirle al chat «pasemos a semimanual».

## 3.3.2 · 14-12-2026

- **La skill se actualiza y se acuerda sola en cada chat** (`gancho.py`): un gancho de Claude Code que `actualizar.py` deja puesto en cada máquina. En cada mensaje busca versión nueva; si la skill cambió desde que ese chat la leyó (aunque esté abierto desde ayer), el chat relee SKILL.md y REGLAS.md antes de responder. Cuando el chat se resume, le llegan las notas del trabajo (`notas.md`). Nadie tiene que pedirle nada al chat.
- **Cuentas: «iniciar sesión» lo abre Claude** (`cuentas.py entrar <cuenta>`): se abre Chrome, la persona entra con su cuenta y listo; `agregar` ya abre el inicio de sesión solo. Los avisos dicen «no tiene la sesión iniciada» en vez de «estrenar».

## 3.3.1 · 14-12-2026

- **La memoria del trabajo (`notas.md`)**: cada corrección o decisión se anota en la carpeta del trabajo y se vuelve a leer antes de cada paso y después de que el chat se resume. Así no se «olvida» lo que ya se habló.
- **ADAPTACIÓN FIEL** (`recetas/adaptacion-fiel.md`): la referencia es la base. Plano por plano: CALCAR si encaja, ADAPTAR si algo no encaja (producto, guion, contexto), REEMPLAZAR si no sirve, siempre con la misma estructura, ritmo, forma de grabar y estilo. UGC y animadas.
- `analizar_ref.py` deja además `frames/planoN_mov.jpg`: 4 cuadros de cada plano de punta a punta, para ver y copiar el movimiento.
- **Varias cuentas de Flow a la vez** (`cuentas.py`): la tanda se reparte entre las cuentas libres; dos tandas en paralelo se reparten las cuentas; si una cuenta falla, lo suyo pasa solo a las que andan. Las cuentas que nunca entraron a Flow se detectan (código 10) y se estrenan con `cuentas.py abrir`. Cuando una cuenta falla, al final avisa qué cuenta y qué hacer (volver a conectarla, estrenarla o esperar).

## 3.2.2 · 14-12-2026

- **Si Flow cambia y el automático deja de generar**: primero se actualiza gflow en esa máquina (`gflow_actualizar.py`) y se repite; seguir a mano es la última opción. Tiene vuelta atrás (`--volver`).
- **gflow 0.118.0** (probado: sesión y 2 imágenes, una con referencia).
- **Descargas: «Copia / Mueve»**: se puede elegir que lo que entra a la tarjeta se saque de la carpeta de descargas.

## 3.2.1 · 14-12-2026

- **Lo que se descarga de Flow entra solo a la tarjeta abierta** (en Flow no hay «copiar imagen»): el centro de control mira la carpeta Descargas —o la que se elija con «Cambiar carpeta»— mientras está abierta la vista «Una por una». «Quitar la última» deshace.
- **Director Ascent Manual ahora puede generar las IMÁGENES en automático** con la cuenta de Google de cada editor (Nano Banana es gratis). Arranca en manual; los videos siguen siempre a mano.

- **Control flotante sobre Flow:** el botón «Abrir Flow con el control flotante» abre Flow y deja un panel chico siempre encima, con el botón de copiar y la zona para pegar. Flow ya no desaparece al copiar. (Flow no se puede abrir dentro del centro de control: Google lo bloquea.)

## 3.2.0 · 13-12-2026

- **Generar a mano es mucho más rápido: vista «Una por una».** Un botón grande (o la barra espaciadora) te copia en orden lo que hay que pegar en Flow: las referencias y después el prompt.
- **La imagen que te gustó se pega en la tarjeta:** en Flow, clic derecho → «Copiar imagen», y en el centro de control Ctrl+V (o arrastrala). Queda guardada y elegida, y pasa sola a la siguiente. Ya no hace falta ir a Descargas.
- **«Abrir Flow al costado»:** Flow queda a la derecha y el centro de control a la izquierda, para no cambiar de ventana.
- En **Videos** también: copiás la imagen y el prompt, y si arrastrás el clip queda guardado en la carpeta «videos» con su nombre.
- Nueva **Director Ascent Manual**, para los que recién empiezan: lo mismo, todo a mano y sin modo automático.

## 3.1.1 · 13-12-2026

- **La misma voz en todos los clips:** la ficha ahora tiene una «ficha de voz fija», un párrafo largo con cómo suena la creadora (registro, timbre, acento, velocidad, actitud). Va pegada idéntica en cada clip. Con la descripción corta, la voz cambiaba de un clip a otro.
- **Que hable natural y rápido:** los prompts de los clips hablados ahora son iguales al que aprobó Jeis en MenLab G22. Van en lenguaje natural, sin bloques técnicos, con un bloque «CÓMO HABLA» y un NEGATIVE contra la voz lenta. Con el formato anterior la creadora hablaba lenta y como locutora.
- Primero se prueban 2 clips y vos escuchás si es la misma voz; recién ahí el resto.
- Si Flow frena un clip por «unsafe», se parte en dos clips con las mismas palabras.

## 3.1.0 · 12-12-2026

- **Voces más naturales en los videos:** la voz se describe al principio del prompt como habla una persona real (rápido, sin pausas, como contándole a un amigo). Antes, el formato técnico daba una voz robótica y lenta.
- **Los segundos de cada clip salen de las palabras** (palabras ÷ 3,3 + 1,2): así la creadora no estira la frase con pausas.
- **Acento según el país del cliente:** porteño para Argentina, madrileño castizo para España. La ficha lo anota.

## 3.0.9 · 12-12-2026

- **La previsualización ahora se llama «Centro de control».** En la carpeta de cada trabajo está «ABRIR CENTRO DE CONTROL.html».
- Claude te pasa **siempre** el link al centro de control cuando genera o arma prompts, sin que se lo pidas.

## 3.0.8 · 12-12-2026

- **Se actualiza sola mucho más seguido:** cada vez que usás la skill busca si hay mejoras (como mucho cada 10 minutos) y se las aplica sola. No tenés que pedir nada.

## 3.0.7 · 12-12-2026

- Claude ahora **comprueba** que Higgsfield esté conectado antes de hacer la creadora (antes podía darlo por desconectado sin probar y hacerla con Flow). Si de verdad no anda, te avisa y espera qué querés hacer.

## 3.0.6 · 12-12-2026

- **Cuadrícula** en «Generar en Flow» y en «Videos»: tarjetas chicas, varias por fila, todo a la vista. Con «Ver en lista» volvés a la lista.
- **Modo manual sin vueltas:** descargás las imágenes de Flow normalmente (quedan en Descargas) y cuando decís «listo», Claude las trae solas, las ubica en su plano y quedan elegidas. No hace falta el paso «Elegir» ni mover archivos.
- En cada tarjeta se ve la imagen que ya bajaste (marcada «bajada»).

## 3.0.5 · 12-12-2026

- **La previsualización es más clara:** ahora tiene 3 pasos separados: **1 · Generar en Flow** (las imágenes para hacer a mano), **2 · Elegir** y **3 · Videos**. Antes las tarjetas de imágenes aparecían mezcladas con los videos.
- **«Generar en Flow»** muestra una fila por imagen: las referencias para subir (un toque las copia), qué pasa en la escena, «Copiar prompt» y ✓. Arriba: «Abrir Flow» y «Abrir carpeta entrantes».
- **En la carpeta de cada trabajo** aparece «ABRIR PREVISUALIZACION.html»: doble clic y se abre ese trabajo.

## 3.0.4 · 12-12-2026

- **Vista compacta** en la pestaña de prompts: el botón «Vista compacta» deja cada tarjeta en una fila (miniatura, qué pasa, qué subir y los botones Copiar). Todo entra en pantalla para generar rápido sin bajar.
- Las tarjetas de imágenes dicen en el título qué pasa en la escena.

## 3.0.3 · 12-12-2026

- **El guion no se toca:** Claude copia el guion palabra por palabra en la ficha, los prompts y la voz. No agrega, no saca, no resume ni «mejora» nada. Si algo parece mal, te avisa y espera. Solo cambia lo que vos le pidas.

## 3.0.2 · 12-12-2026

- **Nuevo nombre: Director Ascent.** Se llama escribiendo **/director-ascent** en el chat. (El nombre viejo también sigue andando.)

## 3.0.1 · 12-12-2026

- **Elegís el modo:** decile a Claude «pasame a modo manual» (generás vos en Flow con las tarjetas) o «pasame a modo automático» (Claude genera solo en Flow). Si ya usabas el automático, seguís en automático.

## 3.0.0 · 12-12-2026

- **Proceso estándar de Ascent (método Alfred):** 1) entender el guion y la referencia en una ficha que confirmás, 2) storyboard visual, 3) prompts de video para Flow, 4) montaje. Siempre en ese orden.
- **Las imágenes las generás vos en Flow, copiando y pegando** las tarjetas que te deja la skill en la previsualización (con qué referencias subir). Las bajás a la carpeta «entrantes» y Claude las ubica solas en su plano. Simple y sin que nada se trabe.
- La creadora nueva y los planos sin cara los hace Claude con Higgsfield Soul, si tu Claude tiene Higgsfield conectado.
- Los editores con experiencia tienen un modo automático nuevo que genera en Flow solo (el viejo pegador dejó de andar con el Flow nuevo).
- **Plantillas LOCK fijas** para cada tipo de imagen y de clip (POLA MADRE, escenas con producto, b-roll, ESCENA con lip-sync porteño, B-ROLL, CTA): todos sacan la misma calidad.
- Nuevas reglas: casas de clase media alta / alta creíbles, nunca demacradas, cero texto en imágenes y videos, y cómo pedir selfies sin que aparezca el celular.

## 2.5.3 · 05-12-2026

- **Instalar es más fácil:** la skill ya no pide cuenta de GitHub ni invitación. Un editor nuevo pega un solo mensaje en Claude y listo. A los que ya la tienen no les cambia nada.

## 2.5.2 · 04-12-2026

- Se sacó la Metodología de Creativos Ganadores de la skill (había entrado en la 2.5.1). La skill vuelve a estar exactamente como en la 2.5.0. La metodología se le pasa a Claude pegándola al abrir el chat.

## 2.5.0 · 04-12-2026

- **Flow cambió su editor el 4-12 y la skill dejó de generar imágenes** (el error decía `waiting for locator("[role='menuitem']")`). Ahora usa gflow 0.114, que entiende el editor nuevo. Probado: tandas con y sin referencias, el doctor y el análisis de referencias.
- Al actualizarse, la skill pide **correr el instalador una vez** (2 a 5 minutos). Lo hace Claude solo: la previsualización se cierra y se vuelve a abrir.
- **No actualizar gflow a mano** con `uv tool upgrade` ni `uv tool install --force`: borra la transcripción y, con la previsualización abierta, deja el entorno a medio borrar. Si ya pasó, el instalador lo repara.

## 2.4.1 · 25-11-2026

- La skill se mudó a la organización de Ascent en GitHub (`ascent-intelligence-team`). No hay que hacer nada: la dirección vieja sigue andando y la actualización cambia sola a la nueva.

## 2.4.0 · 25-11-2026

- **Flow ya no marca la cuenta tan fácil:** el pegador deja una pausa corta al azar entre un prompt y otro, como una persona. La tanda tarda casi lo mismo porque las imágenes van llegando mientras pega. La Previsualización dice «con ritmo de persona».
- Arreglado: dos prompts con el mismo texto y distinta foto (por ejemplo, el mismo cambio a dos fotos) se mezclaban y uno figuraba «no llegó».
- Reglas nuevas: el cierre con el producto se graba como UGC (nada de foto de stock); el b-roll como foto común de celular, no de catálogo; si una persona sale cansada, se genera de nuevo en vez de editarla.
- Prompts de video: qué hacer cuando Flow rechaza un clip por «políticas», y el modelo bien a la vista (sin voz → Veo 3.1 Lite).

## 2.3.2 · 24-11-2026

- Textos: la vista que compara cada imagen con su plano de la referencia se llama «Plano por plano» en todos lados, igual que el botón de la Previsualización.

## 2.3.1 · 24-11-2026

- Al analizar una referencia, ahora reconoce sola el idioma del video. Antes daba por hecho que era en español y, con referencias en inglés, lo que decía cada plano salía mal escrito.

## 2.3.0 · 24-11-2026

- **Menos pasos:** tocás ✓ (o E) en las imágenes que van y quedan guardadas solas en la carpeta `aprobadas`. Ya no hay botón «Guardar elegidas». Si la sacás, sale de la carpeta.
- También podés elegir hablando con Claude: «me quedo con la 3, la 5 y la 8».
- La Previsualización ahora tiene **dos pasos** arriba de cada trabajo: **1 · Imágenes** (elegir) y **2 · Videos** (los prompts para copiar y pegar en Flow). Vas y volvés cuando quieras.
- Los prompts de los clips se arman solo con las imágenes que elegiste.
- La lista de trabajos ya no pierde uno si el disco o la carpeta no se ve un momento.

## 2.2.1 · 24-11-2026

- **Si un clip sale mal o lo querés distinto**, decile a Claude cuál y qué cambiar («el H2, más seria»): corrige solo ese prompt y en «Prompts para copiar» aparece marcado **«Corregido · copialo de nuevo»**, sin recargar la página. Si lo tenías como hecho, vuelve a quedar pendiente.
- La pestaña lo explica arriba, y cada grupo avisa cuántos prompts corregidos tiene.
- Al armar los prompts, Claude ahora revisa solo que no haya códigos repetidos ni imágenes que falten.
- Instalación: si GitHub no abre la ventana para entrar (pasa en Mac), se entra por el navegador con un código.

## 2.2.0 · 23-11-2026

- **La skill queda solo de imágenes.** Los videos se siguen generando a mano: la generación automática de video ya no viene en la skill.
- **Pestaña nueva «Prompts para copiar»**: pedile a Claude «dame los prompts de los clips» y te los deja agrupados en la Previsualización, cada uno con su imagen y los botones Copiar prompt, Copiar imagen y Marcar hecho. Se acabaron los veinte prompts pegados en el chat.
- La Previsualización muestra solo imágenes (los clips ya no aparecen mezclados).
- En la imagen en grande, «Ver el prompt» ahora tiene «Copiar este prompt».

## 2.1.0 · 23-11-2026

- **El tablero ahora es la Previsualización**: abre en un inicio con todos tus trabajos (cada uno con su portada) y se le puede cambiar el nombre a cada trabajo o sacarlo de la lista.
- **Más cosas sin pasar por Claude**: «Otra toma igual» (T) vuelve a generar una imagen desde la misma página, y «Guardar elegidas» las copia a la carpeta `aprobadas`. Pedir un cambio (R) sigue siendo para Claude.
- **Ya no muestra avisos viejos**: si Flow frenó la cuenta, dice a qué hora se puede seguir, y después el aviso desaparece.
- **Mac**: el instalador y las herramientas quedaron preparados para Mac. Claude detecta solo si es Windows o Mac.
- Arreglos: las marcas hechas muy rápido ya no se pisan; el instalador nunca crea un segundo entorno ni recrea uno que ya anda; las miniaturas se limpian solas.

## 2.0.0 · 23-11-2026

- **Ahora es la skill de TODAS las imágenes**: polaroids, storyboard, escenas UGC, producto, antes y después y ediciones. Cada pedido tiene su receta en `recetas/`.
- **Pegador mucho más rápido**: pegar un prompt con dos referencias pasó de unos 20 s a 3 s. Las referencias se suben una sola vez por trabajo.
- **Sin esperas inútiles**: si Flow marca la cuenta, corta al instante (antes seguía 8 minutos) y, si hay un perfil de repuesto, **sigue solo con ese** y termina la tanda. Lo que no llega se reintenta solo una vez. Una imagen nueva nunca pisa una anterior.
- **Tablero nuevo de Ascent** en http://localhost:8794: todos los trabajos en un lugar, imágenes en vivo, vista Storyboard plano por plano, y se elige con E / R / X. Claude lee lo marcado sin que copies nada.
- **Instalación de cero en un paso** (solo hace falta Chrome) y **actualización sola** al empezar cada sesión. Lo que cada uno adapta va en `local/` y no se pierde.

## 1.1.0 · 21-11-2026

- El pegador de video ya no paga dos veces un clip que Flow «no confirmó».
- Reglas nuevas: tamaño real del frasco, la mano de la creadora, el trucho distinguible, el unboxing con sobre negro.

## 1.0.0 · 20-11-2026

- Primera versión: analista de referencia, pegador de imágenes y de video, tablero en vivo, instalador y actualizador.
