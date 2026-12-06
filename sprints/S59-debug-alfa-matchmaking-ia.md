# S59 — Debug-alfa: Matchmaking vivo (90 s + 200 coaches IA)

**Planificado:** 2026-12-06 · **Hito:** Debug-Alfa · **Tamaño:** M · **Estado:** ⚪ detallado

## Por qué

En una alfa con pocos jugadores concurrentes, esperar 5 minutos buscando rival mata la
gana de jugar, y además el modal de búsqueda se queda abierto bloqueando la pantalla al
pulsar «Buscar combate». El matchmaking debe ser rápido (máximo 90 s) y tener suficiente
población de coaches IA para garantizar partidas y clasificación vivas.

## Alcance y tareas

### 1. Límite de búsqueda: 20 s a IA y tope máximo 90 s (punto 12a)
- [ ] Reducir el tiempo máximo de espera de matchmaking de 5 minutos a **90 segundos**
      como techo absoluto (servidor y cliente).
- [ ] **Emparejamiento automático con IA a los 20 segundos** (decisión del dueño,
      2026-12-06): buscar rival humano durante 20 s y, si no aparece ninguno, emparejar
      automáticamente contra uno de los 200 coaches IA de Elo cercano para que la espera
      sea siempre corta y garantizada.

### 2. Poblar el matchmaking y ranking con 200 coaches IA (punto 12b)
- [ ] Crear un generador / sembrado determinista en el servidor (`server/internal/game/` o
      comando/migración de arranque) que pueble **200 coaches hechos por IA** con:
  - Nombres propios variados y creíbles (no «Bot 1..200»).
  - Distribución escalonada de Elo/ligas (desde iniciación hasta top de ranking).
  - Equipos legales y variados (distintas clases, hechizos y cartas coherentes con su
    presupuesto/liga) y gambits de IA funcionales.
- [ ] Integrar estos 200 coaches IA en el pool de matchmaking (fallback automático dentro
      de los 90 s) y en el ranking/clasificación para que la escalera esté poblada desde el
      primer minuto.
- [ ] Marcar internamente estas cuentas como IA/bot (para poder regenerarlas, ajustarlas o
      ir reduciendo su peso cuando haya más jugadores reales).

### 3. Integrar los NPC-lore (Historia) en el matchmaking único
- [ ] Integrar los encuentros de **NPC-lore / Historia** dentro de la misma cola de
      matchmaking (un solo botón «JUGAR» que puede cruzar contra humano, coach IA o
      NPC-lore).
- [ ] Disparar los NPC-lore por hitos/progresión (sin puro azar frustrante) y **marcar los
      ya vistos/vencidos para que no se repitan**, de modo que el jugador solo vaya
      descubriendo contenido nuevo y desbloqueando historia y logros paso a paso.
- [ ] Proteger el Ranking: perder contra un NPC-lore **no resta Elo** (si pierdes, puede
      volver a salir hasta vencerlo; una vez vencido, no se repite).

### 4. Cerrar el modal al iniciar la búsqueda (punto 13)
- [ ] En el cliente Godot (`lobby_screen.gd` / `lobby_panels.gd`), al pulsar **Buscar
      combate**, cerrar inmediatamente el modal activo.
- [ ] Mostrar el estado de búsqueda (cronómetro + botón «Cancelar») en una barra/píldora
      limpia del lobby que no bloquee la pantalla.

## Decisiones cerradas con el dueño (2026-12-06)

- **20 segundos** buscando humano → si no hay rival, empareja automáticamente con uno de
  los 200 coaches IA (techo máximo absoluto de 90 s).
- **NPC-lore dentro del matchmaking único:** van saliendo por hitos, desbloquean historia y
  logros, no restan Elo al perder y **no se repiten** una vez superados.

## Criterio de cierre

- Pulsar «Buscar combate» cierra el modal al instante y muestra el estado de búsqueda.
- Ninguna búsqueda pasa de 90 segundos; siempre termina emparejando y arrancando combate.
- El servidor arranca con 200 coaches IA válidos, distribuidos por Elo y capaces de
  completar combates sin errores ni bloqueos de IA.
- Tests unitarios y e2e del servidor (`go test ./...`) + smoke del cliente en verde.
