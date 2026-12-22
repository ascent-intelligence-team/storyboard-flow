# Receta · Plantillas de imagen (formato LOCK, método Alfred adaptado a las reglas de Jeis)

Toda imagen se escribe con una de estas plantillas. Las partes fijas (estilo, luz, calidad, negativos) **no se
reescriben**: se copian. El editor solo completa lo que va entre corchetes. Así todos los editores sacan lo mismo.

En la tanda, el prompt va en `"text"` (no en `"json"`), con los bloques tal cual.

**Siempre, en todas:** cero texto en la imagen (los carteles van en edición) · casa de clase media alta / alta
argentina, linda pero creíble (nada de lujo exagerado, nada barato) · la persona fresca, maquillaje leve, nunca
demacrada · luz natural de costado, sin contraluz · look de celular real · personas argentinas.

---

## A · POLA MADRE (creadora o personaje NUEVO, sin referencia de cara)

Motor: **Soul** (sin referencias). Pedir 4 opciones y que la persona elija una: esa es la POLA MADRE.
**Soul es solo para esto** (21-12 Jeis): una madre por cada persona nueva del video (si hay tres personas, tres
madres). Después, cada persona se pone en sus escenas en Flow, con su madre como referencia (plantilla B).

Lo que Soul hace mal con las personas, y cómo se pide (diciembre):

| Si se escribe… | Sale… | Se pide así |
|---|---|---|
| «carismática», risa | a carcajadas | cara neutra y agradable, boca cerrada. La emoción va en cada escena |
| «sin maquillaje» | demacrada | maquillaje leve y natural, descansada |
| «overcast», «uneven skin» | cara de enferma | «not a model», piel sana con color cálido, luz de ventana |
| «Spanish man» (España) | inglés o americano | ojos oscuros, cejas negras gruesas, piel mediterránea **clara** (con «olive-brown» salen árabes), casa española |
| selfie muy cerca con sol duro | modelo de catálogo | «Candid frame from a home video of a 45 year old man from <ciudad>. Ordinary pleasant man, not a model, rested, average build», ropa de casa, luz de ventana |

Clientes de Argentina: rasgos comunes en Argentina, aunque la referencia muestre otra etnia.
**La madre se revisa como cualquier plano** antes de seguir: sin logos inventados, sin laptop, sin franjas negras.

```
POLA MADRE [NOMBRE]

Captura de un video selfie grabado con la cámara frontal de un iPhone, sin editar, sin filtros: la imagen ES lo que
ve esa cámara, el espectador está en el lugar del teléfono. [Mujer/Hombre] argentin[a/o] de [edad] años, de Buenos
Aires, clase media alta, persona común y real (no modelo), aparenta [rango de edad]. [Rasgos: ojos, cejas, pelo con
color, largo y textura]. Piel cuidada y luminosa con textura real: poros, algunas pecas, líneas finas suaves al
sonreír, sin arrugas marcadas ni ojeras. Maquillaje leve y natural, fresca y descansada. Viste [ropa con personalidad,
nada genérico]. [Accesorios: aros, anillo, reloj]. Está a mitad de una frase, gesto espontáneo. Su brazo estirado
hacia la lente sale por el borde del cuadro, la mano queda fuera de cuadro; la otra mano [gesto]. Detrás: [lugar
concreto de su casa con 3 o 4 objetos reales: biblioteca, plantas grandes, parquet en espiga, sillón de lino]. Luz
natural de ventana desde el costado, cara bien iluminada, sin contraluz. Encuadre de selfie un poco desde arriba,
gran angular de cámara frontal, vertical 9:16, grano leve de celular, fondo casi enfocado.
PROHIBIDO: no se ve ningún teléfono; no es selfie de espejo; sin texto, sin logos, sin marca de agua; sin piel de
plástico; sin estudio.
```

## B · POLA DERIVADA (la creadora en otra escena, con o sin producto)

Motor: **Nano Banana 2**. Referencias: `creadora` (siempre primera) + producto si sale.

```
POLA [ID] — Fotografía hiperrealista vertical 9:16, [cuadro de un video casero / foto] UGC de iPhone.

STYLE LOCK: captura UGC casera de iPhone, mantener 10000% el look de la primera imagen adjunta. Grano real de iPhone,
colores naturales SIN grading, encuadre apenas torcido.
MUJER/HOMBRE LOCK: EXACTAMENTE la persona de la primera imagen: misma cara, mismo pelo, mismos ojos, [accesorio que la
identifica]. Fresca, maquillaje leve, nada demacrada.
OUTFIT LOCK: [la misma ropa / ropa nueva si cambia de lugar o de momento]. Nunca ropa interior.
PRODUCT LOCK — 10000% EXACTO A LA SEGUNDA IMAGEN: [producto, colores, forma], etiqueta nítida, legible y al derecho,
sin palabras extra. Una sola unidad, tamaño real ([comparación con la mano]).
POSE LOCK: [qué hace, qué hace CADA mano, mirada]. Exactamente dos brazos, cinco dedos naturales.
SET LOCK: [lugar concreto de su casa, 3 o 4 objetos reales]. Vivido y ordenado, lindo pero creíble.
FRAMING LOCK: [plano] — [selfie: brazo estirado que sale de cuadro, el teléfono NO se ve / celular apoyado en
[mueble], NO se ve / POV mirando hacia abajo].
LUZ Y CALIDAD LOCK: luz natural de ventana desde el costado, cara bien iluminada, sin contraluz.
NEGATIVE: sin texto, sin subtítulos, sin logos extra, sin marca de agua, sin teléfono visible, sin estudio, sin piel
de plástico, [específicos].
```

## C · B-ROLL / PRODUCTO (sin cara)

Motor: **Nano Banana 2**. Referencia: el producto.

```
B-ROLL [ID] — Foto común de iPhone sin editar, de WhatsApp, vertical 9:16.

PRODUCT LOCK — 10000% EXACTO A LA IMAGEN ADJUNTA: [producto], etiqueta nítida, legible y al derecho (también si está
atrás en el cuadro), sin palabras extra. Una sola unidad, tamaño real.
MANO LOCK: mano de [persona: edad, piel, uñas, anillo/reloj, manga]. Cinco dedos naturales. Sin cara.
POSE LOCK: [acción con el producto].
SET LOCK: [superficie y objetos de todos los días: vaso, cargador, anteojos, libro].
FRAMING LOCK: [POV cenital / macro / encuadre algo torcido].
LUZ Y CALIDAD LOCK: luz natural de ventana, grano de celular, colores neutros de iPhone.
NEGATIVE: sin texto agregado, sin packshot de estudio, sin fondo negro, sin unidades de más.
```

## D · 3D / PIXAR, PIZARRA y otros formatos no realistas

Motor: **Nano Banana 2** (con la imagen de estilo de la referencia si hay). STYLE LOCK del formato (Pixar: «animación
3D estilo Pixar con subsurface scattering, iluminación global»; pizarra: «pizarra verde con tiza blanca escrita a
mano» — en pizarra SÍ va texto porque ES el formato: escribir solo las palabras pedidas y «ninguna otra palabra»).
Siempre negativo contra el estilo que no va («no 2D plano, no anime» en Pixar).
