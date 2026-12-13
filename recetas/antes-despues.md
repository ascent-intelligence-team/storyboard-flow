# Receta · Antes y después

Pares de fotos tipo «selfie frente al espejo» de la misma persona, antes y después, con un cambio visible pero creíble.

## Primero, lo que no se negocia

- Son **imágenes ilustrativas**, no el resultado de un cliente real. Se entregan con la leyenda
  «Imagen ilustrativa · Los resultados pueden variar» (la pone `pares.py`).
- **Nada de testimonios, nombres ni chats inventados** acompañando las fotos como si fueran de clientes reales.
- **Avisarle a la persona**: Meta restringe el antes/después de cuerpo en anuncios; puede frenar la cuenta publicitaria.
- Sin cara (el celular la tapa) y sin ropa interior.

## Qué hace falta (pedir solo lo que no esté)

- Producto y **qué cambio** promete (peso, piel, pelo…) y en **cuánto tiempo** (2 o 3 meses es lo creíble).
- Quiénes: sexo, rango de edad, país y tipo de casa. Cuántos pares (por defecto 10).
- Dónde se entrega.

## Paso 1 · Los «antes» (personas distintas de verdad)

Cada caso es otra persona: contextura, edad, pelo, vello, piel; otro lugar de la casa; otra ropa; **otro celular**
(Samsung, Motorola, Xiaomi, iPhone: no todos tienen iPhone). Ids `A01`…`A10`, carpeta `antes`, `count: 2`.

```json
{"titulo": "<marca> · antes", "out": "antes", "count": 2, "refs": [],
 "prompts": [
  {"id": "A01", "json": {
    "persona": "Hombre argentino de 48 años con unos 12 kilos de más: alto y de huesos largos, brazos y piernas flacos pero con panza redonda que sobresale, poco pelo en el pecho, piel muy blanca. Nada de obesidad mórbida, nada de músculos marcados. Postura natural.",
    "celular": "Se saca la foto con un Samsung Galaxy negro con funda transparente.",
    "ropa": "sin remera y con short de algodón gris",
    "lugar": "Casa de clase media alta en Buenos Aires: vestidor de madera clara con camisas colgadas y espejo de cuerpo entero.",
    "foto": "Foto REAL sacada con el celular frente al espejo, como la que un hombre se saca para registrar su cambio físico: luz natural de ventana, grano de celular, encuadre algo torcido, nada de estudio ni de gimnasio. Vertical 9:16. El celular TAPA la cara (no se ve la cara). Cinco dedos naturales. Sin texto, sin logos visibles."}}
 ]}
```

La persona elige **un «antes» por caso** en el centro de control (E).

## Paso 2 · Los «después» (foto NUEVA, no la misma editada)

Lo que se aprendió: si se pide «la misma foto con menos panza», el cuerpo casi no cambia. Funciona pedir una
**foto nueva** y usar el «antes» elegido **solo como referencia de quién es y dónde está**. Y describir el cambio
concreto y generoso (10 a 15 kilos para que se vea un cambio de 2 o 3 meses), sin pasarse a cuerpo de gimnasio.

Ids `D01`…, carpeta `despues`, cada prompt con su «antes» como única referencia.

```json
{"titulo": "<marca> · después", "out": "despues", "count": 2, "refs": [],
 "prompts": [
  {"id": "D01", "refs": ["antes/A01_2.jpg"], "json": {
    "uso_de_la_imagen": "La imagen es SOLO referencia de quién es (pelo, brazos, vello, piel), del vestidor, del short gris y del celular negro. NO copies su panza.",
    "cuerpo_ahora": "3 meses después, 12 kilos menos. El abdomen se ve PLANO: ya no hay panza redonda, no hay pliegue sobre el short, la cintura del short le queda floja. Cintura más angosta, sin rollitos a los costados, postura más erguida. Mismo vello. Hombre común de 48 años, sin abdominales marcados ni músculos de gimnasio.",
    "foto": "Selfie frente al mismo espejo del vestidor, mismo celular negro tapando la cara, mismo short gris. Foto REAL de celular: luz natural, grano, encuadre algo torcido. Vertical 9:16. Cinco dedos naturales. Sin texto."}}
 ]}
```

Si un «después» queda casi igual al «antes»: subir los kilos y nombrar tres cosas visibles que cambian.
Si parece otra persona o parece falso: repetir nombrando más rasgos y objetos del «antes» que se mantienen.

## Paso 3 · Armar los pares

La persona elige un «después» por caso. Con las dos elecciones se escribe `pares.json` y se arma la entrega:

```json
[{"n": "01", "antes": "antes/A01_2.jpg", "despues": "despues/D01_1.jpg"}]
```

```bash
"$PY" "$H/pares.py" "<trabajo>"
```

Deja `ENTREGA/lado a lado/antes-despues-01.jpg` (1080x1920, con la leyenda) y `ENTREGA/sueltas/` (cada foto sola).
Mostrar la carpeta `ENTREGA/lado a lado` en el centro de control y abrírsela a la persona.

## Revisar

El cambio se ve a primera vista y es creíble · es la misma persona (rasgos, vello, piel) en el mismo lugar con la
misma ropa y el mismo celular · no se ve la cara · manos bien · nadie en ropa interior · personas y casas variadas.
