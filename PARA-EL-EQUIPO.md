# Imágenes con Claude · guía para el equipo de Ascent

Con esto le pedís a Claude todas las imágenes de un video (la creadora, el storyboard, escenas con el producto,
antes y después) y te llegan en minutos, sin hacerlas a mano en Flow. Funciona en Windows y en Mac.

## Antes de instalar (una sola vez)

1. **Claude Code** instalado y con tu sesión iniciada: es la app de escritorio de Claude (claude.ai/download), pestaña «Code». Necesita un plan pago de Claude.
2. **Google Chrome** (en Mac, en la carpeta Aplicaciones).
3. **Tu acceso a la skill:**
   - Creá una cuenta en github.com con tu correo (es gratis).
   - Mandale a Jeis tu **nombre de usuario de GitHub** (o ese correo).
   - Jeis te invita y te llega un mail de GitHub («invited you to join the ascent-intelligence-team organization»): **aceptalo**.
4. **La cuenta de Google para Flow** que te indique Jeis.

## Instalar (5 minutos)

Abrí la app de Claude, entrá a la pestaña «Code», elegí cualquier carpeta (por ejemplo, la de tus videos) y pegale
este mensaje tal cual:

> Instalá la skill de imágenes de Ascent. Cloná https://github.com/ascent-intelligence-team/storyboard-flow en la carpeta de skills de Claude (~/.claude/skills/storyboard-flow) y seguí su archivo INSTALAR.md paso a paso. Es un repositorio privado y mi usuario de GitHub ya está invitado: si git no abre una ventana para entrar, usá GitHub CLI (instalalo si falta) con `gh auth login --web` en segundo plano y pasame el código que muestra. No me pidas claves ni tokens por el chat. Avisame cuando tenga que hacer algo yo.

Claude se da cuenta solo de si tu computadora es Windows o Mac e instala lo que corresponde. Mientras instala te va
a pedir permiso para ejecutar cosas: **aceptá**. A vos te tocan dos cosas: entrar a GitHub con tu usuario y entrar a
Flow con la cuenta de Google (se abre una ventana de Chrome; cuando veas tus proyectos de Flow, la cerrás).
**Las claves las escribís siempre vos, nunca Claude.** Al final te muestra dos imágenes de prueba.

## Usar

Pedile lo que necesites, con tus palabras:

- «Necesito una creadora de 50 años para Nyxelia.»
- «Hacé el storyboard de este video» (y le pasás la referencia, el guion y la foto del producto).
- «Quiero 8 escenas UGC de la creadora con el frasco.»
- «Tomas del producto: mesa de luz, unboxing y en la mano.»
- «Un antes y después de 10 hombres de más de 40.»
- «De esta imagen cambiale solo la piel.»

Claude te pide lo que falte, lanza todo junto y te pasa el link de la **Previsualización**: una página en tu
computadora donde aparece todo lo generado, ordenado por trabajo.

En la Previsualización las imágenes aparecen solas. Sobre una imagen (o con la imagen abierta):

| Tecla | Qué hace |
|---|---|
| **E** (o ✓) | Elegir: se guarda sola en la carpeta `aprobadas` |
| **T** | Otra toma igual: se vuelve a generar sola, sin pedírselo a Claude |
| **X** | Descartar |
| **R** | Pedir un cambio: escribís qué hay que cambiar y lo hace Claude |
| **← →** | Pasar a la siguiente |
| **C** | Comparar con la referencia (en un storyboard) |

- No hay que guardar nada: cada elegida ya queda en la carpeta `aprobadas` del trabajo.
- También podés elegir hablando con Claude: «me quedo con la 3, la 5 y la 8».
- Si pediste cambios (R), decile a Claude **«listo»**: los rehace y te avisa.
- Arriba a la izquierda, **«Trabajos»** te lleva a la lista de todo lo que generaste.

## Los videos (se siguen generando a mano)

Esta skill es solo de imágenes. Para los clips, pedile a Claude **«dame los prompts de los clips»**: te los deja en el
**paso 2 · Videos** de la Previsualización (arriba de todo, al lado de «1 · Imágenes»), agrupados (hooks, cuerpo, producto), cada uno con su imagen.

- **Copiar imagen** y pegala (o subila) como primer cuadro donde generás.
- **Copiar prompt** y pegalo. Arriba de cada uno dice el modelo y los segundos.
- Cuando el clip ya salió bien, **Marcar hecho**: así ves cuáles te faltan.
- **Si un clip sale mal o lo querés distinto**, decile a Claude cuál y qué cambiar («el H2, más seria»): te corrige ese prompt y aparece marcado «Corregido · copialo de nuevo».

## Bueno saber

- Las imágenes **no gastan créditos**. Los videos sí: por eso primero se prueba un clip y después el resto.
- La skill **se actualiza sola** cuando Jeis publica una mejora. Claude te cuenta qué cambió.
- Si Claude se equivoca en algo («salió con tres brazos», «se ve pobre»), decíselo: lo anota en tus reglas y no lo repite. Si la regla sirve para todos, pasásela a Jeis.
- **Una tanda grande con todo, y después dejar descansar.** Si se piden muchas tandas seguidas, Flow frena la cuenta un rato por «actividad inusual». La Previsualización te dice a qué hora se puede seguir.
- En Mac, mientras genera puede verse una ventana de Chrome que se maneja sola: no la cierres.
- No se hacen caras de personas reales ni testimonios inventados.
