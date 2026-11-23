# INSTALAR · de cero a las primeras imágenes

Esto lo sigue Claude, paso a paso, en la máquina de la persona. Hablarle simple y corto; decirle solo lo que tiene
que hacer ella. **Claude nunca escribe una clave ni un código de verificación: eso lo hace siempre la persona.**

Lo que la persona tiene que tener (preguntar de entrada, todo junto):

- **Google Chrome** instalado.
- **Su usuario de GitHub invitado por Jeis** al repositorio de la skill (si pudo clonar, ya está).
- **La cuenta de Google con la que va a entrar a Flow** (la que le indicó Jeis).

## 1 · Bajar la skill (si la carpeta todavía no existe)

```bash
git clone https://github.com/intelligenceascent/storyboard-flow.git "$HOME/.claude/skills/storyboard-flow"
```

Si se abre el navegador pidiendo entrar a GitHub, la persona entra con **su** usuario.
Si dice «repository not found»: todavía no aceptó la invitación de Jeis (le llega por mail y aparece en github.com/notifications).

## 2 · Instalar (2 a 5 minutos la primera vez; correrlo en segundo plano y avisar)

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\.claude\skills\storyboard-flow\herramientas\instalar.ps1"
```

- Si avisa `POCO ESPACIO` o C: está casi lleno: volver a correrlo con `-Disco D` (u otra letra con lugar).

Mac (escrito, todavía sin probar en una Mac real: si un paso falla, hacerlo a mano y avisarle a Jeis):

```bash
sh ~/.claude/skills/storyboard-flow/herramientas/instalar.sh
```

Instala solo `uv` (y Chrome si falta). Todo lo demás queda en un entorno propio de la skill.
Al final corre el doctor y dice `TODO LISTO` o `FALTA: …` con el arreglo. Lo normal la primera vez es que falte
solo el paso 3.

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

Genera dos imágenes y las deja en el tablero. Pasarle a la persona el link que imprime (`http://localhost:8794/…`)
y, si se puede, abrírselo.

## 5 · Contarle cómo se usa (cuatro líneas)

- «Pedime lo que necesites: una creadora, el storyboard de un video, escenas con el producto, un antes y después.»
- «Yo te pido lo que falte (referencia, guion, foto del producto) y lanzo todo junto.»
- «Las imágenes aparecen solas en el tablero. Con E elegís, con R pedís que repita y escribís qué cambiar, con X descartás.»
- «Cuando terminás me decís "listo" y yo sigo.»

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
| `FALTA Google Chrome` | Instalarlo desde google.com/chrome |
| `SIN SESIÓN` después de entrar | Repetir el paso 3 y no cerrar la ventana hasta ver los proyectos de Flow |
| La cuenta no tiene acceso a Flow | Lo resuelve Jeis: hace falta una cuenta de Google con Flow habilitado |
| Cualquier otra cosa | Copiarle a Jeis el mensaje exacto |
