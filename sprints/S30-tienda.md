# S30 — Tienda

**Planificado:** 2026-10-25 · **Hito:** M5 — Release 1.0 · **Tamaño:** L · **Estado:** ⚪ esbozo: solo si hay jugadores (dueño, 2026-12-04)

## Objetivo

Sostener el juego sin pagar para ganar (S21, S28): una tienda de cosméticos
con pesetas y, con ella, las compras con dinero real.

## Por qué después de S16 (dueño, 2026-10-25)

- Cobrar dinero real exige **arte propio**: el arte, las cartas y los datos
  son de Ankama y el proyecto se declara no comercial (`DISCLAIMER.md`).
  Llega con el cambio de assets que tiene S16 en pausa.
- Con lo de hoy, la tienda casi no tendría nada que vender (10 emotes y 12
  títulos sin implementar; las cartas de color son premio de temporada).
- Mientras tanto, las pesetas de las temporadas (S25) **se guardan**: el
  aviso de fin de temporada lo dice.

## Propuesta (2026-10-25)

| Compra | Qué da |
|---|---|
| Pase de temporada | una vía gratuita y una de pago, con cosméticos de esa temporada |
| Paquetes de pesetas | pesetas para la tienda |
| Cosméticos (con pesetas) | aspecto del coach, dorsos y marcos de carta, auras y anillos de equipo, fondos del lobby, emotes, títulos |
| Estandarte de fantasma | marco y nombre especiales para tu fantasma, visibles al retarlo y en los torneos (S29) |
| Torneos de jugador | organizar el tuyo, con premio cosmético |
| Pack de fundador | título, marco y aura exclusivos, más pesetas |
| Comodidad | más huecos de equipo y de fantasma, cambio de nombre |

**Nunca:** cartas ni sobres, fichas, pociones, curas, resurrecciones ni
experiencia, saltarse el cansancio de Historia, ni entradas a torneos con
premio.

## Tareas candidatas

- Tienda de cosméticos con pesetas (servidor y panel).
- Arte propio de los cosméticos.
- Pagos: proveedor, impuestos, menores; actualizar `DISCLAIMER.md`.

## Nota (2026-11-11)

- Cosméticos de pelo del coach: efectos sobre el pelo (fuego, escarcha…),
  de la librería de S37 (dueño: "poner vfx al pelo me parece bien").
  **Hechos en S37 (2026-11-12)** salvo la venta: 4 efectos, propiedad en
  `coach_cosmetics`, puesto en `coaches.hair_fx`, 60042/60043, panel en la
  casilla Pelo. La tienda solo tiene que llamar a `GrantCosmetic` al cobrar
  (hoy lo hace el GM con `/COSMETIC`).
