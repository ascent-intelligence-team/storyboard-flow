# Receta · Editar una imagen o copiar una captura

Dos pedidos que se resuelven igual: una imagen que ya existe va como referencia y el prompt dice qué se conserva
y qué cambia.

## A · «Me gusta, pero cambiale esto» (editar una imagen aprobada)

Qué hace falta: la imagen y **qué cambia** (una sola cosa por vez funciona mejor).

- Referencia: solo esa imagen. Si el cambio es poner el producto, también la foto del producto.
- El prompt dice primero lo que **no** cambia y después lo único que cambia.
- Id: el de la imagen con un sufijo (`C2piel`, `P3Bmano`). La original no se pisa.

```json
{"titulo": "<marca> · arreglos", "out": "arreglos", "count": 2, "refs": [],
 "prompts": [
  {"id": "C2piel", "refs": ["creadora/C2_1.jpg"], "json": {
    "edicion": "Es EXACTAMENTE la misma foto de la imagen: la misma mujer, la misma cara, el mismo pelo, la misma ropa, el mismo lugar, el mismo encuadre y la misma luz.",
    "cambio": "LO ÚNICO que cambia es la piel de la cara: cutis cuidado y luminoso, sin líneas de expresión marcadas ni ojeras, con textura real de piel (poros visibles, nada de filtro ni de plástico).",
    "reglas": "Misma calidad de foto de celular. Sin texto, sin logos."}}
 ]}
```

Sirve para: piel, ropa, color de algo, sacar un objeto, cambiar el fondo, corregir una mano.
**No sirve para cambiar mucho el cuerpo** (lo conserva): para eso, foto nueva con la imagen como referencia de
identidad, como en `antes-despues.md`.

## B · «Hacé esta captura igual, pero con lo nuestro»

Qué hace falta: la captura o el cuadro a copiar, y nuestra creadora o nuestro producto (lo que corresponda).

- La captura va como referencia **de encuadre**, con el campo `encuadre`.
- Se hacen 2 a 4 variantes. Si la captura no es 9:16, recortarla antes.
- Si la captura muestra a una persona real o la marca de otro: se copia solo la idea y el encuadre, nunca la cara ni la marca.

```json
{"id": "X1", "refs": ["creadora/ELEGIDA.jpg", "captura.jpg"], "json": {
  "encuadre": "Copiá SOLO el encuadre, la distancia y la pose de la segunda imagen. NO copies la persona, la ropa, el fondo ni ningún producto o texto que tenga.",
  "creadora": "EXACTAMENTE la mujer de la primera imagen.",
  "escena": "…lo que pasa en nuestra versión…",
  "camara": "Foto real de celular, vertical 9:16, luz natural. Sin texto, sin logos."}}
```

## Lo que no se genera

Testimonios, reseñas, comprobantes o resultados de clientes inventados y mostrados como reales: no se hacen.
Las reseñas y la tienda se graban de la web real del cliente. Ver REGLAS.md, «Lo que no se hace».
