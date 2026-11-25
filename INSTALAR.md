# INSTALAR · de cero a las primeras imágenes (Windows y Mac)

Esto lo sigue Claude, paso a paso, en la máquina de la persona. Hablarle simple y corto; decirle solo lo que tiene
que hacer ella. **Claude nunca escribe una clave ni un código de verificación: eso lo hace siempre la persona.**

**Antes de nada:** si en esta máquina ya existe `local/INSTALAR.md` (dentro de la carpeta de la skill), leerlo primero:
son indicaciones propias de esta máquina y mandan sobre lo de abajo.

## 0 · Antes de empezar

**¿Windows o Mac?** Mirarlo, no preguntarlo: `uname -s` devuelve `Darwin` en Mac; en Windows devuelve algo con
`MINGW` o `MSYS` (o el comando no existe). Decirle en una línea qué se detectó («Veo que estás en Mac: instalo la
versión de Mac»). Solo si no queda claro, preguntarle.

Lo que la persona tiene que tener (preguntar todo junto, una vez):

- **Google Chrome** instalado (en Mac, en la carpeta Aplicaciones).
- **Su usuario de GitHub invitado por Jeis** al repositorio de la skill. Si no lo tiene, ver «No tengo acceso» abajo.
- **La cuenta de Google con la que va a entrar a Flow** (la que le indicó Jeis).

## 1 · Bajar la skill (si la carpeta todavía no existe)

```bash
git clone https://github.com/ascent-intelligence-team/storyboard-flow.git "$HOME/.claude/skills/storyboard-flow"
```

- Si se abre una ventana pidiendo entrar a GitHub (lo normal en Windows), la persona entra con **su** usuario.
- **Mac:** si aparece un cartel para instalar las «herramientas de línea de comandos» (Command Line Tools), que lo acepte, espere a que termine (unos minutos) y se repite el comando.

**Git no deja entrar y no abre ninguna ventana** (dice `could not read Username`, `terminal prompts disabled` o
`Authentication failed`; es lo normal en Mac): se entra con GitHub CLI, que usa el navegador.

1. Ver si está: `gh --version`. Si falta:
   - Windows: `winget install --id GitHub.cli -e` y abrir una consola nueva.
   - Mac con Homebrew: `brew install gh`.
   - Mac sin Homebrew: bajar el `.zip` de macOS (arm64 en las Mac con chip Apple, amd64 en las Intel) de la última versión en github.com/cli/cli/releases, descomprimirlo en `~/.local/gh` y usar el `bin/gh` que trae.
2. Lanzarlo **en segundo plano** (se queda esperando a la persona): `gh auth login --hostname github.com --git-protocol https --web`
3. Leer lo que imprime: un código de ocho caracteres (también lo deja copiado en el portapapeles) y la dirección `https://github.com/login/device`. Decirle a la persona, tal cual: «Abrí github.com/login/device, entrá con tu usuario de GitHub, pegá este código: XXXX-XXXX y tocá Authorize».
4. Cuando el comando termina solo: `gh auth setup-git` (para que las actualizaciones también pasen) y repetir el `git clone`.

Nunca pedirle a la persona una clave ni un token por el chat.
Si más adelante el arranque dice «no pude buscar versión nueva (sin acceso a GitHub)», es esto mismo: repetir los pasos 2 a 4.

**No tengo acceso** (dice `repository not found` o pide permiso): el repositorio es privado. La persona:

1. Crea su cuenta en github.com con su correo (gratis), si no tiene.
2. Le manda a Jeis su **nombre de usuario de GitHub** (o el correo con el que se registró).
3. Cuando Jeis la invita, le llega un mail de GitHub («invited you to join the ascent-intelligence-team organization»). Lo acepta ahí o en github.com/notifications.
4. Se repite el comando de arriba.

## 2 · Instalar (2 a 5 minutos la primera vez; correrlo en segundo plano y avisar)

**Windows:**

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\.claude\skills\storyboard-flow\herramientas\instalar.ps1"
```

- Si avisa `POCO ESPACIO` o C: está casi lleno: volver a correrlo con `-Disco D` (u otra letra con lugar).

**Mac:**

```bash
sh "$HOME/.claude/skills/storyboard-flow/herramientas/instalar.sh"
```

- El instalador de Mac se probó entero con la consola de Windows pero todavía no en una Mac real. Si un paso falla: leer el mensaje, hacer ese paso a mano y **avisarle a Jeis qué falló**, para que quede arreglado para todos.

Los dos instalan solo `uv` (y en Windows Chrome, si falta). Todo lo demás queda en un entorno propio de la skill.
Al final corre el doctor y dice `TODO LISTO` o `FALTA: …` con el arreglo. Lo normal la primera vez es que falte
solo el paso 3. Si la transcripción no se pudo instalar, no importa: todo lo demás anda.

## 3 · Entrar a Flow (una sola vez)

El doctor muestra el comando exacto. Es este, con la ruta de `gflow` que haya quedado:

```bash
"<ruta de gflow que dice el doctor>" auth login --profile trabajo
```

Claude lo lanza en segundo plano y le explica a la persona, tal cual:

1. Se abre una ventana de Chrome. Iniciá sesión con tu cuenta de Google (la de Flow).
2. Si Flow te muestra una bienvenida o condiciones, aceptalas vos.
3. Cuando veas **tus proyectos de Flow** (la pantalla con la lista de proyectos), cerrá esa ventana con la X. Si se cierra sola al entrar, mejor.

Cerrar la ventana antes de ver los proyectos deja el perfil sin sesión: hay que repetir.
Después confirmar: `"$PY" "$H/doctor.py" --sesion` tiene que decir «sesión de Flow abierta».

## 4 · Probar (1 minuto, gratis)

```bash
SF="$HOME/.claude/skills/storyboard-flow"; H="$SF/herramientas"; PY="$(cat "$SF/local/python.txt")"
"$PY" "$H/doctor.py" --prueba
```

Genera dos imágenes y las deja en la previsualización. Pasarle a la persona el link que imprime, con nombre:
`[Abrir la previsualización](http://localhost:8794/…)`.

**Mac:** mientras genera, puede quedar a la vista una ventana de Chrome que se maneja sola. Que no la cierre ni la use; se cierra al terminar.

## 5 · Contarle cómo se usa (cinco líneas)

- «Pedime lo que necesites: una creadora, el storyboard de un video, escenas con el producto, un antes y después.»
- «Yo te pido lo que falte (referencia, guion, foto del producto) y lanzo todo junto.»
- «Las imágenes aparecen solas en la previsualización. Tocás ✓ en las que van y quedan guardadas solas en "aprobadas". Con X descartás, con T pedís otra toma igual.»
- «Si querés un cambio, apretás R y escribís qué cambiar. Cuando terminás me decís "listo" y lo hago.»
- «Cuando tengas las elegidas, me pedís los prompts de los clips y te aparecen en el paso 2 · Videos para copiar y pegar en Flow.»

Si en esta misma sesión la skill todavía no figura entre las disponibles, no hace falta reiniciar nada: se trabaja
leyendo `SKILL.md` de la carpeta. En las sesiones siguientes se carga sola.

## Opcional · Un perfil de repuesto

Flow a veces frena un perfil por «actividad inusual» durante un rato. Para no quedarse parado conviene dejar listo
un segundo perfil. Lo probado (23-11) es con **otra cuenta de Google**; según gflow también sirve la misma cuenta en
un perfil aparte, pero eso acá todavía no se probó.

1. Repetir el paso 3 con `--profile trabajo2`.
2. Anotarlo en `local/config.json`: `{"perfil": "trabajo", "perfiles": ["trabajo", "trabajo2"], "puerto": 8794}`.

Desde ahí el pegador reparte las tandas entre los dos y, si Flow marca uno, sigue solo con el otro.
No es magia: en un día de mucho uso Flow puede marcar los dos (ver SKILL.md, «Para que Flow no marque la cuenta»).

## Si algo no anda

| Qué dice | Qué hacer |
|---|---|
| `FALTA uv` | Instalar uv desde docs.astral.sh/uv y volver a correr el instalador |
| El instalador se corta bajando paquetes | Volver a correrlo: sigue donde quedó |
| `FALTA Google Chrome` | Instalarlo desde google.com/chrome (en Mac, arrastrarlo a Aplicaciones) |
| `SIN SESIÓN` después de entrar | Repetir el paso 3 y no cerrar la ventana hasta ver los proyectos de Flow |
| La cuenta no tiene acceso a Flow | Lo resuelve Jeis: hace falta una cuenta de Google con Flow habilitado |
| `Hay una tanda corriendo con este entorno` | Esperar a que termine la generación y volver a correr el instalador |
| Cualquier otra cosa | Copiarle a Jeis el mensaje exacto |
