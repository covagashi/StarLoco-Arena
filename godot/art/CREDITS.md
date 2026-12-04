# Where the art comes from (S34)

Every source under `godot/art/`, who made it and under what terms.
`tools/art/check.py` fails the build if a tracked folder or a font is
missing here. What the tools build (`out/` folders) is not in git: it is
regenerated with `python3 tools/art/build.py` (see AGENTS.md).

Licence of the client's art: like the rest of `godot/`, © Daviaan, all
rights reserved (see the repository README); the tools that make it are
third-party and keep their own licences, listed at the end.

## Sources in this repository

| Folder | What | Made by | Notes |
|---|---|---|---|
| `arena1/`, `arena2/`, `arena5/`, `arena6/`, `arena7/`, `arena8/`, `arena9/`, `arena10/`, `arena11/`, `arena12/` | Arena kits (arenas 3 and 4 reuse them): kiln models (`kit.kx.js`), loom textures (`*.tx.js`), the editor's piece list (`kit.json`) | Written for this project (S36), from the owner's notes on each piece | Shapes were modelled looking at the retail pieces they replace (`gfx` in `kit.json`), never copied from them. `arena1/glyphs.py` draws Baybayin glyphs with the Noto font below. `arena1/paint/` and `arena1/vex/` are S36 trials, not built. |
| `common/` | Shared kiln shapes the kits include | Written for this project | |
| `characters/` | `figures.json` (how each 3D figure is built), `joints/` (the bone fixes reviewed in S35b), `meshy_map.json` (which Meshy figure is which class), `fighter1.tx.js` (the S35 pilot's cloth) | Written for this project | The figures' meshes and textures come from the owner's Meshy files below. |
| `equipment/` | The fighters' equipment pieces (S35c): kiln models of the hats, weapons, capes, pets and dofus (`kit.kx.js` and its includes), and `pieces.json` (which card shows which piece) | Written for this project | Own designs; the retail card illustrations only gave the idea. |
| `layouts/` | Where each piece sits in arenas 1–12 | The owner in the map editor, from drafts of mine (S36) | |
| `shapes/` | Each arena's walkable cells (the fight grid) | Frozen in S43 from the retail map data the server already plays (cell numbers only, no art) | Leaves with the retail data (S40–S43). |
| `fonts/` | `NotoSansTagalog-Regular.ttf` | The Noto Project Authors | SIL Open Font License 1.1, `fonts/OFL.txt`. Used only to draw glyph textures. |
| `ui/` | `renders/`: renders of our own game (an arena in 3D, the coach and fighters) taken for the S45 mockup; `tools/make_ui_scene.py` bakes them into `assets/ui/scene/` for the screens | Made by this project from its own art (the Meshy figures and the arena kits above) | Re-render from the game when the figures or arenas change. |
| `../assets/ui/scene/` figures (S44) | `fighter_a`, `fighter_b`, `coach`, `story_a`, `story_b`, `tour`, `coach_ghost`: vex drawings in the splash's style, `tools/scene_vex/scene.vx.js` (+ `pad.py`, the 32 px layout pad); they replace the 3D renders `make_ui_scene.py` made | Drawn for this project (vex, a Fable agent) | Proprietary, as godot/ |
| `../assets/ui/fonts/` (interface, S45) | `LilitaOne-Regular.ttf` (titles), `Nunito-Variable.ttf` (text), `SairaCondensed-ExtraBold.ttf` (style B titles) | Juan Montoreano (Lilita One); The Nunito Project Authors; The Saira Project Authors | SIL Open Font License 1.1, `OFL-LilitaOne.txt`, `OFL-Nunito.txt` and `OFL-SairaCondensed.txt` beside them. From github.com/google/fonts. |
| `../src/web/splash.png` (loading splash, S44) | `tools/splash/splash.vx.js` | Drawn for this project (vex, a Fable agent) | Proprietary, as godot/ |
| `../assets/ui/fonts/` (symbols, S44) | `PippopSymbols.ttf`, `PippopSymbols2.ttf`: the arrows, triangles, check, cross and maths signs the other fonts lack, cut by `tools/fonts/make_symbols.py` | The Noto Project Authors (Noto Sans Math, Noto Sans Symbols 2) | SIL Open Font License 1.1, `OFL-Noto.txt` beside them. Renamed, as the OFL asks of a modified version. |
| `../assets/ui/spells/` | The spell icons (120 spells and the weapon slot), S38, in the owner's option B | Drawn in code by `tools/icons/spell_icons.py` (one pictogram per spell) | |
| `../assets/ui/equip/` | The fighter equipment icons (75 cards), S38 | Rendered from our own 3D pieces (`art/equipment`) by `tools/icons/equip_icons.tscn`, plated by `tools/icons/equip_icons.py` | `_raw/` keeps the bare renders |
| `../assets/ui/equip_coach/` | The coach equipment icons (196 cards), S38 | Loose pieces rendered like the fighter's; garments by `tools/icons/garment_icons.tscn` (worn on the coach, cut to the difference with the bare coach); marks are their emblem (`tools/art/mark_emblems.py`) on a skin patch; plated by `tools/icons/equip_icons.py --coach` | |
| `../assets/ui/achievements/` | The achievement medallions (5 categories × 5 grades, and the pending padlock), S38b, the owner's option B | Drawn in code by `tools/icons/badge_icons.py` | |
| `../assets/ui/tokens/` | The coins (tokens 1, 2, 3, 5 and the pesetas), S38b, option B | Drawn in code by `tools/icons/badge_icons.py` | |
| `../assets/ui/portraits/npc/` | The talk window's NPC portraits (Nilo, Aldebrán, Demon I, Demon III) and their idle loops (`*_idle.webp` + `.json`), S38b | Drawn in vex (`tools/portraits/*_fable.vx.js`, overlays `*_anim.vx.js`), animated in AniCraft by `tools/portraits/npc_anim.py` | |
| `../assets/audio/ui/` | The interface sounds (click, tab, open, close, toast, confirm, error, coins, card, back), S39 | Kenney's *Interface Sounds* and *RPG Audio* packs (kenney.nl), **CC0**; renamed by what they do | No credit required; listed anyway |
| `../assets/audio/spells/` | The spells' sounds, one per S37 effect shape × element (45), S39 | Synthesised by `tools/audio/spell_sfx.py` (ours: noise, sines and filters, seeded) | |
| `../assets/audio/fight/` | Combat sounds: footsteps, hits, deaths, tackles, weapon swings, jumps (with variations), S39 | Kenney's *Impact Sounds* and *RPG Audio* (kenney.nl), **CC0**; renamed | No credit required; listed anyway |
| `../assets/audio/music/lobby.ogg` | The lobby's music, S39 | **"Enchanted Festival" by Matthew Pablo** (http://www.matthewpablo.com), from OpenGameArt (https://opengameart.org/content/enchanted-festival), **CC-BY 3.0** (https://creativecommons.org/licenses/by/3.0/); his looped version, converted to Ogg Vorbis | **Attribution required**: the shipped game must credit him (a credits screen, before the public release) |
| `../assets/audio/music/fight.ogg` | The fights' music, S39 | "Battle Theme A" by cynicmusic (pixelsphere.org), from OpenGameArt (https://opengameart.org/content/battle-theme-a), **CC0**; converted to Ogg Vorbis | |
| `../assets/ui/portraits/` | The fight's portraits (24 fighters, 2 coaches, 9 summons), S38 | Rendered from our own 3D figures by `tools/portraits/portraits.tscn` | Re-render when a figure changes. |
| `../assets/ui/kit/`, `../assets/ui/ui_bg.png` | The interface pieces (buttons, fields, window, paper, ribbon, medallion, capsule) and the night backdrop | Written for this project: `tools/make_ui_kit.py` draws them | |
| `ao.json`, `blender.json`, `biomes.json` | Build settings | Written for this project | |

## Sources outside the repository

| What | Where | Made by | Notes |
|---|---|---|---|
| The 34 Meshy figures (24 fighters, 2 coaches, 8 summons): `characters/originals/<src>.glb` | In git since 2026-12-01 (`PIPPOP_MESHY` overrides the folder); first exported to the homelab `pippop-arena-assets` | The owner: reference images in Flow, meshes and textures generated with Meshy (S35b) | 5–40 MB each, plain git (no LFS). Made on the owner's paid Meshy Pro plan as private assets (owner, 2026-11-11): they belong to the owner and are cleared for commercial use. (Meshy's free-tier assets are public under CC BY 4.0; none of ours are.) |
| The two coaches' full Meshy originals (~676k triangles): `coach_7000_m_hd.glb`, `coach_7001_f_hd.glb` (the `hd_src` of `figures.json`) | In git: `characters/originals/hd/` (`PIPPOP_MESHY_HD` overrides it) | The owner, with Meshy (S47) | S53: the coaches' meshes are reduced from these and their colour baked from them; `originals/coach_*_hd.glb` is an 80k copy (`tools/blender/characters/predecimate.py`) that now only places the figure. Same terms as the row above. |
| Summon 8010 (the crystal) | none: `tools/blender/characters/crystal_8010.py` models it | Written for this project | |

## Tools (their licences, not the art's)

| Tool | Licence | Used for |
|---|---|---|
| kiln (uilianks/kiln) | MIT | Arena models, equipment pieces |
| loom (uilianks/loom) | MIT | Textures |
| Blender 5.2 | GPL (the program; what it outputs is ours) | Curved pieces, AO, rigging and animation |
| Meshy | Commercial service, owner's Pro plan (private assets) | Figure meshes |
| pymeshlab (MeshLab's Python build, in Blender's Python) | GPL-3.0 (the program; what it outputs is ours) | S53: the coaches' clean reduction (quadric collapse) |
| blender-clothing skill, `garment.py` (vendored in `tools/blender/clothing/`) | MIT | S55: the coach's clothes made from the full original (`hd_garment.py`) |

## Still retail (leaving)

What the client still reads from the converted retail files under
`godot/assets/` (git-ignored, never redistributed): sprites of anything
without a 3D figure, interface pieces, spell effects, sounds and music.
Each leaves with its sprint: effects S37, cards and icons S38, sound S39,
the rest S43.
