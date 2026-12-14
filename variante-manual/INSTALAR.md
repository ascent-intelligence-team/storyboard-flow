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
- **La cuenta de Higgsfield del equipo** (se la da Jeis, o una invitación al equipo).

## 1 · Bajar la skill (si la carpeta todavía no existe)

```bash
git clone https://github.com/ascent-intelligence-team/storyboard-flow.git "$HOME/.claude/skills/storyboard-flow"
```

El repositorio es **público**: no hace falta cuenta de GitHub, invitación ni entrar con ningún código.

- **Mac:** si aparece un cartel para instalar las «herramientas de línea de comandos» (Command Line Tools), que lo acepte, espere a que termine (unos minutos) y se repite el comando.

- Si falta `git`: en Windows `winget install --id Git.Git -e` y abrir una consola nueva; en Mac lo trae el cartel de arriba.
- Si el clone falla, es la conexión: probar de nuevo. Nunca pedirle a la persona una clave ni un token.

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

## 3 · Higgsfield (opcional, una sola vez)

En esta versión **todo se genera a mano**: la creadora nueva también, como una tarjeta para copiar en
Higgsfield → Soul (en el navegador, con la cuenta que le indicó Jeis). No hace falta conectar nada.

Si Jeis le dio acceso y la persona quiere que Claude genere la creadora solo:
1. En la app de Claude: **Configuración → Conectores → Higgsfield → Conectar**. La clave la escribe ella, nunca Claude.
2. Confirmar con la herramienta `balance` del conector (plan pago y créditos) y correr
   `"$PY" "$H/modo.py" higgsfield conectado`.

**Flow, por defecto, no se conecta**: las imágenes y los videos los genera la persona en Flow, en su navegador, con su
cuenta de Google. Más adelante puede pasar **las imágenes** a automático con su propia cuenta (SKILL.md §4b); no hace
falta en la instalación.

## 4 · Probar (1 minuto)

Una carpeta `Prueba Ascent` con una tanda de un solo prompt (una toma de producto cualquiera) y `manual.py prompts`:
que la persona abra el centro de control, toque «Abrir Flow con el control flotante», copie el prompt con el botón grande, genere,
y toque Descargar en Flow: la imagen entra sola a la tarjeta. Con eso ya sabe usarla.

## 5 · Contarle cómo se usa (cuatro líneas)

- «Escribí /director-ascent-manual y pasame el guion, la referencia y la foto del producto.»
- «Yo armo la ficha y todos los prompts, y te los dejo en el centro de control.»
- «Ahí apretás el botón grande: te copia lo que hay que pegar en Flow, en orden. La que te gusta, la descargás en Flow y entra sola a la tarjeta.»
- «Cuando terminás me decís "listo" y seguimos con los videos.»

Si en esta misma sesión la skill todavía no figura entre las disponibles, no hace falta reiniciar nada: se trabaja
leyendo `SKILL.md` de la carpeta. En las sesiones siguientes se carga sola.


## Si algo no anda

| Qué dice | Qué hacer |
|---|---|
| `FALTA uv` | Instalar uv desde docs.astral.sh/uv y volver a correr el instalador |
| El instalador se corta bajando paquetes | Volver a correrlo: sigue donde quedó |
| `FALTA Google Chrome` | Instalarlo desde google.com/chrome (en Mac, arrastrarlo a Aplicaciones) |
| `Hay una tanda corriendo con este entorno` | Esperar a que termine la generación y volver a correr el instalador |
| Cualquier otra cosa | Copiarle a Jeis el mensaje exacto |
