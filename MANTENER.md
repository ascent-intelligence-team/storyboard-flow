# MANTENER · solo para la máquina de Jeis (la que publica)

La skill vive en el repositorio **público** (desde el 05-12) `github.com/ascent-intelligence-team/storyboard-flow`. Las máquinas del equipo
solo **bajan** versiones (el doctor les traba el envío). Esta máquina tiene `"mantenedor": true` en
`local/config.json` y es la única que publica.

## Publicar una versión (cuando Jeis dice «publicá la skill» o se suma una regla)

1. Hacer el cambio (una fila en REGLAS.md, una receta, una herramienta).
2. Probar: `"$PY" "$H/doctor.py" --prueba` tiene que terminar en `TODO LISTO`. Si se tocó el pegador o el centro de control, además una tanda real chica.
3. Subir `VERSION` (1.2.3: el último número para reglas y textos, el del medio para herramientas, el primero para cambios grandes).
4. Agregar arriba de todo en `CAMBIOS.md` un bloque `## <versión> · <dd-mm-aaaa>` con dos a cinco líneas en criollo: es lo que cada editor ve cuando se le actualiza.
5. `git add -A && git commit -m "<versión>: <qué cambió>" && git push`.

6. **Publicar también Director Ascent Manual** (la versión solo manual, para los que recién empiezan):
   `python publicar-manual.py --push`. Arma la manual a partir de esta, sin el modo automático, y la sube a
   `github.com/ascent-intelligence-team/director-ascent-manual`. Lo propio de la manual (su SKILL.md, INSTALAR.md
   y guía) está en `variante-manual/`: se edita ahí, nunca en la copia armada.

Cada editor recibe la versión sola al arrancar su próxima sesión (como mucho 12 horas después) o al toque con
`actualizar.ps1`.

## Sumar un editor

**¿Cuál le toca?** Todo el equipo: **Director Ascent Manual** (mensaje de `variante-manual/PARA-EL-EQUIPO.md`):
arranca a mano, puede pasar las imágenes a automático con SU cuenta de Google (gratis) y nunca genera videos ni usa
cuentas de Ascent, así que no puede gastar créditos. Director Ascent (la completa) es para Jeis y los avanzados. Para pasar a
alguien de una a otra, instala la nueva (se pueden tener las dos) y deja de usar la vieja.

Desde el 05-12 el repositorio es público: **no hay que invitar a nadie ni pedirle su GitHub.**

1. El editor instala Claude Code y le pega el mensaje de `PARA-EL-EQUIPO.md` (la guía en PDF es la misma).
   El PDF se rearma en esta máquina: `"$PY" "$SF/local/guia/guia_pdf.py" "<salida.pdf>"` (su fuente es `local/guia/guia-equipo.html`; si cambia `PARA-EL-EQUIPO.md`, se cambia igual ahí).
2. Jeis le dice con qué cuenta de Google entra a Flow.

Público es solo lectura: cualquiera puede leer y bajar, **solo esta máquina publica**. Por eso nunca se sube nada de
`local/` (claves, perfiles, trabajos: está en `.gitignore`) ni datos de clientes en los ejemplos (usar «Marca X»).

Ojo: en un repositorio personal, un colaborador invitado puede escribir. Por eso el doctor le cambia la dirección de
envío a cada máquina del equipo (`no-se-publica-desde-esta-maquina`) y SKILL.md prohíbe hacer commit ahí.

## Cambiar la versión de gflow (cuando Flow cambia y algo deja de andar)

El pegador usa piezas internas de gflow, así que la versión está **fijada** en `herramientas/requisitos.json`.
Para subirla sin romperle nada a nadie:

1. Instalar la versión candidata en una carpeta aparte, sin tocar la que anda:
   `UV_TOOL_DIR=D:/Herramientas/uv-prueba/tools UV_TOOL_BIN_DIR=D:/Herramientas/uv-prueba/bin uv tool install "gflow-cli==<nueva>" --python 3.12 --with pillow --with faster-whisper --with "av<19" --with truststore --with imageio-ffmpeg`
2. Correr con ese python una tanda real con referencias (`pegador.py`), el doctor (`--prueba`) y `analizar_ref.py`.
3. Si todo anda: cambiar el número en `requisitos.json` y publicar. A cada editor le va a pedir correr el instalador una vez.

## Qué es de quién

| Carpeta | Qué es | Quién la cambia |
|---|---|---|
| `SKILL.md`, `REGLAS.md`, `recetas/`, `herramientas/` | La skill de la casa | Solo Jeis (esta máquina) |
| `local/` | Reglas, recetas y configuración de cada máquina; caché del centro de control; respaldos | Cada editor. No se publica nunca |
