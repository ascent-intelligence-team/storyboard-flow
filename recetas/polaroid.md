# Receta · Polaroid de la creadora (o del creador)

La «polaroid» es la foto de identidad de la persona que va a salir en todo el video. Se elige **antes** de hacer
cualquier otra imagen: después va como referencia en todos sus planos.

## Qué hace falta (pedir solo lo que no esté)

- Marca y producto, y para quién es (edad y perfil del cliente final).
- Hombre o mujer, edad aproximada y el aire que tiene que dar (vecina, profesional, deportista, mamá…).
- Si el producto es de piel o cara: el cutis tiene que acompañar (ver REGLAS).
- Cuántas candidatas (por defecto 6, con `count: 1`).

## Cómo se arma

- **Cada candidata es una persona distinta**: cambia edad dentro del rango, pelo, rasgos, ropa y lugar. Seis prompts iguales dan seis hermanas.
- Ids `C1`…`C6`, carpeta `creadora`, sin referencias (`"refs": []`).
- Plano medio, mirando a cámara, selfie con el brazo estirado o celular apoyado: como va a salir en el video.

```json
{"titulo": "<marca> · creadoras", "out": "creadora", "count": 1, "refs": [],
 "prompts": [
  {"id": "C1", "json": {
    "persona": "Mujer argentina de 52 años, pelo castaño claro por los hombros con ondas suaves, ojos marrones, sonrisa tranquila. Cárdigan beige sobre remera blanca.",
    "piel": "Cutis cuidado y luminoso, sin ojeras ni líneas marcadas, con textura real de piel (poros, nada de filtro ni plástico). Maquillaje natural suave.",
    "accion": "Selfie con el brazo estirado, mirando directo a la cámara, como empezando a contar algo. Una mano sostiene el celular fuera de cuadro; la otra se ve relajada. Exactamente dos brazos.",
    "lugar": "Cocina luminosa de departamento de clase media alta en Buenos Aires: muebles de madera clara, mesada de piedra, ventanal.",
    "foto": "Cuadro real de un video grabado con la cámara frontal de un iPhone, vertical 9:16, luz natural de media mañana, leve grano. Sin texto, sin logos."}}
 ]}
```

## Elegir

1. La persona elige en la previsualización (E). Si ninguna convence, preguntar qué cambiar y lanzar otras 4 con ids nuevos (`C7`…).
2. La elegida se copia a `creadora/ELEGIDA.jpg` y desde ahí es **la** referencia: `"refs": ["creadora/ELEGIDA.jpg"]`.
3. **Si gusta pero hay que corregirle algo** (piel, pelo, ropa): no se genera otra persona. Se edita la misma foto, ver `edicion.md`.
4. Regla de la casa para videos con alguien a cámara: antes del storyboard completo, Jeis ve una prueba hablada de la elegida. Ese clip lo genera la persona a mano: dejarle el prompt en el paso 2 · Videos de la previsualización (`prompts-video.md`).

## Revisar

Cara natural (no de catálogo), manos bien, dos brazos, lugar de clase media alta, piel acorde al producto,
que no se parezca a una persona conocida.
