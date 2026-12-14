# Receta · Storyboard de un video (a partir de una referencia)

De un video de referencia y un guion sale el storyboard completo: una o dos imágenes por plano, ya con nuestra
creadora y nuestro producto, listas para animar o para pasarle al editor.

## Qué hace falta (pedir solo lo que no esté)

- El **video de referencia** (archivo). Si solo hay un link, que la persona lo baje.
- El **guion** adaptado al producto. Si no hay, se reescribe el de la referencia para el producto y se le muestra.
- La **creadora** (polaroid aprobada). Si no hay, primero `polaroid.md`.
- La **foto real del producto** (PNG o JPG, lo más limpia posible).
- Cliente y producto, para el compliance (qué no se puede prometer ni mostrar).

## 1 · Analizar la referencia

```bash
"$PY" "$H/analizar_ref.py" "<ref.mp4>" "<trabajo>"
```

Deja `ref.json` (planos con tiempos y voz), `frames/planoN.jpg` y `_tira.jpg`. **Mirar la tira y cada cuadro.**
Por cada plano, anotar: qué se ve; cómo está grabado (POV, selfie, apoyado, espejo, macro); qué dice la voz;
qué texto hay en pantalla; por qué funciona (gancho, prueba, producto, oferta).
Si la referencia es una sola toma a cámara, los «planos» son las frases.
(La primera vez baja el modelo de transcripción: un par de minutos.)

## 2 · Adaptar plano por plano (`plan.json`)

**En MODO CLON (`clon.md`) no se decide: todos los planos son CLONAR** (mismo encuadre, mismo movimiento, mismo
estilo; cambia solo producto, marca, persona y texto). Lo de abajo es para el modo ADAPTAR.

Con el guion en la mano, decidir cada plano:

- **COPIAR**: la escena sirve tal cual con nuestro producto.
- **ADAPTAR**: sirve la idea, pero cambia algo (el problema, el lugar, el producto, compliance). Decir qué.
- **REEMPLAZAR**: no sirve para este producto; proponer otra escena que cumpla la misma función.

```json
{"planos": [{"n": 1, "decision": "ADAPTAR: celulitis en vez de lipedema, dormitorio caro", "guion": "Si tenés celulitis…"}]}
```

El centro de control muestra cada decisión al lado de su plano. Avisar lo delicado (antes/después, enfermedades, promesas).
Para un storyboard grande, mostrarle el plan a la persona en cinco líneas antes de generar: corregir un plan es gratis.

## 3 · Los prompts

- Un prompt por plano, con `"plano": n` e id `P<n><letra>`.
- **Dos variantes cuando hay dudas**: la **A** con el cuadro de la referencia como guía (`"refs": ["creadora/ELEGIDA.jpg", "frames/plano3.jpg"]` y el campo `encuadre`); la **B** libre. La A copia muy bien poses y encuadres.
- Campos: `encuadre` (solo en las A), `creadora`, `producto`, `escena`, `lugar`, `luz`, `camara`, y `piel` si el problema tiene que verse.
- Las referencias de cada prompt son **solo las que van** (ver SKILL.md).
- Si el cuadro guía no es 9:16, recortarlo antes. Si tiene el producto de la competencia en primer plano, mejor la variante B.

```json
{"titulo": "<marca> <guion> · storyboard", "out": "sb", "count": 2,
 "refs": ["creadora/ELEGIDA.jpg", "frasco.png"],
 "prompts": [
  {"id": "P1A", "plano": 1, "refs": ["creadora/ELEGIDA.jpg", "frames/plano1.jpg"], "json": {
    "encuadre": "Copiá SOLO el encuadre y la pose de la segunda imagen (selfie con el brazo estirado, plano medio). NO copies la persona, la ropa ni el fondo.",
    "creadora": "EXACTAMENTE la mujer de la primera imagen: misma cara, mismo pelo, misma ropa.",
    "escena": "Habla a cámara con gesto de advertencia, la mano libre levantada. Una mano sostiene el celular fuera de cuadro. Exactamente dos brazos, manos naturales con cinco dedos.",
    "lugar": "Su cocina luminosa de clase media alta: madera clara, mesada de piedra, ventanal.",
    "luz": "Luz natural de media mañana desde la ventana, cara bien iluminada.",
    "camara": "Cuadro de video de cámara frontal de iPhone, vertical 9:16, leve grano. Sin texto, sin logos."}},
  {"id": "P4B", "plano": 4, "refs": ["frasco.png"], "json": {
    "producto": "EXACTAMENTE el frasco de la imagen, etiqueta nítida y legible, sin palabras extra. Tamaño real: unos 9 cm.",
    "escena": "Macro del frasco sobre la mesa de luz de madera clara, al lado de un vaso de agua. Nadie en cuadro.",
    "camara": "Foto real de iPhone desde arriba en diagonal, vertical 9:16, luz de ventana. Sin texto agregado."}}
 ]}
```

## 4 · Generar, revisar y elegir

Circuito normal de SKILL.md. En el centro de control, la vista **«Plano por plano»** pone cada plano de la referencia al lado de sus
candidatas: la persona elige una por plano (E) y marca lo que hay que repetir (R, con la nota).

Revisar además: que cada imagen cuente lo mismo que su plano, que el storyboard no repita la misma foto, y que el
producto aparezca donde el guion lo nombra.

## 5 · Entregar

- `seleccion.py --aplicar` deja las elegidas en `aprobadas/`.
- `"$PY" "$H/hoja.py" --elegidas "<trabajo>"` arma la hoja final del storyboard para mostrar o mandar.
- Para animarlo: los clips se generan a mano. Dejarle a la persona los prompts de cada clip en el paso 2 · Videos del centro de control (`prompts-video.md`).
