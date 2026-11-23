# CLIPS · animar las imágenes aprobadas (gasta créditos)

**Los clips cuestan créditos de la cuenta de Flow. Solo se generan cuando Jeis lo pidió para ese trabajo.**
Si un editor los pide por su cuenta: frenar y decirle que necesita el ok de Jeis y una cuenta con créditos.
Las imágenes, en cambio, no gastan nada.

```bash
"$PY" "$H/pegador_video.py" "<trabajo>/clips.json"            # en segundo plano
"$PY" "$H/pegador_video.py" "<trabajo>/clips.json" C1 C4      # solo esos clips
```

```json
{"profile": "trabajo", "out": "clips", "max_creditos": 100,
 "clips": [{"id": "C1", "frame": "aprobadas/P1A_2.jpg", "model": "omni_flash", "duration": 8,
            "json": {"accion": "…", "dialogo": "…", "voz": "…"}}]}
```

- Cada clip lleva su `model` y su `duration`. `omni_flash` (8 o 10 s) cuando la persona habla; `veo_3_1_lite` (6 s) para macro y b-roll.
- **Costos medidos con el saldo (21-11): Lite ≈ 11 créditos por clip de 6 s. Omni es más caro: mirar «gastado en esta tanda» en el log.** El pegador lee el saldo al arrancar y al terminar.
- `max_creditos` es el tope de la tanda: lo que no entra, queda afuera. Ninguna tanda pasa los 100 sin el ok de Jeis.
- **Primero una prueba de UN clip hablado.** Mostrar el resultado y el gasto real; recién después la tanda entera.
- Se anima la imagen aprobada (`frame`). La creadora habla en la generación: el diálogo exacto y el mismo bloque de voz en todos los clips.

## Cómo NO pagar dos veces (pasó el 20-11: ~250 créditos perdidos)

- A veces Chrome pierde la respuesta del envío: Flow genera y cobra el clip, pero el pegador no recibe su id (el log dice «no confirmó»). **Ese clip NO se vuelve a mandar.** El pegador lo busca al final en el proyecto por su prompt y lo baja.
- El proyecto queda guardado en el json: si se relanza, va al mismo proyecto. Antes de pagar, el pegador mira el proyecto, y lo que ya está generado lo baja sin volver a mandarlo. Lo que ya está en `clips/` tampoco se manda.
- Auditar un proyecto (cuántas veces se generó cada clip) y bajar lo que falte, gratis:
  `"$PY" "$H/auditar_proyecto.py" "<trabajo>/clips.json" <proyecto> --bajar`
- Si un clip igual no bajó: `"$PY" "$H/rescatar_clips.py" <proyecto> "<trabajo>/clips" nombre=mediaid` (sin gastar).

## Cuando no hay créditos en Flow

Google Vids (vids.google.com) tiene su propio cupo mensual de video con Omni, aparte de los créditos de Flow
(en el plan Ultra más grande, 10.000 segundos por mes según Google; no muestra cuánto queda). Ahí se genera a mano:
se sube la imagen aprobada como primer cuadro y se pega el prompt en JSON. Esta skill no lo automatiza.

Los clips terminados van después al editor (CapCut) o al motor de montaje.
