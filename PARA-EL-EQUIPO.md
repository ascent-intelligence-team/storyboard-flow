# Imágenes con Claude · guía para el equipo de Ascent

Con esto le pedís a Claude todas las imágenes de un video (la creadora, el storyboard, escenas con el producto,
antes y después) y te llegan en minutos, sin hacerlas a mano en Flow.

## Qué necesitás (una sola vez)

1. **Claude Code** instalado y con tu sesión iniciada (la app de escritorio de Claude, pestaña «Code»).
2. **Google Chrome**.
3. **Un usuario de GitHub** (gratis, en github.com). Pasale tu nombre de usuario a Jeis y aceptá la invitación que te llega por mail.
4. **La cuenta de Google para Flow** que te indique Jeis.

## Instalar (5 minutos)

Abrí Claude Code y pegale este mensaje tal cual:

> Instalá la skill de imágenes de Ascent. Cloná https://github.com/intelligenceascent/storyboard-flow en la carpeta de skills de Claude (~/.claude/skills/storyboard-flow) y seguí su archivo INSTALAR.md paso a paso. Avisame cuando tenga que hacer algo yo.

Claude instala todo solo. A vos te va a pedir dos cosas: entrar a GitHub con tu usuario y entrar a Flow con la cuenta
de Google (se abre una ventana de Chrome; cuando veas tus proyectos de Flow, la cerrás). **Las claves las escribís
siempre vos, nunca Claude.** Al final te muestra dos imágenes de prueba en el tablero.

## Usar

Pedile lo que necesites, con tus palabras:

- «Necesito una creadora de 50 años para Nyxelia.»
- «Hacé el storyboard de este video» (y le pasás la referencia, el guion y la foto del producto).
- «Quiero 8 escenas UGC de la creadora con el frasco.»
- «Tomas del producto: mesa de luz, unboxing y en la mano.»
- «Un antes y después de 10 hombres de más de 40.»
- «De esta imagen cambiale solo la piel.»

Claude te pide lo que falte, lanza todo junto y te pasa el link del **tablero**: http://localhost:8794

En el tablero las imágenes aparecen solas. Sobre una imagen (o con la imagen abierta):

| Tecla | Qué hace |
|---|---|
| **E** | Elegir |
| **R** | Repetir: escribís qué hay que cambiar |
| **X** | Descartar |
| **← →** | Pasar a la siguiente |
| **C** | Comparar con la referencia (en un storyboard) |

Cuando terminás le decís a Claude **«listo»**: copia las elegidas a la carpeta `aprobadas`, rehace las que marcaste
para repetir y te avisa.

## Bueno saber

- Las imágenes **no gastan créditos**. Los clips de video sí: solo con el ok de Jeis.
- La skill **se actualiza sola** cuando Jeis publica una mejora. Claude te cuenta qué cambió.
- Si Claude se equivoca en algo («salió con tres brazos», «se ve pobre»), decíselo: lo anota en tus reglas y no lo repite. Si la regla sirve para todos, pasásela a Jeis.
- **Una tanda grande con todo, y después dejar descansar.** Si le pedís muchas tandas seguidas, Flow frena la cuenta un rato por «actividad inusual». Claude te avisa a qué hora se puede seguir.
- No se hacen caras de personas reales ni testimonios inventados.
