# Cambios

Lo más nuevo arriba. Cada bloque es lo que ve el equipo cuando la skill se le actualiza.

## 2.0.0 · 23-11-2026

- **Ahora es la skill de TODAS las imágenes**: polaroids, storyboard, escenas UGC, producto, antes y después y ediciones. Cada pedido tiene su receta en `recetas/`.
- **Pegador mucho más rápido**: pegar un prompt con dos referencias pasó de unos 20 s a 3 s. Las referencias se suben una sola vez por trabajo.
- **Sin esperas inútiles**: si Flow marca la cuenta, corta al instante (antes seguía 8 minutos) y, si hay un perfil de repuesto, **sigue solo con ese** y termina la tanda. Lo que no llega se reintenta solo una vez. Una imagen nueva nunca pisa una anterior.
- **Tablero nuevo de Ascent** en http://localhost:8794: todos los trabajos en un lugar, imágenes en vivo, vista Storyboard plano por plano, y se elige con E / R / X. Claude lee lo marcado sin que copies nada.
- **Instalación de cero en un paso** (solo hace falta Chrome) y **actualización sola** al empezar cada sesión. Lo que cada uno adapta va en `local/` y no se pierde.

## 1.1.0 · 21-11-2026

- El pegador de video ya no paga dos veces un clip que Flow «no confirmó».
- Reglas nuevas: tamaño real del frasco, la mano de la creadora, el trucho distinguible, el unboxing con sobre negro.

## 1.0.0 · 20-11-2026

- Primera versión: analista de referencia, pegador de imágenes y de video, tablero en vivo, instalador y actualizador.
