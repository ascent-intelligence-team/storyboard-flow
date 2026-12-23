# REGLAS de la casa · lo que Jeis aprobó y lo que rechazó

Este archivo es **la memoria del equipo**. Cada error que Jeis marca se convierte en una línea acá, y desde ese
momento ningún chat lo repite. Se lee entero antes de escribir un solo prompt.
Las reglas propias de cada máquina van en `local/REGLAS.md` (suman a estas; si chocan, mandan estas).

## REGLA Nº 1 · El guion no se toca (Jeis 12-12)

El texto del guion es **sagrado**. En la ficha, en los prompts de imagen, en los prompts de video, en la tarjeta de voz
y en todo lo que se le muestra al editor, el guion va **palabra por palabra, tal cual lo escribió el cliente**:

- **Prohibido** cambiar palabras, agregar palabras, sacar palabras, resumir, «mejorar», corregir el estilo, cambiar el
  orden o inventar frases que no están.
- Unir dos líneas en un mismo clip está bien **solo si se copian enteras y en su orden**, sin tocar nada.
- Si algo del guion parece un error, choca con lo que se puede prometer (compliance) o no entra en 8-10 s: **no se
  cambia**. Se le avisa al editor en una línea («la línea X dice "cura la celulitis": eso no se puede prometer, ¿la
  cambiamos?») y se espera su respuesta.
- Solo se modifica cuando **el editor lo pide explícitamente** y solo la parte que pidió. El resto queda igual.
- Las acotaciones entre paréntesis del guion (lo que se ve) también se respetan: guían el plano.

## REGLA · Ningún producto genérico en cuadro (Jeis 22-12)

Todo envase que se vea (lata, botella, paquete, frasco, pote, caja, bolsa de snacks) tiene que parecer **comprado en
un negocio de verdad**. Vale para todos los clientes y formatos.

- **Prohibido:** lata lisa, frasco blanco, caja sin nada, etiqueta vacía, o que diga «COLA», «CHOCOLATE» o «CREMA» y nada más.
- **Prohibido también:** marcas reales, o algo que se les parezca (mismo color, misma letra o mismo dibujo).
- **Lo que va:** una **marca inventada con diseño profesional**: nombre propio, logo, colores, un dibujo o foto en el
  envase y los datos chicos (gramos, ml, sabor).
- **La comida va empaquetada.** Nadie guarda galletitas o caramelos sueltos en un cajón. Suelta, solo si la escena lo
  pide (la que se está comiendo o la que cae en un frasco).
- **La misma marca en todo el video:** se genera el envase una vez y esa imagen es la referencia en todos los planos.
- **El producto del cliente es siempre el real**, con foto de verdad. Ese nunca se inventa.

Un plano con un producto genérico o con una marca real **no se le muestra a la persona**: se corrige antes.
Cómo se hace, paso a paso: `recetas/producto.md`, «Marcas inventadas».

## El look (todas las imágenes)

- **UGC real, autograbado.** Una persona a la que le pagamos se grabó sola con su celular. Formas reales de grabarse:
  - selfie con el brazo estirado;
  - POV mirando hacia abajo;
  - celular apoyado en la mesa de luz o en un estante;
  - mini trípode;
  - frente al espejo.
  Nunca parece producción de estudio.
- **Clase media alta / alta, siempre: lindo pero creíble** (Jeis 12-12: «casa más alta, sin ser extremadamente lujosa
  o poco creíble»). Departamento de Palermo, Belgrano o Recoleta:
  - madera clara, lino blanco, plantas grandes, ventanal, mesada de mármol o piedra;
  - **nunca** una mesada cuarteada, un lavadero, una pared vieja o algo roto;
  - el lugar tiene sentido para la escena: la crema de piernas va en el dormitorio o el baño, no en una cocina cualquiera.
- **Luz natural de media mañana desde una ventana.** La cara bien iluminada y los blancos limpios. Nada amarillo, gris ni apagado.
- **La persona se ve fresca y bien:**
  - piel luminosa, sin ojeras, maquillaje natural suave;
  - si sale «recontramatada», se rehace.
- **Realista no es pobre.** Foto real de celular (grano leve, encuadre algo torcido), pero en un lugar lindo y cuidado.
- **Muchas tomas macro:**
  - la crema en la mano, la textura, el frasco en la mesa de luz, la mano que lo agarra;
  - las macro se piden sin la referencia de la creadora (solo el frasco o nada), para que no aparezca su cara.
- **Sin texto** en la imagen: los carteles los pone la edición después.
- **Variedad.** En un pack, cada imagen cambia algo de verdad: lugar, distancia (macro, medio, cuerpo entero), forma de grabarse o acción. Y no todas las personas son iguales ni usan el mismo celular.

## Errores que ya pasaron (y cómo se evitan)

| Error | Cómo se evita |
|---|---|
| Los que hablan a cámara hablaban lento: clips con segundos de sobra (G60 y G72, 22-12) | Son videos que venden: hablan fluido. Segundos = palabras ÷ 3,5. Antes de generar, `ritmo.py`; después, `revisar_clips.py`. Lento solo si el guion lo pide (`"ritmo": "lento"`) |
| El frasco se veía «recontra falso»: la foto del producto era el render de la web (G57, 22-12) | Antes de generar, mirar si la foto del producto es una **foto de verdad o un render** (fondo liso o transparente, brillo perfecto, ninguna imperfección). Si es render: 2 cuadros de material filmado del cliente; si no hay, **se hace la foto base** realista del producto a partir del render y esa es la referencia (`recetas/producto.md`) |
| Pidieron copiar la referencia y salió otra toma, con un frasco en vez de dos (G57, 22-12) | En b-roll de producto la referencia **se calca**: su cuadro va como primera imagen y **se cuentan los objetos** de cada plano en la ficha (`recetas/adaptacion-fiel.md`) |
| Se mostraron imágenes que no se parecían a la referencia: cinco versiones (G57, 22-12) | Antes de mostrar: `hoja.py --comparar`, la referencia arriba y lo nuestro abajo. Si a simple vista no es la misma toma, se rehace |
| La persona elegida no se veía real (mano gigante, cejas dibujadas) y editar esa foto no cambiaba nada (G60, 22-12) | No editar la foto entera. Recortar **solo la cara**, usarla de referencia y pedir una **foto nueva**: celular a dos metros, cabeza de 1/6 del alto, piel con poros y rojeces, luz de ventana común |
| Se usó Soul para imágenes que no eran la madre (21-12) | **Soul (Higgsfield) es SOLO para las madres**: una POLA MADRE por cada persona nueva del video. Todo lo demás va en Flow, con la madre como referencia |
| La madre salió con un logo inventado, una laptop o franjas negras, y se siguió igual (20-12) | La madre se revisa con la misma lista que cualquier plano antes de seguir. Si sale la barra de estado del celular, recortar manteniendo 9:16 |
| Video de una sola toma: las cajas del fondo cambiaban de un plano a otro (18-12) | Cuando todo el video es la misma toma, todas las imágenes se **editan desde UNA imagen base** («misma escena, solo cambia el gesto»). No se generan de cero |
| La cara cambió al pasar a otra escena (20-12) | No mezclar una foto de perfil con la madre: se edita una escena ya aprobada de frente («cara idéntica, solo cambia…») |
| La regla del producto estaba solo en la ficha y la imagen salió mal (el tubo con el puro asomando, 16-12) | Las reglas de la marca (`marcas/`) van escritas **dentro del prompt de cada plano** donde aplican |
| La referencia tenía cuadritos con foto encima del video y nadie los generó (18-12) | En la ficha se lista **todo lo que va encima del video** (pop-ups, íconos, comparaciones) y se decide cuál necesita imagen o clip propio (`entender.md`) |
| Figuritas y pop-ups hechos como fotos (14-12) | Como la referencia: ilustración 2D tipo lámina, fondo blanco liso, recortada como sticker con borde blanco |
| B-roll en un video que era una sola toma, o clips con voz cuando iba voz en off (18-12) | El formato manda y se decide en la ficha (`entender.md` §6) |
| Se dijo «listo» con un clip que se comía dos palabras del guion (21-12) | Ningún clip se da por listo sin `revisar_clips.py` y sin mirar las hojas de cuadros (`recetas/entrega.md`) |
| El storyboard se mostró desordenado, mezclado (20-12) | Todo va en el orden del video: `"plano": n` en cada prompt de la tanda. El centro de control, las tarjetas y la hoja salen solos en ese orden. Nunca por hora de llegada ni por abecedario |
| Se le dio a la persona «la hoja completa» en vez del centro de control (20-12) | La hoja es para que revise Claude. La persona mira, elige y pide cambios en el centro de control: siempre el link, nunca la hoja |
| Imágenes con subtítulos o texto encima, copiados de la referencia (20-12) | Si el cuadro guía tiene subtítulos o carteles, recortarlo o no usarlo, y decir «sin subtítulos ni texto en pantalla». Si igual salen, se repiten antes de mostrarlas |
| Al repetir la POLA MADRE, Claude la pasó a Flow sin preguntar (20-12) | La creadora va sí o sí en Higgsfield, también al repetirla o corregirla. `flow.py` se niega (código 11). Solo va a Flow si la persona lo pide con sus palabras |
| Se generó todo con una sola cuenta teniendo varias conectadas (21-12) | Nunca `--perfil` salvo que la persona pida una cuenta puntual: la tanda usa todas las libres y dice cuáles |
| Se nombraron las cuentas con nombres inventados (20-12) | A la persona, cada cuenta por su Gmail |
| El automático falló y la persona quedó esperando, sin el centro de control para seguir a mano (20-12) | `flow.py` deja las tarjetas de lo que falta y el link «PARA SEGUIR A MANO YA»: se le da en ese mismo mensaje |
| Con voz en off, un clip largo por frase: lento y aburrido (Nyxelia G2 y G3, 21-12) | Un plano por pedazo de frase, uno cada 1 a 3 s (`entender.md` §5). Nyxelia G1: 36 planos para 75 s |
| Reflejos sin sentido: ella de perfil y el reflejo de frente (21-12) | Espejo o vidrio siempre por encima del hombro: la nuca desenfocada adelante y la cara solo en el reflejo, haciendo el mismo gesto. Sin espejos de fondo si no hacen falta |
| La creadora «carismática» salió a carcajadas (21-12) | En la POLA MADRE no pedir «carismática», risa ni emoción fuerte: expresión tranquila y agradable, como en la plantilla. La emoción se pone en cada escena |
| El 2x1 mostrado con dos potes cuando la web vende uno; precio o números del guion distintos a los de la web («10 ingredientes» y eran 11, «60 días» y eran 30) (21-12, 22-12) | Mirar la web del producto en la ficha y comparar **cada número del guion**. Se muestra lo que la web vende de verdad (dos unidades solo si la persona lo pide); si algo no coincide, se le pregunta. El guion no se cambia sin su ok, y el dato corregido se avisa primero en las notas del editor |
| El frasco se veía recortado y pegado en la escena (14-12) | Pedir el producto con la luz real de la escena: reflejos del lugar, sombra de contacto donde apoya, los dedos lo tocan de verdad. Prohibir: brillo redondo de estudio, frascos idénticos calcados, aspecto de recorte pegado |
| En escenas 3D/Pixar el frasco salía pegado (con la foto real) u otro frasco (sin foto) (14-12) | Primero se genera el frasco exacto renderizado en 3D con luz cálida (a partir de `producto.png`) y esa imagen es la referencia del producto en todas las escenas 3D |
| Una escena cuadrada en una franja, con fondo vacío arriba y abajo (14-12) | Pensar la imagen para 9:16 de borde a borde: el sujeto llena el alto del cuadro |
| Casas vacías y blancas (no parece la casa de nadie) o desordenadas con ropa tirada | La casa se ve vivida pero ordenada: nombrar en el prompt 3 o 4 objetos concretos (cuadros o fotos enmarcadas, biblioteca, lámpara de pie, manta en el sillón, plantas) |
| MenLab G17 (14-12): primero un creador obeso para un producto que baja la panza; al corregir, el otro extremo: uno marcado con abdominales, que rompía la identificación del guion («si sos un tipo grandote con panza cervecera…») | Entender para qué está ese cuerpo en el guion. Si es identificación, se mantiene el tipo de cuerpo y se le saca solo lo que lo hace ver mal (grandote, panza moderada, sano y con energía); si es el resultado, se ve como lo que promete el producto. Se decide en la ficha (`entender.md`, `adaptacion-fiel.md`). Para corregir una cara elegida, se edita esa imagen, no se generan personas nuevas |
| Imágenes de apoyo que se veían falsas, como de stock, y en lugares baratos (14-12) | Decirlo en el prompt: foto común de celular, nada de look de stock ni de catálogo; lugar de clase media alta cuidado y creíble. Se corrige el prompt y se repite esa imagen |
| Tres brazos (sostiene el celular y además señala) | El prompt dice **qué hace cada mano**: «una mano sostiene el celular, fuera de cuadro; la otra sostiene el frasco». En selfies de espejo: «exactamente dos brazos». |
| Manos deformes o seis dedos | «manos naturales con cinco dedos» en todos los prompts con manos. Si sale mal, se rehace. |
| Frasco inventado, etiqueta cambiada o al revés | El frasco siempre lleva su foto real como referencia y la frase «EXACTAMENTE el frasco de la imagen, etiqueta nítida y legible, sin palabras extra». La etiqueta al revés (espejo) se descarta. |
| El frasco aparece donde no va | Las referencias por defecto se le pegan a todos los prompts. En un plano sin producto: `"refs": []` o solo la que corresponde. |
| Se copió la persona o la ropa de la referencia | Si se usa un cuadro de la referencia como guía: «copiá SOLO el encuadre y la pose; NO copies la persona, la ropa ni el fondo». |
| Una referencia mete el producto de la competencia en la escena | Si el cuadro guía tiene el frasco de otra marca, puede colarse: descartar esa imagen o recortar el cuadro guía. |
| Franjas arriba y abajo de la imagen | Una referencia de encuadre que no es 9:16. Recortarla a 9:16 antes de usarla. |
| La celulitis o el problema no se ve | Se nombra concreto y visible: «hoyuelos de piel de naranja marcados que se notan a simple vista, sin deformar». |
| Storyboard repetido (la misma foto de ella 6 veces) | Cada plano cambia algo: lugar, distancia, forma de grabarse o acción. |
| Producto para la cara (anti-age) y la creadora con arrugas marcadas | Si el producto promete piel o cara, la creadora tiene el cutis cuidado: sin líneas marcadas, sin ojeras, luminosa, con textura real (no filtro ni plástico). Si una creadora gusta pero tiene arrugas: se edita LA MISMA foto («lo único que cambia es la piel»), no se genera otra. |
| El frasco sale gigante en la mano (POV) | Decir el tamaño real: «pote de 60 cápsulas de ~9 cm, entra en la palma y los dedos lo rodean». La medida sale de la web del producto. Compararlo con una mano antes de dar por buena la imagen. |
| Una mano que no es de la creadora (hombre, otro color de piel) | En TODA imagen con manos, describir la mano: «mujer de 50, piel clara, uñas cortas nude, manga de cárdigan beige», aunque la creadora no salga en cuadro. |
| El trucho igual al original | La copia tiene que notarse a simple vista: plástico translúcido barato, tapa de otro color, impresión pixelada, letra cambiada. Sin stickers despegados (se ve armado). |
| Unboxing «armado» (diario, caja de catálogo) | Como llega de verdad en Argentina: sobre negro de envío con etiqueta y código de barras, y bolsita de burbujas. |
| La cápsula del color equivocado | Preguntar o mirar la foto real del producto: el color y la forma de la cápsula (dura u opaca no es una perla de gel), el polvo o la crema se dicen en el prompt, con la foto real de referencia. |
| Mesa o fondo «barato» o falso | Nombrar el material: mármol, madera de roble, lino. Nada de mesas de plástico ni fondos de estudio. |
| Cama desordenada, ambiente descuidado | «cama tendida, ambiente ordenado» cuando la cama o el cuarto entran en cuadro. |
| Sale en bóxer o ropa interior | Nunca ropa interior: short, jean, jogging, toalla, malla. |
| Todos con iPhone, todos con el mismo cuerpo | Cuando el celular se ve (selfie de espejo), variar: Samsung, Motorola, Xiaomi, iPhone. Variar contextura, edad, pelo y lugar entre las personas de un pack. |
| El «después» de un antes/después casi no cambia | Editar la misma foto conserva el cuerpo. El «después» se pide como FOTO NUEVA, con el «antes» solo como referencia de quién es y dónde está. Ver `recetas/antes-despues.md`. |
| El «después» parece otra persona o parece falso | Mismo lugar, misma ropa, mismo celular y mismos rasgos; el cambio se describe concreto y creíble para 2 o 3 meses (sin abdominales marcados). |
| Texto o logos que aparecen solos | «Sin texto, sin logos» en todos los prompts. |
| El cierre con el producto salió como foto de stock (fondo de estudio, sonrisa de publicidad, señalando el pomo) | Aunque el video sea animación, la persona real del cierre se graba como UGC: selfie o celular apoyado en su casa, sonrisa chica a medio hablar, el producto inclinado como al pasar. Nunca fondo de estudio ni pose de señalar. |
| B-roll y tomas de producto con estética de catálogo o Pinterest (sombras de hojas, luz perfecta, todo decorado): poco reales | Pedirlas como foto COMÚN de iPhone sin editar, de WhatsApp: colores neutros de celular, encuadre algo torcido, objetos de todos los días (cargador, vaso, bolsa), piel con lunares, pecas y venitas, sin brillo de retoque. |
| Selfie: la IA dibuja el celular en la mano o en la oreja (12-12) | Describir la imagen DESDE la cámara frontal: «la imagen ES lo que ve esa cámara», «brazo estirado hacia la lente que sale por el borde, la mano FUERA de cuadro». El celular solo en el negativo: «NO se ve ningún teléfono, no es selfie de espejo». Jeis: «increíble» |
| Con Soul (Higgsfield) la creadora salió otra persona (12-12) | Soul toma la referencia como estilo, no como identidad. Con referencia de creadora o producto: Nano Banana 2, con la creadora como PRIMERA referencia |
| Planos de cuerpo sin cara (POV de piernas) salían «falsos»: piel lisa, brillosa, bronceada (12-12) | Pedirlo en el prompt: piel mate con pecas y venitas, rodillas reales, sin brillo ni bronceado. Van en Flow (desde el 21-12 Soul es solo para las madres) |
| Soul agregó la interfaz de una historia de Instagram (usuario, X) (12-12) | Nunca escribir «WhatsApp», «Instagram» ni «historia» en el prompt; decir «foto original de la cámara, tal cual salió de la galería» y prohibir «interfaz de app, usuario, íconos, barras». Si igual sale, recortar arriba y abajo manteniendo 9:16 |
| Claude dijo «Higgsfield está desconectado» sin comprobarlo y generó con Flow (12-12) | Antes de usar Higgsfield, cargar sus herramientas (ToolSearch) y llamar a `balance`. Si falla de verdad, avisar y esperar la decisión: nunca cambiar de herramienta por cuenta propia |
| Claude lanzó la generación y no pasó el link: hubo que pedírselo (12-12) | En el mismo mensaje en que se genera, se arman tarjetas o prompts, va `[Abrir el centro de control](…)` al paso que corresponde. Siempre |
| La etiqueta del producto salió en blanco (12-12) | Nunca pedir el producto «desenfocado» o «atrás»: siempre «etiqueta nítida, legible y al derecho» |
| La persona salió «cansada» y editar la foto no la arregló | Editar conserva la cara. Si la persona no gusta, se genera de nuevo con «fresca, descansada, maquillaje suave» desde el prompt; no se edita. |

## Método Alfred (el editor con mejor calidad · incorporado el 12-12)

- **Orden fijo:** 1) entender guion y referencia (`recetas/entender.md`, ficha que confirma la persona) → 2) imágenes
  (POLA MADRE primero, esperar aprobación, después el resto) → 3) prompts de video → 4) montaje.
- **La referencia se analiza apenas llega**, sin esperar a que lo pidan. Sin foto del producto no se arma nada con producto.
- **Plantillas LOCK** para toda imagen y todo clip (`recetas/plantillas.md`, `recetas/prompts-video.md`): las partes
  fijas se copian, no se reescriben.
- **Producto 10000% exacto a la foto**: nunca inventado ni redibujado; tamaño real (~un tercio del ancho del torso,
  nunca gigante); visible en cuadro en todo el clip cuando la persona lo tiene.
- **Personas argentinas**, edad coherente con la marca (si apunta a 38+, caras maduras reales), cuerpos variados.
  Varias personas en un plano: cada una claramente distinta. Al cambiar de personaje entre videos, diferenciarlo mucho.
- **Vestuario con personalidad** (nada de remera blanca lisa genérica); misma ropa solo dentro de la misma situación.
- **Sets específicos y vividos**, con objetos concretos. Nada de mate/yerba como prop por defecto.
- **CTA final siempre**, aunque el guion no lo pida. Producto centrado, mismo set del video.
- **Correcciones:** cambiar solo lo marcado, el resto igual. Toda corrección vale para los próximos trabajos.
- **Chequeo final:** cada plano contra su plano de la referencia (función y duración) y contra estas reglas.

**Lo que Jeis decidió el 12-12 donde Alfred decía otra cosa:** nunca demacradas (maquillaje leve, frescas, luz de
ventana de costado) · casas de clase media alta / alta creíbles, no «comunes» · **cero texto en imágenes y videos**,
también en el CTA (claims, web y botón van como placas en edición; la única excepción es la pizarra, donde el texto
ES el formato).

## Lo que no se hace (legal y de las plataformas)

- **Nunca la cara ni la voz de una persona real.** Las creadoras son inventadas. No se usa la foto de una persona real como referencia de cara, salvo material propio del cliente con su permiso.
- **Nada falso presentado como real:** ni testimonios, ni chats de clientes, ni reseñas, ni capturas de resultados inventados. Si el guion muestra reseñas, se graban las reales de la web del cliente.
- **Antes y después:** son imágenes ilustrativas y se entregan con la leyenda «Imagen ilustrativa · Los resultados pueden variar». Avisar siempre que Meta restringe el antes/después de cuerpo en anuncios.
- **No se promete curar una enfermedad** (lipedema, várices): se habla de cómo se ve o cómo se siente la piel.
- **Las marcas de la competencia no se muestran.** Si el guion necesita «el otro producto», se inventa una marca que no exista. El producto propio es siempre el real, con su foto como referencia.

## Videos: se generan a mano, con prompts para copiar · ver recetas/prompts-video.md

- **Esta skill no genera videos.** Cada persona genera sus clips a mano; Claude le deja los prompts en el paso 2 · Videos del centro de control. Nunca veinte prompts pegados en el chat.
- **Única excepción (21-12 Jeis): el modo Google Vids**, solo cuando la persona dice «vamos con Google Vids» (`recetas/vids.md`). Ahí los clips se generan **solo en Vids**. **Prohibido generar videos con Higgsfield o con cualquier otra herramienta o modelo.** Si Vids no puede, se frena y se avisa.
- **En Vids, lo que no se baja se pierde:** la pestaña no se cierra hasta que `vids.py recoger` diga TODO BAJADO.
- Se anima **la imagen aprobada** (va como primer cuadro): si la foto está bien, el clip falla mucho menos.
- **La creadora habla en la generación.** El prompt lleva el diálogo exacto y la **FICHA DE VOZ FIJA** de la ficha, larga y concreta (nombre de la voz, edad, registro, timbre, fonética del acento, velocidad, actitud, sonido de la sala), **pegada idéntica en todos los clips**, con «NO cambiar de voz» en el NEGATIVE. Con una descripción corta, Omni cambia de voz de un clip a otro (G22: 4 de 6). Primero 2 clips de prueba; la persona escucha si es la misma voz. Nunca se reemplaza su voz por otra.
- **Los clips hablados, en lenguaje natural y sin bloques LOCK**, con el bloque «CÓMO HABLA (lo más importante)»: arranca YA, ritmo de TikTok, sin pausas, nada de locutora. El formato LOCK en un clip hablado da voz lenta y robótica (G22). Plantilla en `recetas/prompts-video.md`.
- **Hablan fluido, ritmo de TikTok** (lento solo si el guion lo pide). **Duración: palabras ÷ 3,5, para arriba** (mínimo 3, máximo 10); `ritmo.py` lo comprueba antes de generar. Si una frase no entra en 10 s, se parte en dos clips (sin cambiar palabras). Clip más largo que la frase = voz lenta con pausas.
- Lo hablado con Omni; lo sin voz (macro, b-roll) con el modelo más barato. Cada prompt dice el modelo y los segundos.
- Nunca se nombra en positivo el trípode, el celular o el soporte (Flow los dibuja): solo «NO se ve».
- Los videos gastan créditos de la cuenta de quien los genera: por eso primero se prueba **un** clip, y recién después el resto.

## Cómo se agrega una regla

Cuando Jeis marca algo («salió con tres brazos», «se ve pobre»), se agrega una fila a la tabla con el error y cómo se
evita, se sube la versión y se publica (ver MANTENER.md). Le llega a todo el equipo en su próxima sesión.
Cada editor anota las suyas en `local/REGLAS.md` y le pasa a Jeis las que sirvan para todos.
