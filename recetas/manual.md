# Receta · Modo manual (la persona genera a mano y el centro de control le da todo listo)

Es el modo por defecto (`"modo": "manual"` en `local/config.json`), y el único en Director Ascent Manual. La calidad
la ponen la ficha y las plantillas LOCK: la persona hace solo lo que hacía gflow — **copiar, pegar, generar y traer**.
Decirle **un paso por vez**.

## Cómo lo ve la persona (paso «1 · Generar», vista «Una por una», 13-12)

Una tarjeta por vez, con los pasos en orden y **un solo botón grande que avanza solo** (o la barra espaciadora):

1. **Copiar «creadora»** → la pega en Flow con Ctrl+V (una por cada referencia: creadora, producto…).
2. **Copiar el prompt** → lo pega y genera en vertical 9:16.
3. **Traé la que te gustó** → en Flow toca **«Descargar»** en la imagen y **entra sola a la tarjeta abierta** (el centro de control mira la carpeta Descargas; se cambia con «Cambiar carpeta»). También puede arrastrarla
   a la página. (En Flow no existe «copiar imagen»: por eso se descarga.) Si entró una que no era: «Quitar la última».
   Se guarda sola como `sb/<ID>_<n>.jpg`, **queda elegida**
   (copia en `aprobadas/`) y la tarjeta se marca hecha. Puede bajar más de una; pasa a la siguiente con el botón grande.

Arriba: **«Abrir Flow con el control flotante»** abre Flow y deja un panel chico **siempre encima** (el control flotante), con el botón
de copiar y la zona para pegar: la persona trabaja en Flow y no cambia de ventana. «Ver todas» muestra la cuadrícula (ahí se arrastra cada imagen sobre su tarjeta).
El paso **«Videos»** funciona igual: copiar la imagen (primer cuadro), copiar el prompt, generar, y al descargar el
clip queda solo en `videos/<ID>.mp4`. Para videos conviene el control flotante: copia y pega sin salir de Flow.

**No hay que mover nada a mano**: lo que la persona descarga mientras tiene abierta la vista «Una por una» llega directo
a la tarjeta abierta (imágenes en Generar, videos en Videos). El original queda en Descargas; con el botón «Copia / Mueve» se elige que lo saque de ahí (para quien hace muchos
packs y no quiere Descargas llena). «Cambiar carpeta» elige otra carpeta y «Apagar» vuelve a arrastrar a mano.

## Circuito

1. Paso 1 (`entender.md`) confirmado y tanda escrita con las plantillas de `plantillas.md`.
2. `"$PY" "$H/manual.py" prompts "<trabajo>/tanda.json"` → arma `tarjetas.json` e imprime el link (`&vista=tarjetas`).
3. Pasarle el link y decirle, tal cual (corto):
   - «Abrí el centro de control y tocá "Abrir Flow con el control flotante". En Flow, entrá a un proyecto y elegí imagen, vertical 9:16.»
   - «Apretá el botón grande (o la barra espaciadora): copia lo que hay que pegar en Flow, en orden. Pegás con Ctrl+V.»
   - «Cuando sale la que te gusta, tocá Descargar en Flow: entra sola a la tarjeta. Después apretá el botón grande para la siguiente.»
   - «Cuando termines todas, decime "listo".»
4. Con el «listo»: armar la hoja (`hoja.py` sobre `sb/`) y revisar con REGLAS.md (manos, etiqueta legible, que no se
   vea el celular, lugar, luz). Si una falla, corregir el prompt de esa tarjeta (mismo id: se marca «Corregido ·
   copialo de nuevo») y decirle cuál regenerar. Si tocó **T** (otra toma), está en `otra_toma.json`.
5. Después, los prompts de video (`prompts-video.md`), con las imágenes de `aprobadas/`. Si de una tarjeta trajo dos,
   para el video se usa la última, salvo que diga otra cosa.

Si alguna imagen llegó por otro lado (la bajó a Descargas o a `entrantes/`), sigue andando lo de antes:
`manual.py entrantes "<tanda>"` (la trae de Descargas y arma `entrantes/_hoja.jpg`) y
`manual.py asignar "<tanda>" 1=H1 2=B3`.

## La POLA MADRE (creadora nueva) · con Higgsfield

Mirar `"$PY" "$H/modo.py"` → la línea «Higgsfield»:

- **`manual`** (por defecto en Director Ascent Manual): la POLA MADRE es una tarjeta para **Higgsfield → Soul**.
  En la tanda, ese prompt lleva `"donde": "higgsfield"` y ninguna referencia (plantilla A de `plantillas.md`).
  La tarjeta muestra «Abrir Higgsfield con el control flotante»; la persona pega el prompt en Soul (vertical 9:16, 4 imágenes),
  copia la que le gusta y la pega en la tarjeta. Esa imagen se copia como `creadora.jpg` en la carpeta del trabajo
  **antes** de escribir el resto de la tanda.
- **`conectado`**: la genera Claude con el conector (`higgsfield.md`), con la comprobación de `balance` de SKILL.md.
  Si el conector no responde: frenar y preguntar, nunca pasar solo a otra cosa.

Para cambiarlo: «conectá Higgsfield» → `modo.py higgsfield conectado` (antes, la persona conecta el conector en
Configuración → Conectores → Higgsfield); «Higgsfield a mano» → `modo.py higgsfield manual`.
Los planos de cuerpo sin cara (POV de piernas) también pueden ir a Higgsfield con `"donde": "higgsfield"`.
