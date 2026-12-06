# S56 — Debug-alfa: Acceso directo, colores y pulido rápido de interfaz

**Planificado:** 2026-12-06 · **Hito:** Debug-Alfa · **Tamaño:** M · **Estado:** ⚪ detallado

## Por qué

Primera tanda de arreglos de alto impacto tras probar la alfa desplegada (2026-12-06):
quitar la fricción de entrar por itch.io, corregir los fallos de contraste que hacen
ilegibles botones y tooltips, dejar quietos los muñecos del lobby en reposo y arreglar
el contador de temporada.

## Alcance y tareas

### 1. Acceso directo sin pasar por itch.io (puntos 1 y 9a)
- [ ] Volver a servir el cliente web directamente desde `alfa-pippop.covaga.dev` (Worker
      `server/deploy/cloudflare/alfa-pippop.worker.js` y Caddy en `oracle-2`), quitando
      la redirección forzada a itch.io puesta el 2026-12-05 (S51).
- [ ] Mantener itch.io como opción/espejo si el dueño quiere, pero sin forzar a nadie a
      pasar por su marco (que añade botones flotantes encima del juego y rompe la sesión
      de invitado al pulsar fuera).
- [ ] Añadir aviso del navegador (`beforeunload`) cuando haya una sesión o combate activo
      en web para evitar perder la partida por un clic accidental.

### 2. Muñecos de los modos del lobby fijos en reposo (punto 2)
- [ ] En `godot/src/ui/lobby_screen.gd`, dejar las ilustraciones/muñecos de **Historia**,
      **Ranking** y **Torneos** totalmente quietos en reposo (revirtiendo el balanceo
      continuo de S53 A11).
- [ ] Activar la animación/movimiento únicamente cuando el ratón pase por encima de cada
      tarjeta.

### 3. Tooltips ilegibles (punto 3)
- [ ] En `godot/src/ui/ui_style.gd` (y cualquier tema local que lo pise), corregir el
      estilo global de `TooltipPanel` y `TooltipLabel`: hoy sale texto oscuro sobre fondo
      azul marino oscuro (visto al pasar el ratón por «Capa invisible» en Ataques y en
      «Hechizos y cartas»).
- [ ] Garantizar contraste alto (AA/AAA) en todos los tooltips del cliente (texto claro
      sobre fondo oscuro o texto oscuro sobre fondo claro con borde visible).

### 4. Paleta y estados de botones rotos (punto 17)
- [ ] Auditar `godot/src/ui/ui_style.gd` y `godot/src/ui/style_b.gd` para todos los
      estados de botón y pestaña (`normal`, `hover`, `pressed`, `focus`, `disabled`).
- [ ] Corregir el fallo de los botones corales/rosas que al hacer clic pasan a un rosado
      claro con texto blanco casi invisible: el estado `pressed` debe oscurecerse o
      mantener contraste claro con el texto.
- [ ] Corregir textos oscuros sobre fondos oscuros en tarjetas/listas de UI.

### 5. Temporada 1 en lugar de Temporada 2 (punto 18)
- [ ] Revisar `server/internal/game/seasons.go` y `server/internal/store/seasons.go` (y la
      base de datos de producción en `oracle-2`) para corregir por qué marca «Temporada 2»
      cuando acabamos de empezar.
- [ ] Dejarlo en **Temporada 1** (o «Temporada Alfa», según decida el dueño) y asegurar
      que una instancia nueva arranque siempre en la 1.

## Criterio de cierre

- `alfa-pippop.covaga.dev` carga el juego directo sin redirigir a itch.io.
- Capturas en web verificando: muñecos quietos en reposo y animados solo en hover;
  tooltips legibles en Ataques y Hechizos/Cartas; todos los botones en `normal`, `hover`
  y `pressed` con contraste correcto; cabecera mostrando Temporada 1.
- `run_tests.sh --headless` y `go test ./...` en verde.
