# Receta · Escenas del producto

Tomas donde el protagonista es el producto: macros, el frasco en la casa, la mano que lo agarra, el unboxing,
el original contra la copia.

## Qué hace falta (pedir solo lo que no esté)

- **Dos fotos de verdad del producto, de celular:** una de frente y otra en la mano. Si hay varias presentaciones, todas.
  El PNG sin fondo de la web suele ser un **render** y sirve solo para leer el texto de la etiqueta (ver abajo).
- Datos reales que la imagen no muestra: **tamaño** (alto en cm), color de la cápsula, del polvo o de la crema, cómo viene el envío.
- Qué escenas quiere (lista de abajo) y cuántas.

## ¿Foto de verdad o render? (22-12, G57) · mirar `ejemplos/producto-render-vs-real.jpg`

Con un render de referencia, la IA copia siempre el mismo brillo blanco de estudio, la tapa lisa y el degradado
perfecto: el frasco queda «pegado» aunque la escena sea real. Fue lo que más cambió el resultado.

- **Señales de render:** fondo transparente o liso, brillo perfecto, ninguna imperfección.
- **Si es un render:** buscar material filmado del cliente (banco de clips, videos de creadores, unboxing) y sacar
  **2 cuadros**, uno de frente y otro en la mano. Si no hay, pedirle a la persona una foto con el celular. Se le avisa.
- **El producto se describe como material**, no solo «el frasco de la imagen»: «plástico granate casi negro, tapa mate
  con estrías, etiqueta satinada pegada, reflejos largos de la ventana, brillo distinto en cada frasco».
- **El texto de la etiqueta, exacto y entre comillas** en el prompt, y el frasco a una distancia parecida en todos los planos.

**Cambiar el producto en una imagen ya aprobada (bloque azul):** si la imagen base tiene el frasco viejo, la IA hereda
su forma aunque se le pase la foto nueva. Se tapa el frasco viejo con un **bloque azul liso** del mismo tamaño y se
dice: «el bloque azul es una marca: ahí va el frasco real, de la misma altura y apoyado en el mismo punto. No queda nada azul».

**Cuántas unidades:** una sola, salvo que la referencia muestre más **y** la persona o el guion lo pidan. Lo que se
vende de verdad lo dice la web (`entender.md`).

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

## Si piden copiar la referencia

En b-roll de producto la referencia se calca (`adaptacion-fiel.md`, «B-roll de producto»): su cuadro va como primera
imagen, se cuentan los objetos y los planos que faltan se hacen editando los ya calcados.

## Si el frasco gira en el clip

Al girar, el video inventa otra etiqueta y hasta una tabla en inglés atrás. Se genera **al revés**: el clip arranca
con la etiqueta de frente y gira hacia afuera; después se da vuelta y termina con la etiqueta bien. En `prompts.json`
ese clip lleva `"invertir": true` (`vids.py` lo da vuelta solo; a mano: `vids.py invertir <trabajo> <ID>`). Mirar el
giro cuadro por cuadro y recortar lo que haya inventado.

## Marcas inventadas (los envases que no son del cliente) · mirar `ejemplos/generico-vs-marca-inventada.jpg`

La regla está en `REGLAS.md` («Ningún producto genérico en cuadro»). Así se hace:

1. **En la ficha**, anotar todos los envases que aparecen y ponerle a cada uno una marca inventada.
2. **Buscar el nombre en internet** antes de usarlo, para asegurarse de que no exista. Es una búsqueda común, no un registro de marcas.
3. **Generar el envase solo**, de frente y sobre una mesa. Se elige y se guarda en `_base/`.
4. **Usar esa imagen de referencia** en cada plano: «una lata EXACTAMENTE igual a la de la segunda foto, con el nombre
   de frente, nítido y bien escrito».
5. **Decir el tamaño real:** «lata de 12 cm, la mitad de alto que el frasco».
6. **Revisar de cerca:** nombre bien escrito, ninguna palabra de más y ningún parecido con una marca real.
7. **Avisarle al editor** en las notas que esas marcas son inventadas a propósito.

Plantilla: `[envase y tamaño] + marca inventada «[NOMBRE]» + "diseño de marca grande de supermercado, profesional" +
[color de fondo] + [dibujo o foto] + [cómo es la letra] + [datos chicos] + NEGATIVE con el color de la marca real más conocida.`

```
Fotografía real de producto, vertical: UNA lata de gaseosa cola de 354 ml, de aluminio, parada sobre una mesa blanca
de cocina, de frente, luz de ventana. Es una marca inventada llamada «Zorbal», con diseño de marca grande de
supermercado, profesional: fondo azul noche metalizado, una ola diagonal naranja intenso que cruza la lata, burbujas
finas, y el logotipo «Zorbal» grande en letra blanca gruesa, redondeada e inclinada con contorno naranja, escrito en
horizontal y perfectamente legible; debajo, chico, «COLA», y abajo «354 ml». Impresión real sobre aluminio, brillos,
gotitas de condensación.
NEGATIVE: sin rojo, sin otras marcas, sin parecerse a ninguna gaseosa conocida, sin más texto, sin manos.
```

**Colores que llevan a una marca real** (si aparece otro caso, se suma acá):

| Producto | Evitar | Usar |
|---|---|---|
| Chocolate | Violeta con letra manuscrita (salió parecido a una marca real) | Bordó, crema y cobre, letra recta en mayúsculas |
| Gaseosa cola | Rojo con letra blanca | Azul noche y naranja |

Nombres ya usados (G60, buscados el 22-12): Zorbal (cola), Mordiski (galletitas), Chocorel (chocolate), Gomilú (gomitas).

## Revisar

Envases de al lado: todos con marca inventada y diseño, ninguno parecido a una marca real, la comida en paquetes ·

Etiqueta idéntica a la real (texto, colores, forma) y no espejada · las unidades que corresponden (una, salvo que se pidan más) · el frasco no parece un recorte pegado ·
tamaño creíble contra la mano · la mano es la que corresponde · mesa y fondo caros · nada de otra marca.
