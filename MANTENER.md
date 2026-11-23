# MANTENER · solo para la máquina de Jeis (la que publica)

La skill vive en el repositorio privado `github.com/intelligenceascent/storyboard-flow`. Las máquinas del equipo
solo **bajan** versiones (el doctor les traba el envío). Esta máquina tiene `"mantenedor": true` en
`local/config.json` y es la única que publica.

## Publicar una versión (cuando Jeis dice «publicá la skill» o se suma una regla)

1. Hacer el cambio (una fila en REGLAS.md, una receta, una herramienta).
2. Probar: `"$PY" "$H/doctor.py" --prueba` tiene que terminar en `TODO LISTO`. Si se tocó el pegador o el tablero, además una tanda real chica.
3. Subir `VERSION` (1.2.3: el último número para reglas y textos, el del medio para herramientas, el primero para cambios grandes).
4. Agregar arriba de todo en `CAMBIOS.md` un bloque `## <versión> · <dd-mm-aaaa>` con dos a cinco líneas en criollo: es lo que cada editor ve cuando se le actualiza.
5. `git add -A && git commit -m "<versión>: <qué cambió>" && git push`.

Cada editor recibe la versión sola al arrancar su próxima sesión (como mucho 12 horas después) o al toque con
`actualizar.ps1`.

## Sumar un editor

1. El editor crea su usuario en github.com y se lo pasa a Jeis.
2. Jeis lo invita: repositorio → Settings → Collaborators → Add people. El editor acepta (mail o github.com/notifications).
3. El editor instala Claude Code y le pega el mensaje de `PARA-EL-EQUIPO.md`.
4. Jeis le dice con qué cuenta de Google entra a Flow.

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
| `local/` | Reglas, recetas y configuración de cada máquina; caché del tablero; respaldos | Cada editor. No se publica nunca |
