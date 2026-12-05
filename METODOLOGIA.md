# Metodología de Creativos Ganadores · manual de trabajo

Cómo producir storyboards, imágenes y videos con IA que parezcan filmados de verdad, con el producto exacto, en lugares
que tengan sentido y con calidad premium. Aplicable a cualquier marca.
Método probado en 8 packs de video que terminaron en el puesto 1 de 20 editores.

> Claude lo lee al empezar cada sesión, junto con REGLAS.md. Si algo de acá choca con REGLAS.md, manda REGLAS.md
> (las correcciones de Jeis). La skill escribe los prompts en español y le funciona; el inglés de los ejemplos también sirve.

## 1 · Los 4 principios

Cada corrección que mejoró la calidad cayó en uno de estos cuatro ejes. Si una imagen o un clip no cumple los cuatro,
no se aprueba.

1. **Creíble.** Tiene que parecer filmado por una persona real con un iPhone: luz natural, encuadre a mano, algo de ruido
   y nada de color grading. Si parece IA, cine o comercial de TV, se descarta.
2. **Coherente.** Persona, lugar, momento y producto tienen sentido juntos. La pregunta de control es: «¿esta persona
   usaría esto, acá y ahora?».
3. **Premium y específico.** Nada genérico. Un lugar concreto y aspiracional para el público de la marca. «Una casa
   moderna» no alcanza; «una galería en Nordelta con piso de cemento alisado» sí.
4. **Producto exacto.** Medidas reales, cantidades exactas, diseño 1:1 y colores del packaging. El producto es la única
   parte que no se negocia.

Resumen en una línea: que parezca filmado de verdad, por una persona real, en un lugar que tenga sentido, con el producto
exacto.

### Por qué falla un creativo (las 4 causas)

| Causa | Cómo se ve | Cómo se corrige |
|---|---|---|
| Genérico | Casa de catálogo, fondo neutro, escena que podría ser de cualquier marca | Lugar real y nombrado, con detalles concretos de materiales, plantas, muebles y luz |
| Fuera de escala | Caja gigante, producto enorme en la mano, cantidades que no coinciden | Medidas en cm dentro del prompt, comparación con las manos y conteo de unidades en cada imagen |
| Lugar incoherente | Un puro en un gimnasio, un taller que parece una cárcel | Lista de lugares válidos y prohibidos por marca. Revisar qué transmite el lugar, no solo si es lindo |
| Look de IA o de cine | Luz gris o sobreexpuesta, piel plástica, grading, efectos 3D | Indicar «real iPhone photo, no color grading, slight noise» y una referencia de look aprobada |

## 2 · Paso 0: la ficha de marca

Se completa antes de generar la primera imagen. Es lo que más tiempo ahorra: casi todas las correcciones de un pack nuevo
salen de datos que faltaban acá. Se guarda como `ficha-marca.md` en la carpeta del cliente y se lee antes de cada trabajo
de esa marca.

| Campo | Qué poner | Ejemplo (marca de puros) |
|---|---|---|
| Fotos reales del producto | Cerrado, abierto y en uso, desde todos los ángulos, con fondo limpio. Se adjuntan como referencia en cada prompt | Caja cerrada, caja abierta, puro suelto, anilla |
| Medidas reales | Alto × ancho × profundidad en cm, y una comparación con el cuerpo | Caja de 18 × 12,2 × 2,5 cm, «del ancho de dos manos». Puro de 12 × 1,5 cm |
| Cantidades y detalles internos | Unidades exactas, interior del packaging y colores | Exactamente 10 puros. Tapa interior blanca con ornamentos lilas |
| Uso correcto | Cómo se abre, se corta, se aplica o se sirve. La IA lo suele hacer mal | El corte es a lo ancho, mostrando la cara redonda. Nunca a lo largo |
| Público | Edad, estilo, ropa y nivel socioeconómico | Hombres de 45 a 60, canas, camisa de lino. Nada de veinteañeros |
| Lugares válidos | Dónde tiene sentido el producto, con nombres reales | Galería en Nordelta, terraza de restaurante en Palermo, balcón frente al Rosedal, atelier de ladrillo y nogal |
| Lugares prohibidos | Dónde no tiene sentido o transmite algo malo | Gimnasio, deporte, interiores grises u oscuros, talleres con aspecto de cárcel |
| Promesas prohibidas | Lo que la marca no puede decir | Garantía, devolución o claims de salud |
| Elementos prohibidos | Lo que nunca debe aparecer en cuadro | Humo, encendedor, mujeres (según la marca), cajas de madera inventadas |
| Referencia de look | Uno o dos videos que marquen la vara de colores y calidad | Video aprobado 10/10 de la marca, o un video de otra marca con los colores buscados |

**Regla:** si un dato de la ficha falta, se pregunta antes de generar. Adivinar una medida o un uso cuesta una tanda
entera de correcciones.

## 3 · El flujo de trabajo

1. **Analizar la referencia: adaptar, no copiar.** Ver el video de referencia cuadro por cuadro para estudiar ritmo,
   estructura, tipo de planos, hook y CTA. De la referencia se toma la forma. El lugar, la persona y la historia los pone
   la marca. Resultado: una lista de 10 a 13 planos clave, cada uno con su función (hook, problema, producto, prueba, CTA).
2. **Pola primero (el personaje).** Se genera y se aprueba la cara antes que todo lo demás. Todas las escenas siguientes
   usan esa pola como referencia: «the same man of the first attached image: same face, same hair, same shirt…».
   Personaje y fondo se evalúan por separado: un personaje de 10 con fondo genérico no se aprueba.
3. **Tandas cortas de imágenes.** Dos variantes por plano y revisión de todo antes de mostrarlo. Se aprueba plano por
   plano. Solo se repite lo que falló, nunca la tanda entera. Las correcciones de detalle (cantidad de unidades, un objeto
   de más) se hacen como edición de la imagen aprobada, no regenerando desde cero.
4. **Prompts de video desde las imágenes aprobadas.** Cada clip arranca de una imagen aprobada (primer cuadro) y, si hace
   falta, también de un último cuadro. Ver las reglas de video en la sección 6.
5. **Guion.** En un solo párrafo, con la acentuación del público (por ejemplo, argentina), y la duración de VO acordada.
   Hook concreto y natural, sin promesas prohibidas.
6. **Cierre y entrega.** Una carpeta por guion con una subcarpeta de imágenes aprobadas y el archivo de prompts de video.
   Nombres de archivo con el código del guion (por ejemplo, MARCA_S48_CBO6_G04_H1).

## 4 · Cómo escribir los prompts de imagen

Los prompts se escriben en JSON con campos fijos. Separar el contenido en campos evita que el modelo mezcle el producto
con la escena y hace fácil corregir una sola parte.

```json
{
  "escena":   "QUIÉN (si hay pola: 'the same man of the first attached image…'), DÓNDE (lugar real y nombrado, materiales, plantas, muebles, luz), QUÉ HACE (acción concreta y gesto).",
  "producto": "The box is EXACTLY the attached closed box, real size (small and very flat, about the width of two hands): [diseño 1:1 descripto].",
  "look":     "Real iPhone photo / video still, handheld, [encuadre], natural daylight, slight noise, no color grading, real UGC. Vertical 9:16.",
  "negativo": "No [elementos prohibidos]; natural hands with five fingers; no giant product; no redesigned packaging; no readable text other than the product print."
}
```

### Claves que más impacto tuvieron

| Problema | Frase que lo resolvió |
|---|---|
| Producto gigante | «real size (small and very flat, about the width of two hands)», más las medidas en cm |
| Packaging rediseñado | «EXACTLY the attached…», la foto real adjunta y «no redesigned box» en el negativo |
| Cara distinta entre planos | La pola aprobada como primera referencia: «same face, same hair, same shirt» |
| Look de cine o de catálogo | «Not a catalog or TV-shop look», «everyday exposure» y «no color grading» |
| Luz gris o sobreexpuesta | «warm natural daylight, balanced exposure» y una casa luminosa con ventanales |
| Manos deformes | «natural hands with five fingers» |
| Texto inventado | «no readable text other than the box print». Si hace falta texto, se escribe exacto entre comillas y se aclara «spelled exactly like this» |
| Gente de más en cuadro | «no second person visible», o se fijan los acompañantes con su propia imagen |

**Referencias adjuntas, siempre en este orden:** 1) la pola o la escena aprobada (identidad y lugar), 2) la foto real del
producto, 3) detalles extra (anilla, interior, etc.).

## 5 · Look e imagen

**Sí**
- Calidad de iPhone nítida, como foto o video casero bien hecho.
- Luz de día natural, cálida y equilibrada.
- Casas luminosas, premium y con detalles reales: ventanales, plantas, madera y cemento alisado.
- Encuadres a mano a la altura del pecho, a veces con un leve motion blur.
- Un poco de ruido digital.

**No**
- Look cinematográfico, grading o viñeteo.
- Luz gris, interiores apagados o escenas sobreexpuestas.
- Piel plástica o perfección de catálogo.
- Efectos 3D superpuestos (pétalos, partículas o brillos falsos).
- Elementos de relleno sin sentido, como una hoja en blanco o una nota manuscrita genérica.

### Elementos gráficos dentro de la imagen

- Si un plano muestra un papel, una tarjeta o un cartel, tiene que decir algo útil: el vitolario real del producto o
  fichas técnicas con datos verdaderos. Nunca un papel vacío o decorativo.
- El material real de la marca (catálogos, vitolarios, etiquetas) siempre le gana a lo inventado.
- Las fichas técnicas o los comentarios en pantalla se hacen limpios, legibles y en el idioma del público.

### Adaptar escenas con coherencia

- Si la referencia transcurre en un lugar que no encaja con el producto, se traslada a uno que sí. La acción y el ritmo
  se mantienen.
- No copiar el lugar exacto de la referencia: igual de premium o mejor, pero propio.
- Revisar qué transmite el lugar. Un taller puede ser lindo y aun así parecer una cárcel.

## 6 · Reglas de video (Veo y similares)

| Regla | Por qué |
|---|---|
| Mayormente b-roll, sin hablar | Personaje hablando mientras el producto flota es la falla más común. La voz va en off |
| Nunca pedir una transformación física del producto (abrir, armar, llenar, servir) | El modelo inventa un packaging nuevo, como una caja de madera en lugar de la real. El clip arranca desde un cuadro donde la transformación ya pasó |
| Acciones con trayectoria: primer y último cuadro | Para un lanzamiento o una entrega, se dan la imagen inicial y la final, o se arranca con el producto ya atrapado |
| Fijar a cada persona con su imagen | Si no, el modelo inventa gente nueva (amigos más jóvenes, otras caras) |
| Escala explícita en el prompt de video | El producto tiende a crecer durante el clip. Hay que repetir el tamaño real |
| Movimientos simples y cortos | Un gesto por clip. Varias acciones encadenadas multiplican las fallas |
| Hook con acción concreta | Por ejemplo «¡Salud!» y un trago, en lugar de un texto abstracto como «brindemos» |

### Estructura de un prompt de video

```json
{
  "frames":   "First frame: [imagen aprobada]. (Last frame: [imagen aprobada])",
  "accion":   "Un solo movimiento simple y natural, descripto paso a paso.",
  "camara":   "Handheld iPhone, slight natural shake, no zoom, no cuts.",
  "producto": "Same exact [producto] as the frame, real size, never changes shape.",
  "audio":    "No dialogue, ambient sound only. (o la línea exacta del hook)",
  "negativo": "No talking; no new people; no product transformation; no giant product; no morphing hands."
}
```

## 7 · Guion, ritmo y estructura

- **Más multitomas:** planos cortos y variados (detalle, mano, producto, ambiente) en lugar de pocos planos largos.
- **Cada plano tiene una función:** si no explica, prueba o emociona, se reemplaza.
- **Hook** en los primeros segundos con acción concreta o un recurso visual fuerte, como comentarios de clientes que
  aparecen uno por uno hasta llenar la pantalla.
- **Prueba:** datos reales del producto (fichas técnicas, proceso artesanal, origen) y testimoniales del público correcto.
- **CTA:** el producto presentado en su mejor contexto, como la caja sobre la mesa de una terraza premium con un accesorio
  de calidad, y espacio libre para el texto.
- **Guion** entregado en un solo párrafo, con la acentuación del público y la duración de VO acordada (por ejemplo, 29, 45
  o 59 segundos).
- **Sin promesas prohibidas:** revisar la ficha de marca antes de entregar.

> Nota de la casa (REGLAS.md): los comentarios y testimonios que se muestren tienen que ser reales, de la web o las redes
> del cliente. Nunca inventados ni presentados como reales.

## 8 · Checklist antes de aprobar

**Cada imagen**
- [ ] ¿El producto tiene el tamaño real en relación con las manos?
- [ ] ¿La cantidad de unidades es la correcta? (contar recortando)
- [ ] ¿El packaging es 1:1, sin rediseños?
- [ ] ¿La cara es la misma que en la pola aprobada?
- [ ] ¿Lugar y producto tienen sentido juntos?
- [ ] ¿Se ve como foto de iPhone y no como IA ni cine?
- [ ] ¿Luz de día cálida, sin gris ni sobreexposición?
- [ ] ¿Manos con cinco dedos y sin texto inventado?
- [ ] ¿No aparece ningún elemento prohibido?

**Cada clip y guion**
- [ ] ¿Es b-roll, sin personaje que hable con el producto flotando?
- [ ] ¿Arranca desde un cuadro donde el producto ya está en su estado final?
- [ ] ¿Las personas están fijadas por imagen?
- [ ] ¿El producto mantiene el tamaño durante todo el clip?
- [ ] ¿El hook tiene una acción concreta?
- [ ] ¿El guion está en un párrafo, con el acento correcto y la duración pedida?
- [ ] ¿No hay promesas prohibidas?
- [ ] ¿Imágenes aprobadas y prompts están guardados por guion?

## 9 · La ética de trabajo detrás del resultado

- **Cada corrección se vuelve regla.** Lo que se corrige una vez se escribe en la ficha o en este manual y no se vuelve a
  corregir.
- **Revisar antes de mostrar.** Escala, cantidad, diseño y coherencia se chequean antes de presentar cualquier imagen.
- **Repetir solo lo que falló.** Lo aprobado no se toca.
- **Ser exigente con lo genérico.** «Está bien» no alcanza; tiene que ser específico de la marca.
- **Una vara visible.** Elegir un video 10/10 de referencia y comparar cada pack nuevo contra ese.
- **Ordenar al cierre.** Carpetas por guion, imágenes aprobadas y prompts listos, para que cualquiera pueda retomar el
  trabajo.

## Para arrancar con una marca nueva

1. Completá la ficha de marca (sección 2).
2. Elegí el video de referencia y armá la lista de 10 a 13 planos.
3. Generá y aprobá la pola.
4. Generá las tandas con la estructura de prompts de la sección 4.
5. Pasá cada imagen por el checklist de la sección 8.
6. Escribí los prompts de video con las reglas de la sección 6.
7. Entregá guion, imágenes aprobadas y prompts ordenados por guion.
