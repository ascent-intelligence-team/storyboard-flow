# Receta · Higgsfield por MCP (POLA MADRE y planos de cuerpo sin cara)

Se usa cuando el MCP «Higgsfield» está conectado con la cuenta del equipo: Claude genera con **Soul** la POLA MADRE de
una creadora nueva y los planos de cuerpo sin cara (los más reales). El resto del storyboard va por el modo de la
máquina (manual o flow, SKILL.md §4). Si se quiere todo el storyboard por Higgsfield (Nano Banana 2, 1,5 créditos por
imagen), el circuito de abajo sirve igual.

**Antes de la primera tanda de la sesión:** `balance` del MCP, **siempre**, aunque sus herramientas no aparezcan
cargadas (cargarlas con `ToolSearch` «higgsfield balance generate_image»): no estar cargadas no es estar desconectado.
Si `balance` falla, avisar y esperar; nunca cambiar a Flow sin preguntar. Si dice plan `free` o 0 créditos, la persona no
conectó la cuenta del equipo: Configuración de Claude → Conectores → Higgsfield → entrar con la cuenta de Ascent.

## Qué modelo usa cada imagen (lo decide la herramienta; medido el 12-12)

| Caso | Motor | Costo |
|---|---|---|
| Creadora NUEVA desde texto (POLA MADRE), sin referencias | `soul` (Soul 2.0) | 0,12 créditos |
| Planos de cuerpo SIN cara (POV de piernas, manos sin producto): el más real | `soul`, sin referencias | 0,12 créditos |
| Todo lo que lleva referencias: la creadora en otra escena, el producto, b-roll | `nano2` (Nano Banana 2, 1k) | 1,5 créditos |

- **Por el MCP nada es ilimitado** (los ilimitados del plan son solo en la web de Higgsfield; probado el 12-12: Nano
  Banana descontó créditos). Nano Banana 2 da el mejor look UGC; el Nano Banana viejo (1 crédito) deja la etiqueta
  bien pero se ve más producido. 1.000 créditos ≈ 660 imágenes ≈ 20 storyboards.

- **Soul toma la referencia como estilo, NO como identidad**: con la foto de la creadora sale otra persona. Por eso con
  referencias va siempre Nano Banana 2 (acepta hasta 14: la creadora primero, después el producto).
- Para forzar otro: `"motor": "pro"` (Nano Banana Pro, 2 créditos) en el prompt o en la tanda.
- **Una imagen por prompt** (`count` 1) es lo normal: Higgsfield acierta mucho y cada variante cuesta. 2 solo en los planos dudosos.

## El circuito (Claude hace todo; la persona solo miral centro de control)

1. Tanda igual que siempre (`tanda.json`, prompts en `"text"` con las plantillas de `plantillas.md`), más
   `"creadora": "creadora.jpg"` si hay creadora.
2. `"$PY" "$H/higgsfield.py" plan "<trabajo>/tanda.json"`
   - Si responde `subir_primero`: `media_upload` con esos archivos → por cada uno
     `"$PY" "$H/higgsfield.py" subir "<tanda>" <ref> <media_id> "<upload_url>"` → `media_confirm` con todos los
     media_id → volver a correr `plan`. (Los media_id quedan en `hf_refs.json`: no se vuelven a subir.)
   - Si responde `LOTE 1: [...]`: ya abrió el centro de control (pasarle el link a la persona) y cada lote es el
     `requests` exacto para `generate_image_batch` (máximo 12 por llamada). Mandarlos tal cual.
3. `jobs_wait` con los job_id (de a 12, hasta que `all_terminal`). Tarda 10 a 30 s.
4. `"$PY" "$H/higgsfield.py" bajar "<tanda>" <index>=<result_url> ...` con cada resultado (el index del lote). Las
   imágenes quedan en `sb/<ID>_<n>.jpg` y aparecen solas en el centro de control.
   Si un job vuelve `failed`/`nsfw`: `"$PY" "$H/higgsfield.py" fallo "<tanda>" <index> "<motivo>"` y reescribir ese prompt.
5. `"$PY" "$H/higgsfield.py" fin "<tanda>"` y revisar con la hoja (`hoja.py "<trabajo>/sb" "<trabajo>/hoja.jpg"`)
   contra REGLAS.md. Lo que falla se repite ya: `plan "<tanda>" ID1 ID2`.

## Otra toma (T) y cambios (R)

- **Cuando la persona eligió una cara y pide un cambio** («menos gordo», «otro cuerpo»): se **edita esa imagen** (Flow,
  Nano Banana, con la elegida de referencia) y se cambia solo lo pedido. No se generan personas nuevas de cero: cada
  tanda nueva aleja más del resultado (14-12, G17: hicieron falta 6 tandas y ~30 imágenes; editando la elegida salió
  al primer intento).
- **Soul, otras mañas (12-12):** «cara hinchada» sale como golpeado → «cara un poco abotargada de la mañana, piel sana,
  sin moretones»; a veces mete la barra de estado del celular aunque se prohíba → recortar arriba y abajo manteniendo 9:16.
- **Soul exagera el peso:** con «big», «robust», «heavy» o «large» saca gente obesa aunque se pida «en forma». Para un
  cuerpo grande pero sano, mejor editar la imagen elegida con Nano Banana y decir el cuerpo exacto («grandote y ancho,
  panza moderada, sano y con energía»). Ojo con el otro extremo: «athletic, flat stomach» lo deja marcado.

- **T en el centro de control** queda anotada en `otra_toma.json` del trabajo (con Higgsfield la toma la genera Claude).
- Cuando la persona dice «listo»: `seleccion.py "<trabajo>" --aplicar` (elegidas y cambios R) y, si existe
  `otra_toma.json`, repetir esos ids con `plan "<tanda>" <ids>` y borrar el archivo.

## Si algo falla

| Síntoma | Qué hacer |
|---|---|
| `Recovery: show_plans_and_credits` / sin créditos | Avisar a la persona: se terminaron los créditos del equipo, que le avise a Jeis. No pasar a Flow por cuenta propia |
| La creadora sale distinta | ¿Fue con Soul? Pasar ese prompt a `"motor": "nano2"`. Con Nano Banana: reforzar MUJER LOCK y que la creadora sea la PRIMERA referencia |
| La etiqueta sale en blanco o inventada | PRODUCT LOCK con «etiqueta nítida, legible y al derecho (también si está atrás)»; nunca pedir el producto desenfocado |
| La subida da 403 | La URL venció (24 h): pedir otra con `media_upload` |
