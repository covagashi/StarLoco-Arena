# S51 — Pippop Arena en itch.io

**Planificado:** 2026-11-24 · **Hito:** M5 — Release · **Tamaño:** S · **Estado:** ✅ cerrado (2026-12-04, dueño: la página de itch.io está hecha)

## Decisión del dueño (2026-11-24)

«¿Cómo haría para que el juego se pueda poner en itch.io?» Visto que otro
juego de Godot (The Alchemist) se juega en itch.io en el navegador:

- **Solo el cliente web**, nada duplicado: «no quiero tener dist y web a la
  vez… solo añadimos web». Sin descargas de Windows, Linux ni macOS.
- itch.io es **el único sitio donde se juega**: `alfa-pippop.covaga.dev`
  redirige a la página de itch y queda solo para la conexión del juego
  (`/ws`).
- Se quitan los presets de escritorio de `export_presets.cfg`.

## Hecho

- **Cliente:** `WebAssets.server_url()` ya no busca el servidor en la página
  (en itch.io la página está en `*.itch.zone`, que no tiene servidor): usa
  `WebAssets.SERVER` = `wss://alfa-pippop.covaga.dev/ws`, salvo que la página
  lleve `?server=` (las pruebas de `tools/web/`).
- **`export_presets.cfg`:** solo el preset `Web` (sin hilos desde S44, así
  que itch.io no necesita SharedArrayBuffer ni COOP/COEP).
- **`build.py --pack`** quitado: copiaba el arte junto a un ejecutable de
  escritorio. `pack_arenas.gd` se queda, porque `pack_web.gd` lo usa.
- **Worker** (`server/deploy/cloudflare/alfa-pippop.worker.js`): con
  `ITCH` relleno, todo lo que no sea `/ws` redirige a la página de itch;
  vacío, sigue pasando la página como hasta ahora. **Sin desplegar** hasta
  que exista la página.
- AGENTS.md: el único build es el web.

**Verificado:** `run_tests.sh --headless` (24 suites, 1544). Export web
nuevo servido sin COOP/COEP dentro de un iframe de otro origen, como itch.io,
sin `?server=`: abre `wss://alfa-pippop.covaga.dev/ws`, JUGAR crea la cuenta
demo y llega a «Crea tu jefe» (la cuenta demo de la prueba caduca sola a los
30 días).

## Guardar mi progreso (dueño, 2026-11-24)

Respuestas del dueño: correo y contraseña (para recuperarla); el aviso sale
**tras el primer combate ganado** («¿Guardas tu progreso?», Ahora / Más
tarde); se vuelve a entrar con **«Ya tengo cuenta»** junto a JUGAR, con
«¿Olvidaste la contraseña?». Correos por Cloudflare (el dueño paga Workers).

Decidido con criterio (el porqué):

- **Todo dentro del juego**, por el socket, sin abrir el portal web: en
  itch.io el juego vive en un iframe y salir de él a otra web despista.
  Recuperar la contraseña: el servidor manda **un código de 6 cifras** por
  correo y se escribe en el juego con la contraseña nueva.
- **El login pasa a ser el correo** (en minúsculas): el `Name` de la cuenta
  ya es único, así que no hace falta otra columna; un login con «@» nunca
  puede ser uno de demo.
- **El navegador no guarda la contraseña.** En itch.io todos los juegos
  HTML5 comparten el mismo origen (`html-classic.itch.zone`), así que lo que
  guarda uno lo puede leer otro. Al guardar, la clave aleatoria de la demo
  pasa a ser una **llave de este navegador** (tabla `account_keys`, con
  hash) y el navegador sigue entrando con correo + llave; al entrar con
  «Ya tengo cuenta» el servidor da una llave nueva. La contraseña solo viaja
  al escribirla.
- **Producción, con `auto_register: false`** al desplegar: hoy oracle-2 lo
  tiene encendido y un correo mal escrito en «Ya tengo cuenta» crearía una
  cuenta vacía. Las de demo siguen por `demo_accounts`.
- Las cuentas guardadas dejan de ser demo: entran en la temporada y no se
  borran a los 30 días.
- La privacidad (`/privacy`) dice que se guarda el correo y para qué.

### Hecho

- **Servidor:** migración 24: `account_keys` (llaves de navegador con
  SHA-256; la de la demo guardada conserva su bcrypt) y `password_resets`
  (6 cifras, 15 min, 5 intentos, uno por cuenta: pedir otro lo reemplaza).
  `AccountRepo.ClaimDemo` en una transacción (solo demo, correo libre: el
  `Name` pasa a ser el correo y la clave de la demo, una llave);
  `AddKey`/`VerifyKey` (como mucho 20 por cuenta), `CreateResetCode`,
  `VerifyResetCode`, `ResetPassword` (borra todas las llaves). Borrar una
  cuenta borra sus llaves y su código.
- **Login (1025):** un login con «@» se pasa a minúsculas y **nunca** se
  auto-registra, aunque `auto_register` esté encendido; entra la contraseña
  o una llave.
- **Opcodes Godot** (`game/account_save.go`, `OPCODE-INVENTORY.md`):
  60070 → 60071 guardar (códigos 0 ok, 1 no es demo, 2 correo, 3 contraseña
  <8, 4 correo cogido, 5 demasiados intentos, 8 error); 60072 → 60073 llave
  (32 hex, «» si no); 60074 → 60075 pedir código y 60076 → 60077 cambiar
  (6 código mal, 7 caducado o gastado), los dos **antes de entrar**.
  Pedir código responde «enviado» también a correos que no existen; tope
  por dirección (`limits.password_resets_per_ip_hour`, 5) y uno por minuto
  y cuenta. Guardar y cambiar gastan del cupo de logins (bcrypt). El 60001
  lleva `account_demo`.
- **Correo:** `internal/mail`, SMTP con TLS directo (465) por `net/smtp`;
  sección `mail:` (`host`, `port`, `username`, `password`, `from`,
  `from_name`) y `ARENA_MAIL_*`. Sin host no envía: escribe el código en el
  log («dev mode»). Asunto «Pippop Arena — tu código», cuerpo en español e
  inglés.
- **Privacidad:** `/privacy` 1.1 (2026-11-24): el correo de una cuenta
  guardada, solo para entrar y recuperar la contraseña (es/en/fr/de).
- **Cliente:** `demo_account.cfg` = {login, password (la llave), claimed}.
  Tras **la primera victoria** (el informe, y la subida de nivel si la hay,
  se cierran antes), `save_account_panel.gd`: «¿Guardas tu progreso?» con el
  jefe al lado, Más tarde / Ahora; luego correo, contraseña ×2, Guardar;
  luego «¡Progreso guardado!». Como mucho una vez por sesión hasta guardar.
  **Opciones → Cuenta** tiene «Guardar mi progreso» mientras es demo. En el
  login, **«Ya tengo cuenta»** bajo JUGAR (correo, contraseña, Entrar,
  «¿Olvidaste la contraseña?» → correo → código + contraseña ×2 → entra).
  Tras entrar con contraseña se pide una llave (60072) y solo se guarda
  esa. Si la llave guardada ya no vale (tras un cambio de contraseña),
  JUGAR dice que se entre con «Ya tengo cuenta». Textos en es/en/fr.
- **Pruebas:** Go: `TestClaimDemo`, `TestClaimDemoRefusals`,
  `TestAccountKeys`, `TestResetCodes`, `TestDeleteAccountRemovesKeys`,
  `TestResetMessage`, `TestSendResetCode`, `TestValidEmail`,
  `TestResetPerIPHour`, e2e `TestSaveDemoAccount`. Godot:
  `test/unit/demo_account_test.gd`; `test/save_account_smoke.gd` con
  `godot/tools/save_account_smoke.sh` (servidor propio con
  `demo_accounts` y sin `auto_register`, un `user://` por «navegador», 7
  fases; capturas en `~/codigo/capturas/s51/`);
  `godot/tools/web/save_account_test.mjs` (Chromium, la build web).

Desvíos y decisiones:

- La llave de la demo guardada se queda con su hash bcrypt (no se conoce la
  clave en claro); `VerifyKey` acepta los dos.
- Contraseñas: 8 a 72 bytes (el límite de bcrypt), y solo caracteres que
  viajan en cp1252: el login (1025) los manda así, y una contraseña con
  emoji no entraría nunca.
- «Ahora» no cuenta como guardado: si se cierra el formulario, el aviso
  puede volver tras otra victoria en otra sesión.
- Encontrado: en la web, cerrar una ventana y abrir otra en el mismo
  fotograma desajusta el historial del navegador; dos seguidas (Menú →
  Opciones → Guardar) sacaban la página del juego. El formulario se abre
  encima de Opciones; el fallo de `GuiLayer` sigue para otros saltos.
- Arreglado de paso: `go vet ./...` (copylocks en `store/seasons.go`).

**Verificado:** `go test ./...` (1451 tests y subtests en verde, 8 saltados,
0 fallos), `go vet ./...` limpio; `run_tests.sh --headless` (25 suites, 1601
comprobaciones, 0 fallos); `save_account_smoke.sh` 46/46 en 7 fases (es, y
fr/en para las capturas); `login_smoke` y `slots_smoke` siguen en verde; la
build web (`--export-release Web` + `pack_web.gd`) en Chromium contra un
servidor local: guardar desde Opciones, volver con JUGAR tras recargar y
«Ya tengo cuenta» en otro navegador, 4/4. Sin probar: el envío SMTP real
(no hay cuenta de correo); nada desplegado.

### Práctica guiada (dueño, 2026-11-24) → sprint propio después de esto

«¿No hay pelea de práctica con el típico parpadeo indicando la acción y un
bocadillo de texto?» Hoy los 10 consejos de Nilo salen todos antes del
combate (hasta «¡Genial, le has dado!» antes de dar). El dueño: **paso a
paso**, Nilo en un bocadillo en cada momento (colocar, Listo, moverse,
atacar, terminar turno), parpadea lo que hay que tocar, y solo avanza cuando
lo haces. Va después de «Guardar mi progreso».

### Invitado en la alfa (dueño, 2026-11-25)

«Pon la opción de entrar como guest; al ser una alfa, déjalo como guest.»
En preguntas: **renombrar y esconder lo de guardar**.

- JUGAR pasa a **«Jugar como invitado»** (en «Play as guest», fr «Jouer en
  invité»), y la nota dice «Alfa gratis… juegas como invitado».
- **«Guardar mi progreso» apagado** con `Features.SAVE_ACCOUNT = false`: no
  sale el aviso tras la victoria, ni «Ya tengo cuenta», ni la entrada de
  Opciones. El código y el servidor se quedan; se enciende con el
  interruptor. Los smokes de S51 lo encienden con `-- --save-account`;
  `save_account_test.mjs` necesita un export con el interruptor encendido.
- Con esto, publicar en itch.io ya no espera a los correos.

**Verificado:** `run_tests.sh --headless` 25 suites, 1601/0;
`save_account_smoke.sh` (con `--save-account`) todas las fases OK; build web
con el interruptor apagado: la entrada es solo «Jugar como invitado», en
es/en/fr (`~/codigo/capturas/s51/invitado/`).

## Falta

- [ ] **Dueño:** crear la cuenta y la página de itch.io (nombre Pippop
      Arena; gratis; tipo HTML5, «This file will be played in the browser»;
      viewport 1280×720; botón de pantalla completa; **sin** «Mobile
      friendly»; SharedArrayBuffer **sin** marcar; declarar el uso de IA).
      Pasar una clave de API de butler (va a `~/.secrets`).
- [x] Subir (2026-11-25): página **covagashi.itch.io/pippop-arena**
      (borrador, id 4994836, la creó el dueño). Export + `pack_web.gd`
      (178 MB, 67 ficheros) y `butler push dist/web
      covagashi/pippop-arena:web --userversion s52-6eebbd6` → build
      #2499234, procesado. Butler en `~/.local/bin` (v15.32.0); la clave del
      dueño en `~/.secrets/itch_api_key` (la que guarda `butler login` en
      `~/.config/itch/butler_creds` solo sirve para subir).
- [x] **La página (2026-11-25, en un Chromium normal con la sesión del
      dueño, por CDP: el de Playwright no pasa la comprobación de
      Cloudflare):** tipo HTML, la subida `web` jugable en el navegador,
      1280×720, botón de pantalla completa, sin «Mobile friendly» ni
      SharedArrayBuffer; descripción, lema, género Strategy, 10 etiquetas,
      declaración de IA (gráficos, sonido, texto, código, con frase);
      portada 630×500, 5 capturas en inglés (en la barra lateral), tema en
      la paleta del juego (índigo, coral, oro; Lilita One + Nunito), banner
      con el título y la arena de hielo detrás de «Run game». Borradas las
      subidas `windows` y `macos` de septiembre. Copia de las imágenes y el
      texto en `~/codigo/marketing/itch/`.
- [x] **Probado en la página en borrador:** carga dentro del iframe de
      itch (`html-classic.itch.zone`), «Jugar como invitado» conecta con
      oracle-2, crea el jefe y llega al lobby. Los combates, con el mismo
      build y servidor en `fight_load_test.mjs` (arriba).
- [x] **Perfil (dueño, «deja bonito mi perfil»):** los otros juegos
      (Goblin Slayer 2048, La cueva) pasados a borrador, no borrados (el
      dueño eligió ocultar); nombre «Covagashi», marcado como desarrollador,
      bio corta con el enlace a la página, tema con la misma paleta y un
      banner «Covagashi · Maker of Pippop Arena». El avatar, el suyo.
- [x] **Antes de publicar** (dueño, 2026-11-24): «Guardar mi progreso» pasa
      la cuenta demo a una cuenta con correo y contraseña, sin perder nada,
      y se puede recuperar la contraseña por correo. Correo por Cloudflare
      (el dueño paga Workers), como el SMTP de pasaexam. Hecho (arriba);
      falta al desplegar: `auto_register: false` y la cuenta SMTP en
      `ARENA_MAIL_*` de oracle-2.
- [x] **oracle-2 con S51 + S52 (2026-11-25):** imagen
      `dofusarena-2.70:s52` (`~/arena-s52/build`, binario estático de
      `6eebbd6`, `config.oracle.yaml` con `auto_register: false`),
      contenedor `deploy-arena-1` con los mismos volúmenes, puertos y
      variables; `/health` 200. La web de `/srv/pippop-demo`, el mismo
      export que itch (manifiesto idéntico por las dos URLs).
      `fight_load_test.mjs` contra `wss://alfa-pippop.covaga.dev/ws`: cuenta
      demo, jefe, recluta y 3 combates (arenas 10, 10, 12) sin errores del
      motor. SMTP sin poner: «Guardar mi progreso» está apagado en la alfa.
      **Volver atrás:** base en `~/arena-s52/arena.db.bak-2026-11-25`
      (copiada con el servidor parado), contenedor anterior parado como
      `deploy-arena-1-s50`, web anterior en `~/arena-s52/web-prev-s50`.
- [x] **Dueño:** hacerla pública (2026-12-05).
- [x] Poner la URL en `ITCH` del Worker y desplegarlo; en oracle-2, que
      Caddy redirija también la IP directa salvo `/ws` (2026-12-05, abajo).
- Nota: dentro del iframe de itch.io el navegador guarda los datos del juego
  aparte, así que la cuenta demo puede perderse con más facilidad
  (BACKLOG §13: pasar la cuenta demo a correo y contraseña).

## Despliegue de S53–S55 (2026-12-05)

- **oracle-2:** imagen `dofusarena-2.70:s55` (`~/arena-s55/build`, binario
  estático de `3303c7f1`, la misma `config.oracle.yaml`), contenedor
  `deploy-arena-1` con los mismos volúmenes, puertos y variables;
  `/health` 200. **Volver atrás:** base en
  `~/arena-s55/arena.db.bak-2026-12-05` (copiada con el servidor parado),
  contenedor anterior parado como `deploy-arena-1-s52`, web anterior en
  `~/arena-s55/web-prev-s53`.
- **Web del servidor** (`/srv/pippop-demo`, la que pasa el Worker): el mismo
  export que itch, con los `.gz` rehechos (el `index.html.gz` era del
  11-21, más viejo que su `index.html`).
- **itch.io:** `butler push … :web --userversion s55-3303c7f1` (sin los
  `.gz`) → build #2601674, procesado.
- **Comprobado:** `first_play_test.mjs` con ese build contra
  `wss://alfa-pippop.covaga.dev/ws` (producción): la partida entera, hasta
  «¡Ya sabes pelear!».
- **El Worker, con la redirección (2026-12-05, al publicar el dueño la
  página):** `ITCH` = la página de itch, subido por la API. Comprobado:
  `alfa-pippop.covaga.dev/` y cualquier otra ruta → 302 a itch; `/ws` →
  101 (el WebSocket sigue pasando al servidor). Y desde el propio marco de
  itch (`html-classic.itch.zone`, build 2601674): carga en ~25 s, JUGAR crea
  la cuenta demo contra producción y llega a «Crea tu jefe».
- **Caddy (oracle-2):** la IP directa y `140-238-172-196.sslip.io` también
  redirigen a itch salvo `/ws` (copia en `/etc/caddy/Caddyfile.bak-2026-12-05`;
  `caddy validate` y recarga). La web de `/srv/pippop-demo` ya no se sirve.
  Ojo: ese bloque servía los `.gz` precomprimidos, así que el
  `index.html.gz` viejo daba la página del 11-21.
- (Antes, el mismo día: el Worker sin la redirección, la página de itch.io sigue en
  borrador (la API: `published: false`; anónimo, 404). Con `ITCH` relleno
  el dominio mandaría a todos a un 404. Falta que el dueño la publique
  (Edit game → Visibility → Public); luego, `ITCH` y desplegar (la sesión
  de wrangler se renueva con su `refresh_token`; subida por la API, como el
  2026-11-16).)

## Retirada (2026-12-08, dueño: «tira la web y el VPS, quita el itch.io»)

- **Cloudflare:** borrados el dominio `alfa-pippop.covaga.dev` y el Worker
  `alfa-pippop` (el código sigue en `server/deploy/cloudflare/`).
- **oracle-2:** quitados los contenedores `deploy-arena-1*` y la pila
  `pippop-arena` (server, postgres, redis; `arena.pippop.shop`); su crontab
  (copia en `~/crontab.bak-2026-12-08`); Caddy parado y deshabilitado (solo
  servía Pippop; copia en `/etc/caddy/Caddyfile.bak-2026-12-08`). Los datos
  se quedan en disco (volúmenes `deploy_arena-state`, `pippop-arena_*`,
  `ops_*`; `~/arena-s*`, `/opt/pippop-arena`, `/srv/pippop-demo`). El VPS
  sigue encendido: también tiene API, contentbot, vipfunnel y cloudflared.
- **itch.io:** la API de itch no borra páginas; queda para el dueño
  (Dashboard → Pippop Arena → Edit game → Delete, o Visibility → Draft).
