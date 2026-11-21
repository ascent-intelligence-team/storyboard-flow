---
name: storyboard-flow
description: Storyboard rápido en Google Flow para los videos de Ascent. A partir de una referencia (video), un guion, la creadora y el producto, analiza la referencia plano por plano, adapta el guion al producto, escribe los prompts en JSON, genera todas las imágenes de una en una sola cuenta de Flow (16 imágenes en ~2-4 min, se ven en vivo), las revisa y después anima los clips aprobados. También hace pedidos sueltos ("hacé esta captura igual", "tomas macro UGC del frasco"). Se instala sola y busca actualizaciones. Usar cuando se pida storyboard, imágenes de Flow en cantidad, adaptar una referencia, analizar una referencia, clips de Flow, pegador, o instalar/actualizar estas herramientas.
---

# storyboard-flow · de la referencia al storyboard en minutos

Responder en español, corto. **Velocidad ante todo**: nada de esperar entre pasos que pueden ir solos.
Antes de escribir un prompt, leer [REGLAS.md](REGLAS.md) entero. Es lo que Jeis ya corrigió.

## Paso 0 · Instalar o actualizar (una vez por máquina, y cada lunes)

La skill vive en el repositorio privado `github.com/intelligenceascent/storyboard-flow`. Cada editor necesita
acceso: Jeis lo invita desde GitHub (Settings → Collaborators), y el editor inicia sesión una vez con `gh auth login`.
Primera instalación (si la carpeta de la skill no existe):

```powershell
git clone https://github.com/intelligenceascent/storyboard-flow.git "$HOME\.claude\skills\storyboard-flow"
```

Si es la primera vez en esta máquina, o si falla un `import gflow_cli`:

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\.claude\skills\storyboard-flow\herramientas\instalar.ps1"
```

- Si C: está casi lleno, agregar `-Disco D`.
- El instalador instala Python, ffmpeg, uv, gflow y faster-whisper, y al final dice qué falta.
- Si no hay sesión de Flow, la persona corre `gflow auth login --profile trabajo` y entra con la cuenta.
  **Claude nunca escribe la clave.**

Para buscar actualizaciones (al arrancar la semana, o si algo de Flow deja de andar):

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\.claude\skills\storyboard-flow\herramientas\actualizar.ps1"
```

En los comandos de abajo, `GPY` es el python de gflow. En Bash:

```bash
GPY="$(uv tool dir | tr '\\' '/')/gflow-cli/Scripts/python.exe"; H=~/.claude/skills/storyboard-flow/herramientas
```

## Las áreas (una tras otra, cada una con su tarea)

### 1 · Analista de la referencia

```bash
python $H/analizar_ref.py "<ref.mp4>" "<carpeta del trabajo>"
```

Deja `ref.json` (los planos, con tiempos y voz), `frames/planoN.jpg` y `_tira.jpg`. **Mirar la tira y cada cuadro**.

Por cada plano, anotar:
- qué se ve;
- cómo está grabado (POV, selfie, apoyado, espejo, macro);
- qué dice la voz;
- qué texto en pantalla hay;
- por qué funciona (gancho, prueba, producto, oferta).

Si la referencia es una sola toma a cámara, los "planos" son las frases.

### 2 · Guionista: adaptar al producto

Con el guion que mandó la persona (o, si no hay, el de la referencia reescrito para el producto), decidir **plano por plano**:
- **COPIAR**: la escena sirve tal cual con nuestro producto.
- **ADAPTAR**: sirve la idea, pero cambia algo (el problema, el lugar, el producto, compliance). Decir qué.
- **REEMPLAZAR**: no sirve para este producto; proponer otra escena que cumpla la misma función.

Se escribe en `plan.json`:

```json
{"planos": [{"n": 1, "decision": "ADAPTAR: celulitis en vez de lipedema, dormitorio caro", "guion": "Si tenés celulitis…"}]}
```

El tablero lo muestra al lado de cada cuadro de la referencia. Avisar compliance (antes/después, enfermedades, promesas).

### 3 · Storyboard: los prompts en JSON

Un prompt por plano, más variantes si hay dudas. Se escriben en `tanda.json` con campos claros:
- `encuadre` (solo si se usa el cuadro de la ref);
- `creadora`, `producto`, `escena`, `lugar`, `luz`, `camara`;
- `piel` (si el problema tiene que verse).

Reglas de oro, todas de REGLAS.md:
- Dos variantes por plano cuando sirve: **A** con el cuadro de la referencia como guía de encuadre (`"refs": ["creadora.jpg", "frames/plano3.jpg"]` y el campo `encuadre` que dice «copiá SOLO el encuadre y la pose; NO la persona, la ropa ni el fondo»), y **B** libre. La A copia muy bien poses y antes/después.
- Las refs de cada prompt son **solo las que van**. La creadora no va en las macro; el frasco no va donde no hay frasco (`"refs": []`).
- Cada mano con su tarea; cinco dedos; sin texto; clase media alta; UGC autograbado; luz de ventana.

Formato de `tanda.json`:

```json
{"profile": "trabajo", "titulo": "<cliente> <guion>", "out": "sb", "count": 2,
 "refs": ["creadora.jpg", "frasco.jpg"],
 "prompts": [{"id": "P1A", "refs": ["creadora.jpg", "frames/plano1.jpg"], "json": {"encuadre": "…", "escena": "…"}}]}
```

### 4 · Generar en Flow (pegador) con el tablero en vivo

```bash
cd "<carpeta>"; (python $H/tablero.py . 8794 > /dev/null 2>&1 &)
GFLOW_CLI_TELEMETRY=0 "$GPY" $H/pegador.py tanda.json        # en segundo plano; avisa cada "pegado"
```

- Darle a la persona el link **http://localhost:8794/index.html**: ahí ve la referencia arriba y las imágenes llegando.
- El pegador:
  - sube cada referencia **una sola vez** al arrancar;
  - pega todos los prompts seguidos sin esperar;
  - baja cada imagen apenas llega como `sb/P1A_1.jpg`.
- Ritmo medido (20-11): ~8 s por referencia al arrancar; después ~10 s por cada ref que lleva el prompt (0,4 s si no lleva). **Para ir más rápido, juntar creadora + frasco en UNA imagen combinada** (una sola mención por prompt). Las imágenes cuestan 0 créditos.
- **Repetir solo algunos**: `"$GPY" $H/pegador.py tanda.json P1B P4A`. Va al mismo proyecto (el id queda guardado en el json).
- Una cuenta = un proceso. **Nunca dos pegadores con el mismo perfil a la vez.** Si Flow responde `UNUSUAL_ACTIVITY`, parar 10 min.

### 5 · Revisor (con otros ojos)

Armar la hoja: `python $H/hoja.py sb _sb.jpg`. Cada imagen va con su id.

Mandar a un **subagente revisor** la hoja y REGLAS.md, **sin** contarle qué se buscaba (para que no lo confirme a ciegas). Que marque por imagen:
- brazos y manos;
- etiqueta (forma, texto, espejada);
- lugar (¿clase media alta?);
- luz;
- texto colado;
- si se ve UGC real;
- si coincide con el plano de la referencia.

Lo que falla se repite (paso 4 con los ids) **antes** de mostrárselo a la persona. Esto tiene que llevar segundos, no minutos.

Mostrarle a la persona la hoja con `SendUserFile` y el link del tablero. Elige la mejor de cada plano.

### 6 · Clips (después del ok del storyboard)

```bash
GFLOW_CLI_TELEMETRY=0 "$GPY" $H/pegador_video.py clips.json
```

Formato de `clips.json`:

```json
{"profile": "jeisystem", "out": "clips", "max_creditos": 200,
 "clips": [{"id": "C1", "frame": "sb/P1A_2.jpg", "model": "omni_flash", "duration": 8,
            "json": {"accion": "…", "dialogo": "…", "voz": "…"}}]}
```

- Cada clip lleva su `model` y su `duration`. Usar `omni_flash` (8 o 10 s) cuando la creadora habla y `veo_3_1_lite` (6 s) para macro y b-roll.
- **Costos medidos con el saldo (21-11): Lite ≈ 11 créditos por clip de 6 s (tanda limpia de 4 = 44). Omni: más caro, ver el «gastado en esta tanda» del log.** Los cobros pueden llegar con demora: medir siempre con el saldo antes y después. El pegador lee el saldo al arrancar y al terminar, y deja en el log cuánto gastó la tanda.
- **Primero una prueba de 1 clip hablado**, después la tanda entera. Mostrar el gasto real a la persona.

**Cómo NO pagar dos veces** (lo que pasó el 20-11, ~250 créditos perdidos):
- A veces Chrome pierde la respuesta del envío: Flow genera y cobra el clip, pero el pegador no recibe su id (el log dice «no confirmó»). **Ese clip NO se vuelve a mandar.** El pegador lo busca al final en el proyecto por su prompt (`read_project_listing`) y lo baja.
- El proyecto queda guardado en el json. Si se relanza, va al mismo proyecto. Antes de pagar, el pegador mira el proyecto, y lo que ya está generado lo baja sin volver a mandarlo. Lo que ya está en `clips/` tampoco se manda.
- Para auditar un proyecto (cuántas veces se generó cada clip) y bajar lo que falte, gratis: `"$GPY" $H/auditar_proyecto.py clips.json <proyecto> --bajar`.
- Si algún clip igual no bajó: `rescatar_clips.py <proyecto> clips nombre=mediaid` (sin gastar).
- Los clips van después al motor de montaje (skill ascent-videos-v2) o a CapCut.

## Pedidos sueltos (sin referencia)

- **«Hacé esta captura igual con nuestro producto»**: la captura va como ref con el campo `encuadre`, más el frasco o la creadora. Se hacen 2-4 variantes.
- **«Tomas macro UGC del frasco»**: 8-16 prompts, cada uno con otra forma de grabarse (POV, apoyado en la mesa de luz, la mano que lo agarra, la textura en la piel, el espejo del baño). Ref: solo el frasco.
- Mismo pegador, mismo tablero.

## Si algo falla

| Síntoma | Qué hacer |
|---|---|
| `0 imágenes`, `CARTEL de Flow` en el log | Un aviso de Flow tapó el editor. El pegador lo cierra; si se repite, mirar `_cartel.png` y abrir Flow a mano una vez. |
| `Flow RECHAZÓ … UNUSUAL_ACTIVITY` | Demasiados navegadores o proyectos seguidos. Parar 10 min y seguir con un solo pegador. |
| `no reusó las refs … se suben` | Normal de vez en cuando: las sube de nuevo y sigue. |
| Un clip «no confirmó en 15 s» | Mirar el proyecto antes de repetir, para no pagar dos veces. |
| `import gflow_cli` falla o gflow cambió | `actualizar.ps1` y luego una tanda de 2 prompts de prueba. |

Cada corrección nueva de Jeis va a REGLAS.md y sube `VERSION`.
