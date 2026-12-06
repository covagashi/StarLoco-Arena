# S60 — Debug-alfa: Navegación simplificada (estilo Marvel Snap / Waven) y poda

**Planificado:** 2026-12-06 · **Hito:** Debug-Alfa · **Tamaño:** L · **Estado:** ⚪ detallado

## Por qué

El lobby y sus menús arrastran mucha redundancia heredada del cliente original y de
sprints acumulados: aparecen a la vez «Clasificación», «Torneos» y «Servicios» en un lado,
y «Historia», «Ranking» y «Torneos» en otro; el menú de Fantasmas está escondido dentro de
Ajustes y deja pelear contra fantasmas mientras en Ranking no se ve nada; Constelaciones
no se entiende; y los Clanes quedaron sin sentido al quitar el 2vs2. Hay que dar una
vuelta de tuerca completa a la arquitectura de navegación para dejarla directa, limpia y
sin duplicados, al estilo de **Marvel Snap** o **Waven**.

## Alcance y tareas

### 1. Reorganizar la navegación del lobby sin redundancias (punto 19)
- [ ] Diseñar un mapa de pantallas con **una sola puerta por concepto** (filosofía sin
      redundancias al estilo Marvel Snap / Waven):
  - **Jugar (Home):** personaje/equipo activo y botón principal único de **JUGAR** (que
    cruza con humanos, 200 coaches IA y encuentros NPC-lore según S59 — eliminando la
    tarjeta separada de Historia).
  - **Equipo / Colección:** gestión del equipo unificado (S58), hechizos, cartas,
    inventario y acceso claro a **Constelaciones**.
  - **Ranking / Clasificación:** tu liga, temporada y tabla de clasificación en un único
    sitio (sin menú aparte de Fantasmas).
  - **Torneos:** una sola entrada (eliminar la duplicidad entre Calendario/Torneos del
    menú lateral y la tarjeta de Torneos).
  - **Logros / Códice de Historia:** logros y registro de los NPC-lore ya descubiertos.
  - **Ajustes / Cuenta / Ayuda:** solo configuración real del juego, sonido, idioma,
    reportar bug y cuenta.
- [ ] **Quitar el menú de Fantasmas** (`ghostDialog`) de la interfaz y de Ajustes: los
      fantasmas pasan a ser infraestructura invisible del servidor para matchmaking y
      torneos.
- [ ] Revisar **Servicios** (Card Master / Fusión / NPCs): integrar lo que sí se usa donde
      toca y retirar accesos muertos o redundantes (el Cementerio ya se quita en S58).

### 2. Constelaciones — mantener y mejorar visualmente (punto 15)
- [ ] **Mantener Constelaciones** (`kanodo_panel.gd` / `kanodo_board.gd`) (decisión del
      dueño, 2026-12-06) y rediseñarlas visualmente para que se entiendan al instante:
  - Explicación clara en cabecera/leyenda de qué son (gastar XP del luchador para
    desbloquear mejoras de stats, hechizos y equipo).
  - Mejor lectura visual del tablero: nodos comprados, nodos disponibles para comprar
    ahora mismo (resaltados), bloqueados y ruta actual claramente diferenciados.
  - Panel lateral limpio y legible con el efecto concreto del nodo seleccionado, su coste
    en XP y botón claro de «Desbloquear».
  - Controles cómodos de zoom/centrar en el cursor actual.

### 3. Quitar al 100 % Clanes, Chat y menú de Replays (punto 16)
- [ ] **Eliminar por completo los Clanes** de la interfaz, navegación y pestañas sociales
      (sin 2vs2 ni islas caminables no aportan nada).
- [ ] **Eliminar por completo el Chat** (`chat_box.gd` / `chat_box.tscn` en lobby y en
      combate) (decisión del dueño, 2026-12-06), ganando espacio limpio en pantalla tanto
      en el lobby como en la arena.
- [ ] **Eliminar el menú de Replays** (`replayDialog`) en la alfa y no guardar/exponer
      repeticiones enteras sin contexto *(nota futura: si más adelante se quieren
      highlights, valorar detección automática de «mejores momentos» tipo ventana máxima /
      Kadane en vez de guardar partidas enteras)*.

## Decisiones cerradas con el dueño (2026-12-06)

- **Constelaciones:** se mantienen y se mejoran visualmente para que se entiendan bien.
- **Clanes, Chat, Fantasmas (menú) y Replays (menú):** eliminados al 100 % de la interfaz.
- **Navegación:** filosofía sin redundancias — botón único JUGAR (PvP + IA + NPC-lore),
  una sola puerta por sección.

## Criterio de cierre

- Ninguna sección aparece duplicada en dos menús distintos.
- Sin menú de Fantasmas, sin menú de Replays, sin Clanes y sin Chat en todo el cliente.
- Constelaciones rediseñadas visualmente, legibles y explicadas.
- Recorrido completo en web (`first_play_test.mjs` actualizado) + capturas del nuevo lobby
  y cada pestaña principal.
- `run_tests.sh --headless` y smokes de lobby en verde.
