# S61 — Debug-alfa: Mejora del tutorial y mensajes de ayuda

**Planificado:** 2026-12-06 · **Hito:** Debug-Alfa · **Tamaño:** M · **Estado:** ⚪ detallado

## Por qué

Último sprint de la tanda Debug-Alfa (dueño, 2026-12-06): una vez cerrados el equipo
unificado (S58), el matchmaking rápido (S59) y la navegación limpia con Constelaciones
mejoradas y sin Clanes/Chat (S60), toca reescribir y afinar el **tutorial completo** y
todos los **mensajes de ayuda** del juego, porque hoy muchos textos no explican nada útil
o se han quedado desfasados respecto a cómo funciona realmente el juego.

## Alcance y tareas

### 1. Auditoría y reescritura de todos los mensajes de ayuda
- [ ] Revisar de punta a punta `godot/assets/i18n/ui_es.json`, `ui_en.json` y `ui_fr.json`
      (paneles de ayuda, subtítulos, descripciones de modos, avisos de estado vacío,
      tooltips y mensajes de error).
- [ ] Sustituir cualquier mensaje genérico, ambiguo o heredado que no diga qué hacer por
      textos **directos, claros y accionables** (qué es esta pantalla, qué ganas aquí, qué
      botón pulsar para empezar).
- [ ] Eliminar referencias a sistemas retirados (Clanes, Chat, Cementerio, menú de
      Fantasmas, menú de Replays, separación Historia vs Élite, 2vs2).

### 2. Tutorial adaptado al flujo final de la alfa
- [ ] Ajustar el recorrido de jugador nuevo (`spotlight.gd`, `practice_guide.gd`,
      `main.gd`) sobre la nueva navegación de S60 y el equipo unificado de S58:
  1. Crear coach.
  2. Reclutar primer luchador y ver en un paso rápido cómo revisar/equipar sus hechizos y
     cartas (conectado con S58).
  3. Primer combate guiado contra el muñeco (práctica de Nilo) con mensajes claros y sin
     fricción.
  4. Cierre limpio mostrando el botón único de JUGAR (humanos, IA y encuentros de
     Historia/NPC-lore), Ranking, Torneos y Constelaciones.
- [ ] Asegurar que «Saltar tutorial» y «Repetir tutorial» funcionan limpiamente en todos
      los pasos.

### 3. Verificación end-to-end como jugador nuevo
- [ ] Actualizar y pasar `godot/tools/web/first_play_test.mjs` de punta a punta en el
      build web (1280×720 y 1920×1080) comprobando cada texto de ayuda y cada paso del
      tutorial en pantalla real.

## Criterio de cierre

- Cero textos de ayuda vacíos, confusos o que mencionen sistemas eliminados (Clanes, Chat,
  Cementerio, doble equipo Historia/Élite) en `es`, `en` y `fr`.
- Partida completa de jugador nuevo en web (`first_play_test.mjs`) con capturas revisadas
  paso a paso sin fallos de legibilidad ni bloqueos.
- `run_tests.sh --headless` (incluyendo paridad de claves i18n) y `first_play_smoke` /
  `practice_smoke` en verde.
