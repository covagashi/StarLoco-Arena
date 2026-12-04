# S55 — Afinar la ropa y las piezas, una a una

**Planificado:** 2026-11-27 · **Hito:** M5 — Release · **Tamaño:** L · **Estado:** ✅ cerrado para la demo (2026-12-04): los dos trajes en menús y combate, el resto oculto; pendiente del dueño qué piezas rígidas se rehacen; la expansión, aparte

## Por qué

En S54 las figuras bajaron a 5k y el coach del lobby pasó a imagen, pero la
ropa del coach se ve mal: el dueño, al ver las hojas del lobby, «es verdad
que la ropa se ve mal». Probé cuatro maneras (S54, hojas 17–19 y 44–47):
la de hoy (las caras del cuerpo de 5k empujadas hacia fuera), la prenda
como tela propia, pintada sobre la piel como en WoW, WoW + geoset, y la
skill `blender-clothing` sobre el original de 676k. Con la última, el
dueño: «pinta bien y mejor, pero tenemos que afinar mejor cada pieza».

## El recuento (2026-11-27)

Todas las figuras: 5 000 triángulos como mucho (confirmado; `check.py`).

| | Cuántas | Hoy |
|---|---|---|
| **Coach: prendas que se doblan** (`garments.json`) | 104 por coach (208 GLB) | caras del cuerpo de 5k empujadas; máx. 2 490 triángulos |
| · torso | 26 | |
| · botas | 27 | |
| · pantalones | 19 | |
| · faldas | 19 | |
| · marcas (tatuajes) | 13 | |
| **Coach: piezas rígidas** (kiln, en un hueso) | 92 | |
| · sombreros | 31 | |
| · capas | 15 | |
| · hombreras | 13 | |
| · brazaletes | 13 | |
| · estandartes y báculo | 13 | |
| · mascotas | 7 | |
| **Luchadores: piezas rígidas** (kiln, en un hueso) | 75 | |
| · armas | 23 | 4 espadas, 4 dagas, 4 arcos, 3 bastones, 4 martillos, 4 hachas |
| · sombreros | 16 | |
| · capas | 15 | |
| · mascotas | 15 | |
| · dofus | 6 | |

Cada carta tiene su pieza (196 del coach, 75 de los luchadores). Lo que se
ve mal son las 104 prendas del coach; las 167 rígidas están por revisar.

## Plan (borrador, a cerrar con el dueño)

1. **Receta por prenda** con `blender-clothing` sobre el original de 676k
   (S54, `hd_clothes.py`): la zona de cada prenda, su holgura y su grosor
   (sin que explote: limpiar antes las caras diminutas del original), los
   pesos de los huesos.
2. **Color bien pintado:** con la receta de cada prenda (franjas por altura,
   parches por ángulo, dibujos) horneado en una textura, no copiado de la
   prenda de 5k: bordes nítidos.
3. **Lo suelto** (faldas, capas, estandartes) con simulación de tela (la
   skill `arjun988-cloth-sim`: pines, colisión, asentado, horneado).
4. **Una a una:** cada prenda con su hoja (de frente, a medio muslo y
   entera, con las dos coaches), el dueño la aprueba o la corrige.
5. **La misma prenda para el combate:** reducida a juego con el cuerpo de
   5k (o pintada en su textura).
6. **Las piezas rígidas:** una hoja de las 167 para que el dueño diga cuáles
   se rehacen.

## Respuestas del dueño (2026-11-27)

- «Pues sí, dejamos el hub 2D en los muslos»: la imagen de S54; y luego
  «mejor completo en el hub»: entera, como en los cuatro menús.
- «Sobre las prendas, lo hacemos 1 por 1»: cada prenda con su hoja y su
  visto bueno antes de la siguiente.

## Para retomar (2026-11-27, el dueño hace /clear)

El dueño: «todo ok, ahora hago clear y hacemos los ítems 1 a 1 usando el
geoset + malla … usando la skill». **El método:** cada prenda con la skill
`blender-clothing` (`~/.claude/skills/blender-clothing/scripts/garment.py`)
como geoset + malla: la malla de la prenda hecha del cuerpo con la skill, y
la parte del cuerpo que tapa, fuera (su `--hide-body`). Prenda a prenda,
con su hoja y el visto bueno del dueño antes de la siguiente.

Lo que ya hay de las pruebas de S54 (todo en `~/codigo/capturas/s54/ropa/`,
nada en el build):

- `hd_clothes.py`: la prenda hecha del original de 676k con `garment.py`
  (la zona = lo que tapa la prenda de hoy, holgura 6 mm, pesos de los
  huesos, la piel tapada oculta); sin grosor (`THICK=0`: el `Solidify`
  explota en las caras diminutas del original; limpiarlas antes).
- `cloth_pose_geo.py`: posa el original y le quita las caras bajo una
  prenda (`GEOSET=<prenda.glb>,…`).
- `subdiv.py`: la tela de una prenda subdividida, los cuernos sin tocar.
- `coach_portrait_hdc.gd` / `coach_portrait_geo.gd`: el renderizador de la
  imagen con esas prendas (`--static=`, `--geoset=`, `--paint=`).
- Hojas: `44`–`47`. Lo que quedó mal: bordes de color borrosos (copiados
  de la prenda de 5k: pintar con la receta de `garments.json`), una
  rendija en la cadera, el borde del top del original asomando.

S54 sigue abierto por lo que no es ropa: el 3D del coach fuera del
arranque de la web y las medidas, las invocaciones con la reducción limpia,
los pies que quedan y la partida entera en web.

## Prenda 1 — arriba kepika (`torso_kepika`) (2026-11-27)

Script: `~/codigo/capturas/s55/ropa/hd_garment.py` (de `hd_clothes.py`;
`run.sh <coach> <prenda>` lo pasa y pinta la imagen de hoy y la nueva,
`sheet.py` hace las hojas). Nada en el build todavía: entra cuando el
método quede aprobado.

**El método** (geoset + malla, con `garment.py` de `blender-clothing`):

- **La zona, por la receta** (`garments.json`), no por la prenda de 5k: el
  mismo corte que `coach_garment.py` (cuello, cintura, la sisa como plano
  en el brazo), cada vértice del original por el hueso que más lo lleva.
- **La malla:** las caras del original en la zona (1 cm de más), soldadas
  (Meshy parte la piel en cada costura UV: sin soldar, quitar migajas
  dejaba agujeros), reducidas a 8 000 caras y relajadas 60 pasadas, a 6 mm
  de la piel como mínimo, con un muelle a su sitio fuerte junto al borde
  (el borde libre se hundía en la barriga) y flojo dentro. Así la tela pasa
  por encima de los músculos y de los pliegues del top del original, no
  los calca (con el original entero y 676k caras, ni 3 000 pasadas
  bastaban: el hombre parecía pintado).
- **Cortes limpios:** los dobladillos y los bordes de cada franja con
  planos, las caras fuera de la receta fuera, y lo que queda dentado
  (los bordes entre huesos) relajado a lo largo de sí mismo.
- **Color, de la receta, antes de mover nada:** `paint()` de
  `coach_garment.py` en el centro de cada cara: bordes nítidos.
- **Cuernos:** `add_extras()` de `coach_garment.py`, como en la de 5k.
- **Pesos:** los del original (`garment.py`); un trozo de cintura que el
  original pesaba al brazo colgado (en la pose del menú salía un pincho
  hacia la mano) toma los del tronco más cercano.
- **El geoset:** se oculta la piel que la prenda tapa de verdad (un rayo
  por vértice) y a 1,5 cm o más de su borde (pegado al borde, con la
  holgura, se veía el hueco por debajo); en la pose del menú, también la
  piel que asoma por fuera de la tela. Las caras quedan del lado de fuera
  de su hueso (el top del original va encima de la piel: al juntarse,
  algunas caras salían del revés).
- 7 400–7 600 triángulos (solo para la imagen del menú).

**Hojas:** `~/codigo/capturas/s55/01-torso_kepika-mujer.png` y
`01-torso_kepika-hombre.png` (hoy, nueva entera, y las dos de cerca).

**Lo que veo:** sin facetas ni dientes, franjas rectas, sin rendija en la
cadera, los cuernos en su sitio; la tela más ceñida que la de hoy. Quedan
el dobladillo de la mujer un poco ondulado por delante (la barriga), una
muesca de hombro en la sisa del hombre (es la sisa: sin mangas se ve el
hombro) y la franja oscura del cuello (la receta: 0–0,07).

Pendiente del dueño: visto bueno o correcciones de la prenda 1 antes de la
2.

**El cuello** (el dueño: «mejora el cuello, se ve raro»): la receta sube
el top hasta el cuello (`top: 0`), y con la sisa cortada al hombro queda
una tira estrecha hasta la garganta con la franja oscura encima (en el
hombre, un collar oscuro). Probé el escote recto más abajo
(`OVERRIDE='{"top": …}'` en `hd_garment.py`, la receta sin tocar):
hoja `~/codigo/capturas/s55/02-cuello-opciones.png` — A como estaba, B a
5 cm bajo el cuello, C a 9 cm. B queda limpio en los dos, con la franja
oscura como ribete del escote; C deja asomar en la mujer el borde del top
del original. Propuesta: B (`"top": 0.05` en `torso_kepika`, que también
cambiará la prenda de 5k cuando se reconstruya).

**El dueño eligió B** («el B pero arregla el top del hombre»): `"top": 0.05`
en `torso_kepika` (`garments.json`; la de 5k cambiará con él cuando se
reconstruya). El top del hombre tenía un mordisco en la sisa derecha: el
original pesa al brazo la piel de su pecho bajo las hombreras, y el plano
de la sisa a lo largo del brazo se la comía. Para un top sin manga
(`sleeve` ≤ 0), en `hd_garment.py`:

- la piel que el brazo lleva se queda si cae dentro del alcance del tronco
  a esa altura y en esa dirección (`trunk_reach`: lo más lejos que llega la
  piel del tronco, por centímetro y por 22,5°) y dentro de un corte
  vertical junto al hombro, o si la deja el plano de antes; las dos reglas
  solas fallaban en uno de los dos (un peto plano en el hombre, alas
  colgando a los costados de la mujer, que lleva el brazo pegado);
- esa piel del pecho toma solo los pesos del tronco y el hombro (con los
  del brazo, la tela se estiraba en láminas hasta el codo);
- la piel del propio brazo no se oculta (su cara interior mira a la tela y
  el rayo la encontraba: agujeros en el brazo).

Hoja: `~/codigo/capturas/s55/03-torso_kepika-{mujer,hombre}.png`. Queda en el
hombre una marca fina en el borde interior de los brazos (el canto de la
tela asomando junto al brazo) y en la mujer el dobladillo algo ondulado.

**Prenda 1 aprobada** (el dueño: «doy, ok, siguiente pieza»).

## Prenda 2 — pantalón kepika (`pants_kepika`) (2026-11-28)

Hecho junto con el arriba aprobado (`run.sh <coach> torso_kepika,pants_kepika`:
varias prendas en una pasada). Dos arreglos en `hd_garment.py`:

- **Las manos:** en reposo descansan contra los muslos, y los pesos por la
  cara más cercana daban a las caderas algo del brazo: en la pose del menú
  salían dos solapas hasta las manos. Pantalón, falda y botas no llevan
  nunca pesos del brazo (se quitan; si no queda ninguno, los del vértice
  de pierna más cercano).
- **Una prenda tras otra:** los grupos de la primera (zona, piel oculta)
  quedaban en el original y mandaban sobre sus huesos: los cuernos de la
  segunda caían en otro sitio (en el hombre, a los tobillos). Ahora la
  zona va en memoria y las máscaras se ponen al final; el hueso que manda
  en una cara no cuenta los grupos propios.

Hoja: `~/codigo/capturas/s55/04-pants_kepika-{mujer,hombre}.png`. 8 300–8 600
triángulos. Queda un poco de barriga entre el top y el pantalón en la mujer
(el top es corto; hoy se solapan).

**Prenda 2 aprobada** (el dueño: «continua»).

## Prenda 3 — botas kepika (`boots_kepika`) (2026-11-28)

Con el arriba y el pantalón (`run.sh <coach> torso_kepika,pants_kepika,boots_kepika`).
Sin arreglos nuevos: la receta (hasta media espinilla), la tela relajada
por encima de los dedos del hombre descalzo (la de 5k necesitaba su
`smooth`; aquí lo hace el relajado sobre la piel), los cuernos en la
espinilla, solo pesos de pierna. 8 400–8 600 triángulos.

Hoja: `~/codigo/capturas/s55/05-boots_kepika-{mujer,hombre}.png`. Queda una
línea fina oscura en la caña de la mujer (el borde de arriba). Las tres
prendas en Blender: 5 min por coach antes, 28 min en esta pasada (la
memoria del equipo, 11 GB; vigilarlo).

**Prenda 3 aprobada; el traje kepika entero** (el dueño: «doy por bueno y
hagamos un descanso. crea o mejora esa skill»).

## La skill `blender-clothing`, mejorada (2026-11-28)

`~/.claude/skills/blender-clothing` pasa a 1.3.0 (copia de la 1.2.0 en
`~/codigo/capturas/s55/ropa/blender-clothing-1.2.0.bak`). Lo aprendido con el
original de Meshy, ahora en `garment.py` (opciones nuevas, apagadas por
defecto): `--weld` (las costuras UV), `--fit N` (reducir y relajar la tela
por encima de los bultos, a `--offset` de la piel, con el muelle junto al
borde), `--orient-out`, `--drop-bones` (las manos sobre los muslos, la piel
bajo las hombreras) y `--hide-inset` (ocultar la piel por rayo, lejos del
borde); y en `SKILL.md`, una sección para cuerpos densos de IA o escaneo
con lo que no cabe en el script (cortar por receta con planos, pintar antes
de mover, varias prendas sin grupos en el original, la comprobación en la
pose que se pinta). Probado en un cuerpo de ensayo (102 400 caras, costura
abierta, una mano pegada a la cadera): 50 688 → 3 999 caras, 1 840 → 0
vértices con peso de mano, valles rellenos, sin piel atravesando.

Siguiente al volver: la prenda 4 (otra de las 104; orden por decidir con el
dueño) y pasar `hd_garment.py` al build cuando el método quede fijo.

## Mini sprints: todas las prendas del tirón (2026-11-28; desde el 29, dos trajes para la demo y el resto como expansión)

El dueño: «crea mini sprints de hacerlo todo con todas las prendas, un
check list ya me vale. para que tu lo hagas del tirón y yo solo te diga que
cosas no me han gustado». Cambia el modo: ya no hay visto bueno prenda a
prenda; hago cada mini sprint entero, con sus hojas, y el dueño señala lo
que no le gusta (se anota bajo el mini sprint y se rehace al final de él).

**Cómo:** cada prenda sola sobre las dos coaches, con el método aprobado
(`hd_garment.py`, ver prendas 1–3); hojas de pantalla, varias prendas por
página (hoy | nueva, mujer y hombre), numeradas por mini sprint en
`~/codigo/capturas/s55/<mini>/`. Lo que salga mal por mi lado lo arreglo
antes de enseñarlo y lo anoto aquí.

### S55a — Rapidez (antes de nada)

Una prenda hoy = 5–30 min por coach (cargar y posar el original de 676k).
Para 101 prendas: posar el original una vez por coach y hacer todas las
prendas de un tipo en esa misma pasada, cada una con su propio cuerpo
oculto (sus máscaras no se suman entre prendas de un mismo tipo).

- [x] `hd_garment.py`: una pasada, muchas prendas del mismo tipo, cada una con su `<prenda>_body.glb`
- [x] el renderizador: cada prenda con su cuerpo (`--static=` por pares)
- [x] `sheet.py`: página de varias prendas (hoy | nueva × mujer, hombre)
- [x] repetir el traje kepika con el nuevo camino y que salga igual

Hecho (2026-11-29):

- **Lo que tapa cada prenda va en memoria** (`HIDE`), no como máscara en el
  original: con 26 máscaras sobre 676k vértices cada paso del depsgraph las
  evaluaría todas. Tras posar, cada prenda exporta su cuerpo
  (`<prenda>_body.glb`, el original sin lo que esa prenda oculta, también lo
  que asoma en la pose) y `<coach>.glb` sigue saliendo con lo de todas.
- **Lo que faltaba de las recetas** en el camino HD (estaba en
  `coach_garment.py` y no en `hd_garment.py`): el abullonado (`puff`, y sus
  bordes como cortes), la bolsa y el vuelo del pantalón (`bag`, `flare`), el
  puño de la bota (`cuff`), el color de manga y su puño (`sleeve_col`,
  `cuff` del arriba) y el frente abierto (`open`). La holgura base sigue
  siendo la de HD (`EASE`, 6 mm), no la de la receta de 5k; lo demás se
  suma encima. `SMOOTH` por defecto 60 (lo aprobado).
- `run.sh`: «hoy» se pinta una vez con todas las piezas; «nueva», una por
  prenda con su cuerpo; cada una compuesta en `r/<coach>-<prenda>-{now,new}.png`.
  Pintado con `gamescope --backend headless` (la GPU del Ally): ~200 s por
  prenda en vez de ~360 s con xvfb (casi todo es leer el cuerpo de 37 MB).
- `sheet2.py <mini> <n> "<título>" g1,g2,…`: páginas de pantalla con dos
  prendas, cada una en una fila: mujer hoy | mujer nueva | hombre hoy |
  hombre nueva, recortadas a la zona de la prenda.
- Tiempos por fase en el log (`[tick] time …`).
- **Kepika de nuevo:** arriba y pantalón dan las mismas cifras que los
  aprobados (caras, piel tapada, lo que asoma); la bota cambia un poco
  porque ahora lleva su `cuff` (1,2 cm de vuelo arriba de la caña).
- Lento con el Ally ocupado (un juego abierto, 6 núcleos): Blender en un
  núcleo tardó ~75 min para tres prendas de la mujer.
- **Más rápido por prenda:** el hueso que manda en cada vértice y el BVH
  del original, una vez para todas (antes, por prenda); la comprobación de
  piel atravesada (`penetration`, 1,35 M de rayos, solo un número en el
  log) solo con `PEN=1`. De ~11 a ~4 min por prenda; posar y preparar el
  original siguen en ~25 min por pasada, pintar ~1 min por prenda.
- Hoja: `~/codigo/capturas/s55/s55a/01-…`, `02-boots_kepika.png`: el traje
  sale como el aprobado (cada prenda sola sobre su cuerpo).
- La falda de `skirt_superjefe` (en la lista de pantalones) es `kind:
  skirt`: va con las faldas (S55e), que necesitan su método.

### S55b — Los dos trajes de la demo (2026-11-29)

El dueño, al ver que una pasada de 13 prendas son ~3 h: «al ser una demo,
hagamos solo 2 sets […] y que el resto sea como expansión si el juego se
vuelve medio famoso». Los dos trajes: **kepika** (ya aprobado) y
**sedforme** (rojo, frente abierto, puños dorados: contrasta con el
marrón). Solo arriba, pantalón y botas: la falda y la marca de esos sets
necesitan su método (E4, E5) y quedan fuera. En la demo, las demás 98
prendas se ocultan hasta la expansión (no conviven la ropa nueva y la de
hoy).

Una pasada por coach (`~/codigo/capturas/s55/ropa/s55b.sh`): las tres de
sedforme y el arriba kepika otra vez con `HEM_HD` (el bajo 4 cm más abajo:
quita la franja de barriga que el dueño vio en kepika).

- [x] `torso_sedforme`
- [x] `pants_sedforme`
- [x] `boots_sedforme`
- [x] `torso_kepika` con `HEM_HD` (pantalón y botas kepika, como están)
- [x] hojas en `~/codigo/capturas/s55/s55b/` (borradas el 2026-12-01; rehechas el 2026-12-04 en `~/codigo/temp/garments/sheets/s55b/`)

Hecho (2026-11-29). Con el Ally libre, una pasada de cuatro prendas son
~1 min por coach (con el juego abierto eran horas: el equipo iba
estrangulado). Arreglado antes de enseñarlo, en `hd_garment.py`:

- **La tela con grosor** (`THICK`, 2,5 mm hacia dentro, mismos colores): de
  una sola capa, se veía negro su revés donde la vista pasa por encima del
  borde; en el hombre, una mancha oscura en el cuello (el escote de delante
  cae 4 cm más bajo que el de la espalda y se veía el revés de esta) y
  rayas en la sisa. El borde para la comprobación en la pose se guarda
  antes de engrosar (`RIM`).
- **El puño, con un corte limpio** a lo largo del brazo (pintado por cara
  salía en dientes de sierra).

Hojas: `~/codigo/capturas/s55/s55b/01`–`02` (cada prenda sola, hoy | nueva),
`03-set_kepika.png` y `04-set_sedforme.png` (el traje entero puesto;
`sets.sh`). Lo que veo: el bajo ya tapa la barriga en los dos; en sedforme
el arriba, ahora más largo, tapa la faja verde del pantalón (hoy se ve por
encima): camisa por fuera; si se quiere la faja a la vista, el arriba de
sedforme sin `HEM_HD`.

**El dueño:** «el cinturón verde [del] hombre se ve mal»; el largo del
arriba le da igual. Era el nudo de la faja: un `patch` redondo pintado
cara a cara (caras de ~1 cm), en dientes de sierra, y con el arriba largo
tapando la faja, una mancha suelta. Arreglado:

- **Bordes de color nítidos** para lo que no son franjas (`patches`,
  frente, lados, frente abierto): `sharpen()` en `hd_garment.py` parte cada
  arista donde la receta cambia de color (bisección a lo largo de ella) y
  une los dos puntos de cada cara; así ninguna cara cruza la línea.
- `torso_sedforme` con `"hem_hd": 0` (`garments.json`; el bajo HD por
  prenda): la faja queda a la vista.
- El nudo, en `pants_sedforme`, tres círculos que bajan y se estrechan (una
  punta colgando de la faja) en vez de uno redondo; también cambia la de 5k.

Hojas rehechas (`01`–`04`). Pendiente: el repaso del dueño.

**2026-12-01: el dueño borró `~/codigo/capturas`** (ocupaba demasiado), y con
ella las hojas y los scripts de S55, que no estaban en git.

**2026-12-04: los scripts, recuperados y en el repo.** Cada edición quedó en
los registros de las sesiones: repetidas en orden sobre una copia aislada
(sin red, Blender y Godot sustituidos), salen idénticos (la base de S54,
comprobada contra su volcado de entonces; las cifras de la pasada, iguales
a las de los registros donde no hubo arreglos después). Ahora:

- `godot/tools/blender/characters/hd_garment.py` (las prendas, del original);
- `godot/tools/blender/clothing/` (`garment.py` de la skill `blender-clothing`
  1.3.0, MIT, copiado: el repo construye sin la skill);
- `godot/tools/art/coach_portrait_hd.gd` (el renderizador con `--static=`);
- `godot/tools/art/garments/` (`pass.sh`, `sets.sh`, `sheet.py`, `grid.py`,
  `compose.py`): todo sale a `~/codigo/temp/garments/`.

Hojas rehechas en `~/codigo/temp/garments/sheets/s55b/` (`01`–`03` prenda a
prenda, `04`–`05` el traje entero). Una pasada de seis prendas: ~100 s por
coach; los trajes enteros, 4 min. Pendiente: el repaso del dueño.

**El dueño (2026-12-04):** «en las axilas hay como algo negro, en el
hombre». Eran dos cosas, arregladas en `hd_garment.py`:

- **Kepika (sin mangas): una solapa a cada lado.** Hasta 10 cm bajo la
  axila la prenda guardaba los pesos del brazo (en la sisa son los buenos):
  la tela del costado, dentro del alcance del tronco, se iba con el brazo
  al bajarlo y quedaba aplastada entre brazo y pecho, negra de sombra y
  tinta. En un arriba sin mangas, esa tela toma los del tronco hasta 2 cm
  bajo el hombro (`ARMPIT`); con mangas sigue como estaba (la manga se
  rompía por debajo).
- **Sedforme (con mangas): una cuña negra bajo la manga derecha.** No era
  tela: el agujero de la piel oculta. La cara interior del brazo mira a la
  tela del pecho, y en reposo el rayo la daba por tapada; posado, se veía
  su borde en dientes de sierra. Tras posar, la piel oculta que ninguna
  tela tapa vuelve, y la del brazo solo se oculta bajo tela del brazo
  (`BARE_RANGE`, en `posed_hide`).

Probé también a pegar al costado lo que sobresale bajo la axila: apenas
movía nada y aplastaba los cuernos de la mujer; fuera. Hojas rehechas en
`~/codigo/temp/garments/sheets/s55b/`.

El dueño: «aún veo marca sin pintar en la axila, pero déjalo estar, al ser
una demo». S55b cerrado; la marca queda para la expansión.

### S55c — Al build y al combate

- [x] `hd_garment.py` a `godot/tools/blender/characters/` (2026-12-04)
- [x] `build.py` (las imágenes de los menús con estos dos trajes; sello por prenda)
- [x] en la demo, solo las prendas de los dos trajes en la tienda / el armario (las demás, ocultas, no borradas)
- [x] las seis prendas del combate (5k): reducidas de las HD
- [x] smokes y `check.py` en verde
- [x] la hoja de las 167 piezas rígidas (paso 6 del plan) para que el dueño diga cuáles se rehacen

Hecho (2026-12-04, el dueño: «sí, hazlo, termina los sprints»):

- **Una sola lista:** `garments.json` `"_demo"` (las seis prendas). De ella
  salen el build, el renderizador y lo que el servidor oculta.
- **Los menús** (`build.py`, paso 5c): tras posar el original, `hd_garment.py`
  hace las seis prendas de cada coach (`out/hd/garments/<coach>/`, sello
  `hdgarments:`), y `coach_portrait.gd --garments=<dir>` pinta cada una con
  su nombre de pieza (`torso_kepika`…): el juego no cambia. Cada prenda,
  encendida sola y recortada donde su propio cuerpo (el original sin lo que
  ella oculta) queda delante. Las otras 98 no tienen capa (nadie puede
  ponérselas): la web baja menos.
- **Ocultas en el servidor:** `server/content/cards/hidden.json` (98 cartas,
  lo escribe `build.py equipment`; `check.py` falla si no casa con
  `"_demo"`). `Cards.Hidden`: no las ofrecen la tienda de cada Card Master ni
  el bazar, los sobres, las cartas a elegir cada pocas victorias, las de
  inicio ni las recompensas de los desafíos (un desafío que solo pagaba
  prendas ocultas paga fichas, como los que no dan cartas). Quien ya tenga
  una, la conserva (`Get` la sigue encontrando). Pruebas:
  `TestHiddenCards`, `TestShippedHiddenCards`, `TestHiddenRewardNotGranted`.
- **El combate (5k):** las de hoy tenían el arriba kepika del hombre sin
  espalda, el sujetador del original asomando sobre el escote bajo y los
  bordes de color en dientes de sierra. Ahora salen de las HD, en la misma
  pasada (`export_combat` en `hd_garment.py`, `<prenda>_5k.glb`, que el
  build copia sobre las de `coach_garment.py`): en reposo, sin el forro,
  caras planas unidas hasta 5° sin cruzar un borde de color (triangulado
  por orejas: el de por defecto dejaba triángulos del revés, agujeros) y el
  resto con un colapso que no toca los bordes de color, hasta 3 400
  triángulos. Lo aprendido por el camino:
  - **Los pesos, los del cuerpo de 5k** (`built_weights`), no los del
    original: con los del original, en la pose de combate la tela y el
    cuerpo se doblaban distinto y el cuerpo asomaba (la braga verde de la
    mujer, sus rodilleras). La manga mira todo el cuerpo; lo demás, no la
    piel del brazo (las manos descansan en los muslos).
  - **Lejos del cuerpo que tiene el juego** (`<built.glb>`), no solo del
    original: la reducción a 5k sobresale unos mm en sitios.
  - **Por capas** (`LAYER`, `OVER`): el pantalón primero; el arriba, 12 mm
    por encima de él (a 6 mm la cintura oscura del pantalón asomaba en la
    franja naranja de la mujer); las botas, por encima de su bajo.
  - **La tela se pinta por los dos lados** (`toon_two.gdshader`, materiales
    `cloth_*`): por el escote abierto se veía el revés del cuello, y con el
    revés descartado lo que se veía era la tinta (casco invertido) en negro.
    Así no hace falta forro (con forro no cabían en el presupuesto).
  Hojas: `~/codigo/temp/garments/combat/cmp-{f,m}-{kepika,sedforme}.png`
  (antes | nueva). Quedan las manchas blancas en las rodillas de la mujer,
  que ya tiene la HD (la pintura de la receta sobre sus rodilleras).
- **Comprobado:** `build.py equipment` y `check.py` (0 fallos; prendas 12,4
  MB), `run_tests.sh --headless` (26 suites, 1685, 0 fallos), `go test
  ./...` del servidor, y los smokes `coach_look`, `inventory`, `cardpick`,
  `world` (las tiendas, 41/0), `hub`, `report` y `fight`, cada uno con su
  servidor (`seeded_smoke.sh`). La partida entera de S53 en el build web
  (S54, abajo).
- **La hoja de las 167 piezas rígidas:** `~/codigo/temp/sheets/rigid/`
  (`coach-<ranura>[-n].png`, 92 del coach; `fighter-<ranura>[-n].png`, 75 de
  los luchadores), cada carta con su número, su pieza y la figura que la
  lleva. Para que el dueño diga cuáles se rehacen; las demás se quedan.

**S55 cerrado para la demo (2026-12-04):** los dos trajes en menús y
combate, las otras 98 prendas ocultas. Queda del dueño la lista de piezas
rígidas a rehacer (si alguna); la expansión (E1–E5, abajo) espera a que el
juego tire.

## Expansión: el resto de prendas (si el juego tira)

Fuera de la demo (2026-11-29). El método es el de S55a–b; cada pasada de
13 prendas, ~3 h por coach con el equipo ocupado. **Más rápido** antes de
empezar: exportar el cuerpo posado una vez y que cada prenda diga qué caras
oculta (hoy, 13 copias de 37 MB: ~23 min por pasada), y guardar el original
ya preparado (esqueleto, pesos, máscara: ~25 min por pasada) para las
pasadas siguientes del mismo coach.

### E1 — Arriba (26)

Primer intento (2026-11-29), en pasadas de 13 por coach. Primera vista,
la mujer (tanda A): colores, franjas, mangas largas y el frente de
`alamodaken` bien; las manchas de `delantal` y `gelatina` son los `patches`
de la receta. **Fallo de todas:** el dobladillo quedaba sobre el cinturón,
con una franja de barriga (la de hoy llega a él; lo mismo que se vio en
kepika). La cintura del original cae más alta que la línea del cinturón:
el bajo baja 4 cm en HD (`HEM_HD`, no en los tops cortos, `bottom` < 0),
por detrás del cinturón. El hombre ya sale con él; la mujer se repite.

Tanda B de la mujer (bajo viejo): extras (pinchos, perlas, gafas, flor,
monedas) en su sitio, el top corto de `lolomg` corto. Las mangas largas
(`lmental`, `camisa`, `wabbit`) se abren algo más en la muñeca que hoy: pasan
por encima de los brazales del original (lo juzga el dueño).

El Ally se apagó a media tanda A del hombre (perdida) y la demo pasó a
dos trajes: las 26 de la mujer quedan hechas con el bajo viejo en
`~/codigo/capturas/s55/ropa/r/coach_7001-torso_*` (prueba, no valen: falta
`HEM_HD`). Para seguir algún día: una pasada de 13 por coach con
`run.sh <coach> <prendas>`, ~3 h con el Ally ocupado (ver «Más rápido» abajo).

- [ ] `torso_squire`
- [ ] `torso_camisa`
- [ ] `torso_locion`
- [ ] `torso_jalatranki`
- [ ] `torso_joroba`
- [ ] `torso_delantal`
- [ ] `torso_alamodaken`
- [ ] `torso_justa`
- [x] `torso_kepika`
- [ ] `torso_gelatina`
- [ ] `torso_sedforme`
- [ ] `torso_rompedora`
- [ ] `torso_wabbit`
- [ ] `torso_grilembore`
- [ ] `torso_lmental`
- [ ] `torso_jalabol`
- [ ] `torso_gosbaster`
- [ ] `torso_guerra`
- [ ] `torso_kamas`
- [ ] `torso_superjefe`
- [ ] `torso_lolomg`
- [ ] `torso_wonejo`
- [ ] `torso_samara`
- [ ] `torso_lenosa`
- [ ] `torso_nuboso`
- [ ] `torso_zar`

### E2 — Pantalones (20)

- [ ] `pants_grilembore`
- [ ] `pants_bombachos`
- [ ] `pants_jalatranki`
- [ ] `pants_greguescos`
- [ ] `pants_salteadorillo`
- [ ] `pants_ladilla`
- [ ] `pants_tribuno`
- [x] `pants_kepika`
- [ ] `pants_gelatina`
- [ ] `pants_sedforme`
- [ ] `pants_rezina`
- [ ] `pants_rompedor`
- [ ] `pants_escudero`
- [ ] `pants_wabbit`
- [ ] `pants_lmental`
- [ ] `pants_alucard`
- [ ] `pants_jalabol`
- [ ] `pants_superjefe`
- [ ] `pants_lolomg`
- [ ] `skirt_superjefe`

### E3 — Botas (27)

- [ ] `boots_squire`
- [ ] `boots_botines`
- [ ] `boots_botalabaza`
- [ ] `boots_jalabotas`
- [ ] `boots_babuchas`
- [ ] `boots_claveteadas`
- [ ] `boots_salteadorillo`
- [ ] `boots_danadas`
- [ ] `boots_aplastacampis`
- [x] `boots_kepika`
- [ ] `boots_gelatina`
- [ ] `boots_sedforme`
- [ ] `boots_rompedoras`
- [ ] `boots_wabbit`
- [ ] `boots_campeon`
- [ ] `boots_campierrele`
- [ ] `boots_grilembore`
- [ ] `boots_lmental`
- [ ] `boots_alucard`
- [ ] `boots_jalabol`
- [ ] `boots_stasis`
- [ ] `boots_pio`
- [ ] `boots_superjefe`
- [ ] `boots_wonejo`
- [ ] `boots_lenosas`
- [ ] `boots_nubosas`
- [ ] `boots_zar`

### E4 — Faldas (18)

Método nuevo: la falda de 5k es un tubo desde la cintura, no la piel (la
receta `skirt()`); en HD, el tubo a la medida del original, sus caderas y
muslos como colisión (simulación de tela de la skill: asentado y horneado)
y los pesos de cadera a medio muslo como la de 5k.

- [ ] el método, probado en `skirt_kepika`
- [ ] `skirt_gobkool`
- [ ] `skirt_pano`
- [ ] `skirt_dentada`
- [ ] `skirt_viento`
- [ ] `skirt_sudario`
- [ ] `skirt_tribuno`
- [ ] `skirt_kepika`
- [ ] `skirt_sedforme`
- [ ] `skirt_wabbit_tail`
- [ ] `skirt_campeon`
- [ ] `skirt_campierrele`
- [ ] `skirt_alucard`
- [ ] `skirt_jalabol`
- [ ] `skirt_kamas`
- [ ] `skirt_gosbaster`
- [ ] `skirt_wonejo`
- [ ] `skirt_nuboso`
- [ ] `skirt_lolomg`

### E5 — Marcas / tatuajes (13)

Método nuevo: un emblema sobre la piel (`mark()` en `coach_garment.py`); en
HD, la piel del original alrededor del punto, a 3 mm, con el emblema.

- [ ] el método, probado en `mark_kepika`
- [ ] `mark_keltos`
- [ ] `mark_jalatranki`
- [ ] `mark_skull`
- [ ] `mark_salteadorillo`
- [ ] `mark_scars`
- [ ] `mark_kepika`
- [ ] `mark_sedforme`
- [ ] `mark_claws`
- [ ] `mark_mill`
- [ ] `mark_paginas`
- [ ] `mark_wings`
- [ ] `mark_feather`
- [ ] `mark_lolomg`

