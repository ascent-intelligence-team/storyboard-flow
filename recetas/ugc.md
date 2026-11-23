# Receta · Escenas UGC de la creadora con el producto

Tomas que parecen grabadas por ella misma con el celular: mostrando el producto, usándolo, contando algo.
Sirven como b-roll, como primer cuadro de un clip o como imagen de anuncio.

## Qué hace falta (pedir solo lo que no esté)

- La **creadora** (polaroid aprobada: `creadora/ELEGIDA.jpg`). Si no hay, primero `polaroid.md`.
- La **foto real del producto**.
- Qué es el producto y **cómo se usa** (se toma, se aplica en la piel, dónde): de eso salen las escenas.
- Cuántas escenas (por defecto 8 prompts con `count: 2`) y si hay alguna en especial.

## Cómo se arma

- Cada escena es **otra forma de grabarse y otro momento**: no ocho selfies en la cocina.
  Ideas: selfie mostrando el frasco · frente al espejo del baño · celular apoyado en la mesa de luz mientras lo abre ·
  POV de su mano agarrándolo de la isla · sirviéndose la cápsula con un vaso de agua · aplicándose la crema ·
  guardándolo en la cartera · leyéndole la etiqueta a la cámara.
- **Cada mano con su tarea** (la regla de los tres brazos) y la mano descrita aunque no salga la cara.
- **Tamaño real del producto** dicho en el prompt (centímetros y cómo lo rodea la mano).
- Con cara: referencias creadora + producto. Sin cara (POV, macro): **solo el producto**.
- Ids `U1`, `U2`…, carpeta `ugc`.

```json
{"titulo": "<marca> · UGC con el producto", "out": "ugc", "count": 2,
 "refs": ["creadora/ELEGIDA.jpg", "frasco.png"],
 "prompts": [
  {"id": "U1", "json": {
    "creadora": "EXACTAMENTE la mujer de la primera imagen: misma cara, mismo pelo.",
    "producto": "EXACTAMENTE el frasco de la segunda imagen, etiqueta nítida y legible, sin palabras extra. Tamaño real: unos 9 cm, la mano lo rodea.",
    "escena": "Selfie en su cocina: una mano sostiene el celular fuera de cuadro, la otra levanta el frasco a la altura del hombro y lo muestra a cámara con una sonrisa tranquila. Exactamente dos brazos, manos naturales con cinco dedos.",
    "lugar": "Cocina luminosa de clase media alta, isla de mármol blanco, ventanal.",
    "camara": "Cuadro de video de cámara frontal de iPhone, vertical 9:16, luz natural, leve grano. Sin texto, sin logos."}},
  {"id": "U2", "refs": ["frasco.png"], "json": {
    "producto": "EXACTAMENTE el frasco de la imagen, etiqueta nítida. Tamaño real: unos 9 cm.",
    "escena": "POV mirando hacia abajo: la mano derecha de una mujer de 50 años, piel clara, uñas cortas nude, manga de cárdigan beige, agarra el frasco de la isla de mármol. Una sola mano en cuadro, cinco dedos.",
    "camara": "Foto real de iPhone en primera persona, vertical 9:16, luz de ventana. Sin texto agregado."}}
 ]}
```

## Revisar

Dos brazos, manos bien, etiqueta idéntica y no espejada, tamaño del frasco creíble, la mano es de ella,
lugar caro, y que las escenas sean de verdad distintas entre sí.
Si después se van a animar: elegir las que tienen una acción clara para continuar y dejarle a la persona los prompts para copiar (`prompts-video.md`).
