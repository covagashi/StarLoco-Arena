# S16 — Release pública 1.0

**Planificado:** 2026-10-16 · **Hito:** M5 — Release 1.0 · **Tamaño:** M · **Estado:** ⚪ pendiente: anunciar que estamos en alfa (dueño, 2026-12-04)

> **Dueño (2026-12-04):** «el S16 es para decir que estamos en alfa»: el
> sprint pasa a ser el anuncio de la alfa (la demo web en itch.io, contra
> `alfa-pippop.covaga.dev`). Lo de abajo (release 1.0 empaquetada, instancia
> endurecida, legal) queda como esbozo para cuando toque la 1.0.

> **Aplazado por completo (dueño, 2026-10-25):** no se toca nada de este sprint
> hasta que se cambien los assets. Al volver, revisar el esbozo entero: el
> cambio de assets puede mover el empaquetado, el generador y la parte legal.

## Heredado de S15 (2026-10-25)

- Probar `dist/windows/PippopArena.exe` en un Windows real.
- macOS: firma y notarización (cuenta de Apple, decide el dueño).
- Job de CI que exporte las tres plataformas sin assets (S03).
- El cliente en la release junto al servidor (GoReleaser).
- `make_assets.sh` sin Go ni Pillow: los `dump*` dentro del binario del
  servidor o un binario propio; la etapa gui con el lector PNG de la
  librería estándar.

## Objetivo

Publicar la 1.0: cliente y servidor en una release, una instancia pública
configurada de forma segura y documentación para jugadores y operadores.

## Pipeline

- [ ] `release.yml` solo se dispara con pushes a **`v2.70`**, y el trabajo vive en
      `main-covaga`. La última release es `v0.5.1` (2026-08-27): todo lo de después
      no se ha publicado. Decidir la rama de release.
- [ ] Publicar la imagen Docker (hoy compose la construye en local), con
      `seedaccount` dentro (el README de deploy ya la da por incluida y no lo está).
- [ ] El `.exe` de Windows sin firmar: decidir.

## Instancia pública

- [ ] `limits.auto_register: false` y `limits.first_account_is_admin: false`
      (por defecto están a `true`; con el segundo, gana la carrera quien conecte
      primero).
- [ ] Copias de seguridad de la base de datos y prueba de restauración.
- [ ] Alertas mínimas (hoy hay `/health`, `/status` y pprof, pero nada avisa).
- [ ] TLS en el proxy inverso. El protocolo del juego va en claro, contraseña
      incluida, y no se puede cambiar sin romper el cliente retail. Con el
      cliente Godot sí se podría: decidirlo.
- [ ] **Limpiar el VPS del dueño antes del deploy** (dueño, 2026-11-11: "así
      no me olvido"). Quitar estos contenedores viejos:
      `deploy-arena-1` (Up 5 weeks), `pippop-arena-server` (Up 2 months),
      `pippop-arena-redis` (Up 3 months) y `pippop-arena-postgres` (Up 3
      months). Antes de borrar el de Postgres, sacar una copia de su base por
      si hay algo que conservar.

## Documentación y legal

- [ ] Los documentos se contradicen sobre el mirror del cliente:
      `DISCLAIMER.md` y `AGENTS.md` dicen que no se enlaza (y un test fija la URL
      vacía por defecto), mientras que `README.md`, `CONTRIBUTING.md`,
      `docs/QUICKSTART.md` y la tabla de `AGENTS.md` lo describen.
- [ ] `SECURITY.md` de la raíz: rellenar el contacto y revisar la frase "not
      intended for production".
- [ ] `server/docs/WEB-PORTAL.md` desactualizado (faltan legal, borrado de
      cuenta, bug reports, webhook, i18n, sitemap).
- [ ] Guía de inicio para el **cliente Godot** (`QUICKSTART.md` solo cubre el
      retail).
- [ ] Decisiones del dueño: ¿JS en el portal? ¿Seguir publicando `data-dist/` y
      `client/decompiled/`?

## Criterio de cierre

Tag `v1.0.0` con cliente y servidor adjuntos; la instancia pública responde con
la configuración segura; un jugador externo entra siguiendo solo la guía.
