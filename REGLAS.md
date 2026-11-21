# REGLAS · lo que Jeis aprobó y lo que rechazó

Este archivo es **la memoria del equipo**. Cada error que Jeis marque se convierte en una línea acá, y desde ese
momento ningún chat lo repite. Se lee entero antes de escribir un solo prompt.

## El look (todas las imágenes y clips)

- **UGC real, autograbado.** Una creadora a la que le pagamos se grabó sola con su iPhone. Formas reales de grabarse:
  - selfie con el brazo estirado;
  - POV mirando hacia abajo;
  - celular apoyado en la mesa de luz o en un estante;
  - mini trípode;
  - frente al espejo.
  Nunca parece producción de estudio.
- **Clase media alta, siempre.** Departamento de Palermo:
  - madera clara, lino blanco, plantas grandes, ventanal, mesada de mármol o piedra;
  - **nunca** una mesada cuarteada, un lavadero, una pared vieja o algo roto;
  - el lugar tiene sentido para la escena: la crema de piernas va en el dormitorio o el baño, no en una cocina cualquiera.
- **Luz natural de media mañana desde una ventana.** La cara bien iluminada y los blancos limpios. Nada amarillo, gris ni apagado.
- **La creadora se ve fresca y linda:**
  - piel luminosa, sin ojeras, maquillaje natural suave;
  - si sale "recontramatada", se rehace.
- **Muchas tomas macro:**
  - la crema en la mano, la textura, el frasco en la mesa de luz, la mano que lo agarra;
  - las macro se piden sin la referencia de la creadora (solo el frasco o nada), para que no aparezca su cara.
- **Sin texto** en la imagen: los carteles los pone el motor después.

## Errores que ya pasaron (y cómo se evitan)

| Error | Cómo se evita |
|---|---|
| Tres brazos (sostiene el celular y además señala) | El prompt dice **qué hace cada mano**: «una mano sostiene el celular, fuera de cuadro; la otra sostiene el frasco». En selfies de espejo: «exactamente dos brazos». |
| Manos deformes o seis dedos | «manos naturales con cinco dedos» en todos los prompts con manos. Si sale mal, se rehace. |
| Frasco inventado, etiqueta cambiada o al revés | El frasco siempre lleva su foto real como ref y la frase «EXACTAMENTE el frasco de la imagen, etiqueta nítida y legible, sin palabras extra». La etiqueta al revés (espejo) se descarta. |
| El frasco aparece donde no va | Las refs por defecto se le pegan a todos los prompts. En un plano sin producto: `"refs": []` o solo la ref que corresponde. |
| Se copió la persona o la ropa de la referencia | Si se usa un cuadro de la ref como guía: «copiá SOLO el encuadre y la pose; NO copies la persona, la ropa ni el fondo». |
| La celulitis o el problema no se ve | Se nombra concreto y visible: «hoyuelos de piel de naranja marcados que se notan a simple vista, sin deformar». |
| Storyboard repetido (la misma foto de ella 6 veces) | Cada plano cambia algo: lugar, distancia (macro, medio, cuerpo entero), forma de grabarse o acción. |
| Producto para la cara (anti-age) y la creadora con arrugas marcadas | Si el producto promete piel o cara, la creadora tiene el cutis cuidado: sin líneas marcadas, sin ojeras, luminosa, con textura real (no filtro ni plástico). Si una creadora gusta pero tiene arrugas: se edita LA MISMA foto («lo único que cambia es la piel»), no se genera otra. |
| Una ref de la referencia mete su producto en la escena | Si el cuadro guía tiene el frasco de la competencia, puede colarse: descartar esa imagen o recortar el cuadro guía. |
| El frasco sale gigante en la mano (POV) | Decir el tamaño real: «pote de 60 cápsulas de ~9 cm, entra en la palma y los dedos lo rodean». Comparar con una mano antes de animar. |
| Una mano que no es de la creadora (hombre, otro color de piel) | En TODO clip con manos, describir la mano: «mujer de 50, piel clara, uñas cortas nude, manga de cárdigan beige», aunque la creadora no salga en cuadro. |
| El trucho igual al original | La copia tiene que notarse a simple vista: plástico translúcido barato, tapa de otro color, impresión pixelada, letra cambiada. Sin stickers despegados (se ve armado). |
| Unboxing «armado» (diario, caja de catálogo) | Como llega de verdad en Argentina: sobre negro de envío con etiqueta y código de barras y bolsita de burbujas. |
| Texto o logos que aparecen solos | «Sin texto, sin logos» en todos los prompts. |

## Clips (Flow video)

- Se anima **el cuadro aprobado**: si la foto está bien, el clip falla mucho menos.
- **La creadora habla en la generación.** Se le pasa el diálogo exacto y un bloque de voz **idéntico en todos los clips**
  (edad, acento porteño, tono). Nunca se reemplaza su voz por otra.
- Clips de **6 s** (menos errores que 8). Omni para que hable; Veo 3.1 Lite (5 créditos) para macro y b-roll.
- **Tope de créditos**: ninguna tanda pasa los 100 sin el ok de Jeis (`max_creditos` en el json).

## Compliance (Meta)

- El antes/después de cuerpo es delicado: se avisa siempre.
- No se promete curar una enfermedad (lipedema, várices): se habla de cómo se ve o cómo se siente la piel.
- Las marcas de la competencia no se muestran. El producto es siempre el real.

## Cómo se agrega una regla

Cuando Jeis marca algo («salió con tres brazos», «se ve pobre»), se agrega una fila a la tabla, con el error y cómo
se evita. Después se sube la versión (`VERSION`) y se publica, para que le llegue a todo el equipo con `actualizar.ps1`.
