# S58 — Debug-alfa: Equipo unificado, hechizos y cartas

**Planificado:** 2026-12-06 · **Hito:** Debug-Alfa · **Tamaño:** L · **Estado:** ⚪ detallado

## Por qué

El sistema actual obliga a crear un equipo para Historia y otro distinto para Élite, la
creación de equipos falla en pruebas reales, nadie explica cómo configurar hechizos y
cartas, y la pantalla de «Hechizos y cartas» es ilegible y confusa (nombres negros sobre
fondo azul marino oscuro, tooltips ilegibles, flujo poco claro).

## Alcance y tareas

### 1. Unificar equipo de Historia y Élite — Opción A (punto 9b)
- [ ] Eliminar la separación entre «equipo de Historia» y «equipo de Élite»: el jugador
      gestiona **un único roster/equipo** que sirve tanto para Historia como para
      Ranking y Torneos.
- [ ] **Quitar del todo heridas, cansancio y muertes de luchadores** (decisión del dueño,
      2026-12-06 — Opción A): tu equipo está siempre listo para pelear en cualquier modo,
      sin pasar por Cementerio ni gastar cartas de curación/resurrección.
- [ ] Retirar el **Cementerio** de la interfaz y del flujo de juego.
- [ ] **Balance de ítems pertinentes:** revisar y rebalancear (o retirar/reconvertir) las
      cartas e ítems que antes actuaban sobre heridas, cansancio, moral o resurrección, y
      ajustar el balance del catálogo de ítems/cartas al modelo de equipo único.
- [ ] Actualizar servidor (`server/internal/game/` — selección de preset/titulares en
      Historia, Ranking y Torneos, y desactivar tiradas de herida/muerte/cansancio) y
      cliente (`lobby_screen.gd`, `lobby_panels.gd`, `recruit_screen.gd`,
      `team_pick_panel.gd`).
- [ ] Limpiar textos del tutorial y del reclutamiento que antes explicaban la separación
      entre ambos modos.

### 2. Arreglar la creación de equipos + tutorial de hechizos y cartas (punto 10)
- [ ] Reproducir y corregir todos los fallos del flujo de creación y edición de equipos
      (añadir/quitar luchadores, guardar cambios, seleccionar titulares, validaciones que
      bloquean o descartan cambios en silencio).
- [ ] Añadir una guía/tutorial breve (o spotlight contextual al abrir por primera vez
      Equipo / Hechizos y cartas) que explique de forma clara cómo equipar hechizos y
      cartas a un luchador antes de entrar a pelear.

### 3. Rediseñar la pantalla «Hechizos y cartas» (punto 11)
- [ ] Rehacer la pantalla de equipamiento de hechizos y cartas del luchador:
  - Contraste y legibilidad impecables en todas las fichas (nada de texto oscuro sobre
    fondo marino oscuro).
  - Separación clara entre **Equipados (N/6)** y **Disponibles**, con feedback inmediato
    al equipar/desequipar (clic directo o botón claro).
  - Ficha/detalle legible del hechizo o carta seleccionada (coste PA, alcance, elemento,
    descripción real sin depender de un tooltip diminuto).
  - Indicador visible de presupuesto/huecos usados.

## Decisiones cerradas con el dueño (2026-12-06)

- **Opción A:** equipo único sin heridas, sin cansancio y sin muertes en ningún modo, más
  revisión y balance de los ítems afectados (curas, resurrecciones, cansancio, moral).

## Criterio de cierre

- Un jugador nuevo crea un solo equipo y lo usa indistintamente en Historia y Ranking sin
  duplicar luchadores.
- Crear/editar equipo y equipar hechizos y cartas funciona de punta a punta (verificado en
  web y con smoke dedicado).
- Capturas de la nueva pantalla «Hechizos y cartas» legibles y sin errores de contraste.
- `go test ./...` y `run_tests.sh --headless` en verde.
