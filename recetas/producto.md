# Receta · Escenas del producto

Tomas donde el protagonista es el producto: macros, el frasco en la casa, la mano que lo agarra, el unboxing,
el original contra la copia.

## Qué hace falta (pedir solo lo que no esté)

- La **foto real del producto**, lo más limpia posible (PNG sin fondo es ideal). Si hay varias presentaciones, todas.
- Datos reales que la imagen no muestra: **tamaño** (alto en cm), color de la cápsula, del polvo o de la crema, cómo viene el envío.
- Qué escenas quiere (lista de abajo) y cuántas.

## Las escenas que más se usan

| Escena | Claves del prompt |
|---|---|
| Macro en la casa | El frasco en la mesa de luz, la isla de mármol o la repisa del baño. Nadie en cuadro. Material nombrado (mármol, roble, lino). |
| La mano que lo agarra | Una sola mano en cuadro, descrita (edad, piel, uñas, manga). El frasco entra en la palma. |
| POV tamaño real | Primera persona mirando hacia abajo, el frasco en la mano: «pote de ~9 cm, los dedos lo rodean». |
| Contenido | La cápsula en la palma, el polvo en la cuchara, la crema en los dedos: con el color real. |
| Unboxing | Como llega de verdad en Argentina: sobre negro de envío con etiqueta y código de barras, bolsita de burbujas. Sin logos de correo ni de tiendas. |
| Original contra copia | Los dos en la mano o sobre la mesa. La copia se nota a simple vista: plástico translúcido barato, tapa de otro color, impresión pixelada, letra cambiada. Sin stickers despegados. |
| En el celular | La web o la tienda del cliente en la pantalla: eso se **graba de verdad**, no se genera. |

## Cómo se arma

- Referencia: **solo el producto** (`"refs": ["frasco.png"]`). Si entra la creadora en cuadro, es UGC: `ugc.md`.
- Frase fija del producto: «EXACTAMENTE el frasco de la imagen, etiqueta nítida y legible, sin palabras extra, sin agregar unidades».
- Para la copia trucha hace falta su propia referencia: primero se genera el frasco trucho solo (fondo liso), se elige, y esa imagen pasa a ser la referencia de la copia en las escenas comparadas.
- Ids `PR1`, `PR2`… (no `P1`: esos son planos de storyboard), carpeta `producto`.

```json
{"titulo": "<marca> · producto", "out": "producto", "count": 2, "refs": ["frasco.png"],
 "prompts": [
  {"id": "PR1", "json": {
    "producto": "EXACTAMENTE el frasco de la imagen, etiqueta nítida y legible, sin palabras extra, una sola unidad. Tamaño real: unos 9 cm de alto.",
    "escena": "El frasco sobre una mesa de luz de roble claro, al lado de un libro y un vaso de agua. Cama tendida con lino blanco al fondo, algo desenfocada. Nadie en cuadro.",
    "camara": "Foto real de iPhone en diagonal desde arriba, vertical 9:16, luz natural de media mañana. Sin texto agregado, sin logos."}},
  {"id": "PR2", "json": {
    "producto": "EXACTAMENTE el frasco de la imagen, etiqueta nítida, una sola unidad, tamaño real (unos 9 cm).",
    "escena": "Unboxing sobre una isla de mármol: un sobre negro de envío recién abierto, con su etiqueta blanca y código de barras, una bolsita de burbujas al costado y el frasco recién sacado en la mano de una mujer de 50 años, piel clara, uñas cortas nude. Una sola mano, cinco dedos.",
    "camara": "POV de celular mirando hacia abajo, vertical 9:16, luz de ventana. Sin logos de correo ni de tiendas."}}
 ]}
```

## Revisar

Etiqueta idéntica a la real (texto, colores, forma) y no espejada · una sola unidad salvo que se pidan más ·
tamaño creíble contra la mano · la mano es la que corresponde · mesa y fondo caros · nada de otra marca.
