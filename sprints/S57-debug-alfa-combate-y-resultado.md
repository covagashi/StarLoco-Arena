# S57 — Debug-alfa: Combate legible, cámara, carga y resultado

**Planificado:** 2026-12-06 · **Hito:** Debug-Alfa · **Tamaño:** L · **Estado:** ⚪ detallado

## Por qué

Al jugar combates reales en la alfa (2026-12-06), la experiencia dentro de la arena
tiene varios problemas visuales graves: pantalla negra vacía al cargar, zoom inicial
demasiado cercano que esconde al jugador, mensajes apilados en medio del mapa,
perspectiva incorrecta del coach con marcos fantasma de baldosas, desniveles del suelo
que tapan por completo al personaje y una pantalla de resultado de combate que necesita
rediseño.

## Alcance y tareas

### 1. Splash screen de carga de arena (punto 4)
- [ ] Sustituir la pantalla negra plana con el texto «Cargando la arena... 99 %» en la
      esquina superior izquierda por una **splash screen de carga de arena** coherente con
      la identidad del juego: fondo estilizado, título/nombre de la arena, barra de progreso
      centrada (y opcionalmente un consejo corto de combate).

### 2. Zoom inicial y localización del jugador (punto 5)
- [ ] Revisar el cálculo de cámara inicial en `godot/src/fight/fight_view.gd`: al entrar
      al combate la cámara sale demasiado cerca y deja al luchador del jugador arrinconado
      detrás de los botones de abajo a la derecha («Listo» / «Ceder el turno»).
- [ ] Abrir el encuadre inicial para que se vea el tablero cómodo con márgenes reales
      respecto al HUD y centrar/destacar visualmente dónde están los luchadores propios al
      comenzar la colocación.

### 3. Mensajes fuera del centro del mapa (punto 6)
- [ ] Sacar los banners apilados del centro superior de la arena («¡Te toca! TURNO 2»,
      «Haz clic en una celda para moverte», y la píldora de carta de evento «Bajón |
      Blackout de brasas…») que hoy tapan la mitad del campo de batalla.
- [ ] Reubicarlos de forma limpia en el borde del HUD (barra superior compacta o avisos
      breves no intrusivos) sin invadir las casillas jugables.
- [ ] De paso, limpiar textos retail residuales detectados en cartas de evento (ej.
      `(Sacrogritos)` en «Diosa Furia»).

### 4. Perspectiva del coach y marcos fantasma de baldosas (punto 7)
- [ ] Investigar y corregir la proyección, escala y anclaje del coach en los podios de la
      arena (actualmente su perspectiva y proporción frente a los pilares adyacentes se ven
      desencajadas y el pilar vecino le genera recorte/solapamiento raro).
- [ ] Localizar y eliminar las líneas tenues de contorno de baldosas que se traslucen sobre
      los bloques/pilares de la arena.

### 5. El suelo no debe tapar al personaje (punto 14)
- [ ] Corregir la oclusión/profundidad en `godot/src/fight/` y el render de arena para que
      cuando un luchador esté detrás de un desnivel o bloque de terreno más alto, nunca
      quede borrado ni reducido a una mancha blanca: debe mostrarse una silueta nítida o
      recorte limpio del bloque delantero para leer siempre al personaje y su casilla.

### 6. Rehacer el menú de «Resultado de combate» (punto 8)
- [ ] Rediseñar desde cero `godot/src/fight/report_panel.gd`: marco, jerarquía visual
      (Victoria / Derrota), recompensas (XP, fichas, cartas, Elo), estadísticas claras y
      botón de continuar bien integrado en la paleta del juego.

### 7. Dirección al caminar y reacción procedural de animaciones (estilo Euphoria ligero)
- [ ] **Arreglar el caminar de lado:** corregir la orientación/facing de los luchadores al
      desplazarse por las casillas para que siempre miren y caminen hacia la dirección real
      de movimiento.
- [ ] **Valorar / añadir reacción procedural ligera** (inspirada en Euphoria, viable en
      Godot Web): inclinación/retroceso direccional al recibir impacto, *hit-stop* breve en
      golpes fuertes/críticos, empuje con impulso y caída dinámica al morir.

## Criterio de cierre

- Capturas en combate real (colocación, turno activo con evento, personaje tras desnivel,
  coach en podio, carga de arena y resultado final) a 1280×720 y 1920×1080 validando los
  seis puntos.
- `run_tests.sh --headless` y los smokes de combate (`fight_smoke`, `practice_smoke`,
  `first_play_smoke`) en verde.
