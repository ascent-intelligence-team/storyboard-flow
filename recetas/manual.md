# Receta · Modo manual (la persona genera las imágenes a mano en Flow)

Es el modo por defecto (`"modo": "manual"` en `local/config.json`). La calidad la ponen la ficha y las plantillas LOCK:
la persona solo copia, pega, genera y baja. Decirle **un paso por vez**.

## Circuito

1. Paso 1 (`entender.md`) confirmado y tanda escrita con las plantillas de `plantillas.md`.
2. `"$PY" "$H/manual.py" prompts "<trabajo>/tanda.json"`
   → la previsualización muestra el paso **«1 · Generar en Flow»** (aparte de «Elegir» y «Videos»): una fila por
   imagen con las miniaturas de las referencias (un toque las copia), qué pasa en la escena, «Copiar prompt» y ✓.
   Arriba tiene «Abrir Flow» y «Abrir carpeta entrantes». Crea también la carpeta `entrantes/`.
3. Pasarle el link (`&vista=tarjetas`) y decirle, tal cual:
   - «Abrí Flow (labs.google/flow), entrá a un proyecto y elegí generar imagen, vertical 9:16.»
   - «Por cada fila: tocá las miniaturas para copiar las referencias y pegalas en Flow, después "Copiar prompt",
     pegalo y generá.»
   - «De lo que salga, bajá la que más te guste (o las dos) a la carpeta **entrantes** que te abrí. No hace falta
     cambiarles el nombre.»
   - «Tocá ✓ en cada una que ya hiciste. Cuando termines todas, decime "listo".»
4. Con el «listo»: `"$PY" "$H/manual.py" entrantes "<tanda>"` → mirar `entrantes/_hoja.jpg` (cada imagen numerada),
   reconocer a qué tarjeta corresponde cada una y `"$PY" "$H/manual.py" asignar "<tanda>" 1=H1 2=B3 ...`.
   Quedan en `sb/<ID>_<n>.jpg` y aparecen en la previsualización, cada una en su plano.
5. Revisarlas con REGLAS.md (manos, etiqueta legible, que no se vea el celular, lugar, luz). Si una falla, corregir el
   prompt de esa tarjeta (mismo id: la tarjeta se marca «Corregido · copialo de nuevo») y decirle cuál regenerar.
   Si en la previsualización tocó **T** (otra toma), está en `otra_toma.json`: decirle que genere esa tarjeta de nuevo y borrar el archivo.
6. La persona elige con **E** una por plano. Después, paso 3: los prompts de video (`prompts-video.md`).

## La POLA MADRE (creadora nueva)

Si el MCP de Higgsfield está conectado, la genera Claude con Soul (`higgsfield.md`): 4 opciones y la persona elige.
Si no, es la primera tarjeta (plantilla A de `plantillas.md`, sin referencias) y la persona genera 4 en Flow y baja la
que más le guste a `entrantes`. La elegida se guarda como `creadora.jpg` en la carpeta del trabajo **antes** de escribir
el resto de la tanda.
