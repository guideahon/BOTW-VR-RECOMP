# Upstreams a vigilar

*In English: [UPSTREAMS.md](UPSTREAMS.md)*

BOTW VR se construye sobre proyectos de otros. Esta página lista cada uno, la última versión revisada acá, cómo ver si
hay novedades y qué se trajo o se dejó afuera a propósito. Revisarla después de cada release de un upstream, y al
menos una vez por semana mientras publiquen seguido. Actualizar la línea "Última revisión" y las tablas cada vez.

| Upstream | Qué es para BOTW VR | Última revisión |
|---|---|---|
| [Savage Wind](https://github.com/Revivedx/SavageWindRecomp) | el recomp sobre el que está este fork (remoto git `upstream`) | **0.7.0-beta.1** (tag `v0.7.0-beta.1`, 9e6b1d6, 2026-11-28), y **0.7.1** (tag `v0.7.1-beta.1`, 28ddccb, 2026-12-09), más `test` hasta **3bdeeaa** (2026-12-14), revisado 2026-12-14; **mergeado en `main` hasta 3bdeeaa el 2026-12-15** (rama `merge-sw-3bdeeaa`), y hasta **5ea9bbe** el mismo día (12 commits más, rama `try-upstream-test`); **0.7.2** (tag `v0.7.2-beta.1`, a1dbf05, 2026-12-21) y `test` hasta **a50cc99** (2026-12-23) revisados el 2026-12-23, sin mergear |
| [BetterVR](https://github.com/Crementif/BotW-BetterVR) | el mod VR de Cemu (Wii U); la referencia del comportamiento VR ([BETTERVR-GAP.es.md](BETTERVR-GAP.es.md)) | **1.0.3** (59f6193, 2026-12-19), revisado 2026-12-23 |
| [SWMM+](https://github.com/Revivedx/SWMMPlus) | el gestor de mods de Savage Wind (BNP, ports Wii U a Switch y 1.6.0 a 1.9.0) | **v1.4.1** (2026-12-23), revisado 2026-12-23, sin integrar |

## Cómo revisar

```bash
# Savage Wind: tags nuevos y lo que tiene la rama test para el próximo release
git fetch upstream --tags
git tag -l 'v*' | sort -V | tail -3
git log --oneline --no-merges <último tag revisado>..upstream/test
gh release view -R Revivedx/SavageWindRecomp            # las notas; CHANGELOG.md tiene la lista completa
git merge-tree --write-tree --name-only main upstream/test   # merge de prueba sin worktree: los archivos con conflictos
# BetterVR
gh release list -R Crementif/BotW-BetterVR -L 3
gh api 'repos/Crementif/BotW-BetterVR/commits?per_page=10' -q '.[]|.sha[0:7]+" "+(.commit.message|split("\n")[0])'
# SWMM+
gh release list -R Revivedx/SWMMPlus -L 3
```

Dónde está este fork respecto de Savage Wind: `git merge-base HEAD upstream/test`. El 2026-11-29 es **2ae4b39**
(`test`, 2026-11-21): pasado 0.6.0-alpha.6, así que parte de Beta 1 (requisitos más bajos, Vulkan 1.2, macOS, la
pestaña Mods, XeSS, el socket companion) ya está. Falta lo de los 10 commits de d8c7197 a 8d5ea67 (unas 40.000 líneas
en 277 archivos).

Las ideas de los anuncios (r/decomps, el Discord) también van acá, con la fecha del post.

## Savage Wind 0.7.0-beta.1 (2026-11-27), clasificación

Fuente: las notas del release, `CHANGELOG.md` en `v0.7.0-beta.1` y el diff 2ae4b39..v0.7.0-beta.1.
Clases: **A** vale la pena traerlo a VR, **B** irrelevante o dañino en VR, **C** a evaluar (en el visor, o cómo encaja
con el código VR). **Ya está** = ya está en este fork desde la base. La tabla detallada, ítem por ítem y con la nota
para VR de cada uno, está en [UPSTREAMS.md](UPSTREAMS.md); acá el resumen.

- **Rendimiento, memoria, tirones.** A: el PGO reentrenado y el código del juego en `-O2` (142 -> 182 fps en plano; en
  VR, que dibuja cada frame dos veces, el ahorro de CPU y copias cuenta doble; después reentrenar el PGO en una ruta
  VR), la máscara de CPU del hilo de render, precompilar shaders faltantes o viejos (menos tirones en el visor), la
  lista rápida de archivos en disco rígido (Windows), el freeze de las gallinas (los bucles ceden el núcleo; VR corre a
  72-120 Hz). Ya está: ~2,5 GB menos de memoria, 8 GB de RAM, Vulkan 1.2. C: el preset Potato (sus interruptores sirven;
  la resolución dinámica por ojo y CAS hay que verlos con el código de resolución de ojo), la estimación de VRAM (tiene
  que contar dos ojos), las cascadas de sombra con dithering (pueden titilar distinto en cada ojo), LOD alto fijo.
- **Mods y texturas HD.** A: la vista de conflictos y los mods de SWMM+ (la pestaña Mods ya está; SWMM+ tiene que
  encontrar la carpeta y el binario de BOTW VR), 6 GB de memoria para packs HD (apagado por defecto; con VR necesita
  16 GB+), el arreglo de partículas en NVIDIA. Agregar un aviso: los mods de cámara, HUD o modelo del jugador pueden
  romper VR.
- **Render e imagen.** A: texto más nítido desde los contornos, mapa y minimapa a la resolución de pantalla (en VR, la
  del panel), arreglos de filtrado de texturas y buffers, pistas de coleccionables en suelo claro, los interruptores de
  Video > Opciones avanzadas (destellos y rayos de luz suelen verse mal en un ojo), `haze_low`. Ya está: XeSS (los
  upscalers temporales siguen sin probar en estéreo). C: DLSS DLAA por ojo. B: generación de frames DLSS / FSR (los
  runtimes VR reproyectan por su cuenta; agrega latencia) y el ray tracing con sus presets (94 -> 38 fps en plano:
  mergear el código, apagado, y ocultar los presets en VR).
- **HUD, menús, ultrawide.** B: que las Opciones del juego abran el menú F1 (la página VR vive en la pantalla de
  Opciones del propio juego, runtime/vr/vr_options.c: en VR tiene que quedar la pantalla del juego, como
  `SAVAGEWIND_GAME_OPTIONS_SCREEN=1`, o mover la página VR al F1, que todavía no se dibuja en el visor), los arreglos
  ultrawide, HUD en los bordes, mira a 16:9, cinemáticas a 16:9 (en VR el HUD es un panel). A: HUD dinámico, ocultar
  cada elemento del HUD, tamaño del texto de diálogo 85-150 %, velocidad de texto que funciona, porcentaje del mapa,
  volumen de la música, duración del día. C: el nuevo aspecto de Configuración y F1 (choca con los cambios de BOTW VR
  en launcher.mm y menu.mm).
- **Controles.** C: segunda asignación por acción y botones que siguen las asignaciones (no tienen que comerse ni
  duplicar los controles de movimiento de vr_input.c), ZL/ZR y sprint como interruptor, cambiar A/B, agacharse o mirar
  con la mira mientras se cubre (VR tiene sus propios gestos). A: la consola en la tecla debajo de Esc, el lock-on con
  Guard reasignado. B: inclinar santuarios con el mouse (en VR es con el control), F5 a 30 fps (30 fps en un visor
  marea: desactivarlo en VR).
- **Juego, logros, asistencias.** A: los 85 logros con recompensas de amiibo (el aviso tiene que verse en el panel
  HUD), las asistencias de accesibilidad (velocidad de juego por debajo de 100 % puede servir de confort), los arreglos
  de crashes (Stasis, Sharo Lun, decodificador de video, actores viejos, DLC incompleto) y del planeo con bomba de
  viento a muchos fps, los trucos (caballo, rupias, búsqueda pinyin, `take`).
- **Plataformas y herramientas.** A, lo primero: el chequeo de CPU del AppImage lee CPUID por su cuenta (el rechazo
  "needs SSE4.2"; BOTW VR tiene el mismo código en runtime/gamelib.c). A: reconstruir la librería del juego dañada,
  reintentar compilaciones, cuelgues del upscaler, la CLI `savagewind <comando>` (que nombre el binario de BOTW VR),
  CPUs híbridas. C: F1 > Benchmark y las rutas de cámara libre (podrían manejar las mediciones VR). B: 60 fps en Steam
  Deck (plano; el build VR portátil es el del Steam Frame), macOS (sin OpenXR). Ya está: el socket companion.

## Beta 1 mergeado (2026-11-29, rama `merge-beta1`)

El dueño aprobó el plan el 2026-11-29. Hecho como se planeó: un merge real de `v0.7.0-beta.1`, sin cherry-picks.

- **Base:** el trabajo sin commitear de las otras sesiones, guardado tal cual en la rama `wip-sessions-2026-11-29`;
  `merge-beta1` sale de ahí, en su propio worktree (`botwvr-linux/merge-beta1`). Ni `main` ni el checkout compartido
  se tocaron.
- **36 archivos en conflicto.** Donde ambos lados agregaron, quedaron los dos. Upstream movió el estado de pasadas,
  draws y barreras de `exec.c` a structs (`ps`, `drw`, `barr`, `dmemo`): el código VR ahora los usa. Las copias de
  texturas pasaron a `exec_copy.c`, con las capas por ojo de multiview. La generación de frames ahora hace hasta 3
  (`gens[]`): el frame VR sin ventana mira `ngen`, y la copia sin HUD del ojo derecho es `fg_image(5)`.
- **La nueva Configuración y el menú F1** (estilo SWMM+, barra lateral): la página VR es una página de la barra en
  la pantalla de inicio (id 16: Logros tomó el 13); en juego sigue siendo Opciones > VR del juego. Nombre y versión
  de BOTW VR (en VR `ui_wordmark` dibuja `APP_NAME` en texto), Ayuda abre docs/vr/SETUP.md, "Mantener abierto al
  jugar" funciona con el nuevo botón Jugar, el aviso sin Vulkan se dibuja sobre el nuevo diseño. Los valores largos
  se achican y se cortan en vez de tapar la etiqueta.
- **Apagado en VR** (las clases B), cada uno con un interruptor para probar: las Opciones y Logros del juego abren su
  propia pantalla (`SAVAGEWIND_GAME_OPTIONS_SCREEN=0`: el F1); la generación de frames (`SAVAGEWIND_VR_FG=1`); el ray
  tracing y sus presets, no ofrecidos (`SAVAGEWIND_RT=1`; sus filas dicen "apagado en VR", en los 13 idiomas, en vez
  de "tu gráfica no soporta trazado de rayos"); el tope de 30 fps de F5: F5 no hace nada en el visor.
- **Agregado:** una fila "Mods en VR" en la página Mods (en los 13 idiomas), y el README pide desactivar los mods antes
  de reportar.
- **La estimación de VRAM del menú F1 cuenta el visor:** la escena al tamaño de las imágenes de ojo para dos ojos,
  las imágenes de los swapchains, sin generación de frames, y la distancia de dibujo y el SMAA del modo Rendimiento VR.
- `runtime/launch_flags_table.c` regenerado (ya estaba desactualizado en `main`).

Validación (2026-11-29, esta PC: RTX 3090, fake_xr):
- Build x86_64 (runtime y código del juego regenerado con el generador de Beta 1) y el AppImage x86_64; las fuentes C
  del runtime compilan para aarch64 (zig); el build de Windows solo lo hace el CI (windows.yml, vr-release.yml).
- Tests unitarios: 40 de 49 grupos pasan; los otros 9 fallan igual en el árbol de antes del merge (librerías, archivos
  del juego o headers de Windows que esta PC no tiene). `test_bind_capture` corregido para la tecla de consola de Beta 1.
- Suite de regresión, todos los modos: primero 24 de 25, **25 de 25** después de los dos arreglos de tests de abajo
  (fps del visor entonces Estéreo 132, Multiview 170, Mono 255); fps del visor Estéreo 126 (main 122), Multiview 169 (169),
  Mono 258 (246). `body-walk-stereo` falló 2 veces en 3 suites
  completas (una captura en 13,5 y 15,2 %, límite 12). No es una regresión: en 6 corridas alternadas de cada lado,
  main también falló (12,7 %); las peores capturas promedian ~9,6 % en main y ~10,2 % en el merge. Lo que difiere
  entre ojos es el pasto alto delante de Link, que se dobla a su alrededor medio paso aparte; su cuerpo coincide. El
  test ahora pide la mediana de las capturas caminando bajo 12 % y cada captura bajo 18 % (el bug que vigila, Link
  posado en cada ojo, da 19-34 % en todas: mediana 22 %, se sigue detectando), verifica que Link haya caminado y
  fija la hora al mediodía (dos corridas de 14 caminaron hacia la sombra de la tarde, 0,6 % en todo, y pasaron).
  Después pasaron 8 de 8, medianas 4-8,8 %; con Link posado en cada ojo falla, mediana 20,8 %.
  `stamina-wheel` falló una vez por pasto al sol contado como el verde de la rueda: ahora usa la caja mediana.
- Encontrado: las recompensas de logros de una partida completa (~17 cofres delante de Link) salían en cada corrida de
  test y bajaban Multiview de 167 a 122 fps del visor. Los arneses ahora ponen `SAVAGEWIND_NO_ACH_REWARDS=1` (nuevo,
  achievements_rewards.c). Un jugador las recibe una vez por partida: con la partida al 100 %, ~17 cofres delante de
  Link la primera vez que carga.

Queda para el dueño: una prueba en el Quest 3, y los builds de Windows y Steam Frame (CI).

Pendiente de la lista C: resolución dinámica de Potato por ojo, cascadas con
dithering en estéreo, DLAA por ojo, las segundas asignaciones con los controles de movimiento, que SWMM+ encuentre la
carpeta de BOTW VR.

## Savage Wind test mergeado (0.7.1 y los lotes 1-5 de 0.7.2, 2026-12-10, rama `merge-beta1`)

`upstream/test` en 1a7f10e (89 commits después de Beta 1) mergeado en `merge-beta1`, después de mergear en ella `main`
(2026.12.10.1 y lo posterior). 37 archivos con conflictos:
- **Versiones:** `SW_VERSION` de Savage Wind (con su sufijo nightly) junto a `APP_VERSION` de BOTW VR; la línea de
  producto del log nombra las dos.
- **Actualizaciones:** BOTW VR sigue con sus propios releases (`uc_pick_vr_release`, su clave): la fila de canal
  Estable / Nightly de Savage Wind no se dibuja en los builds de VR, y `nightly.yml` corre sólo en el repo de Savage
  Wind (su propio guard).
- **La página VR** del inicio pasó del id 16 al 40 (el 16 ahora es Save History).
- **Post images:** GTAO tomó 36-37; las de VR ahora son 38 (el HUD aparte), 39-46 (TAA del ojo derecho), 47 (el ojo con
  el HUD encima), 48-50 (Daltonismo).
- **Use old UI** (ajuste de Savage Wind) unido al de VR: la pantalla de Opciones del juego en el visor, como antes.
- **Las filas de ray tracing** siguen diciendo que está apagado en VR (las nuevas del inicio y del menú F1).
- **El present** recibe el id de frame de NVIDIA Reflex (`backend_present_frame`); las repeticiones por ojo de VR pasan 0.
- **Consultas de oclusión (encontrado acá):** Savage Wind 0.7.1 informa el sol como visto (1) con el destello apagado,
  porque 0 hacía que los enemigos no persiguieran (#1361). VR ocultaba el destello poniendo en cero todas las consultas,
  muy probablemente el reporte de "animales y enemigos congelados a unos metros" (2026-11-24): ahora sólo la del sol,
  informada como 1.
- Se conservó lo de ambos lados: el frame de depuración (`dframe`) y el `dumpframe` de upstream; los logs de fragment
  shaders; los recortes del HUD por `hud_out`; GTAO (`finer_ao`) en las pasadas de post junto a Snapdragon GSR; el
  reintento con Vulkan por software y la línea de log del driver de video.

## Savage Wind test después de Beta 1 (hasta 6a26579, 2026-11-30), clasificación

Fuente: `git log v0.7.0-beta.1..upstream/test` (9 commits, 2026-11-29/30; el tag rodante `nightly` es 6a26579, sin
tag de release nuevo). Beta 1 en sí está mergeada en la rama `merge-beta1` (3df2cd8, armada sobre el trabajo del
checkout de ese momento), no en `main` ni publicada. Un merge de prueba de `upstream/test` sobre `merge-beta1`
(worktree descartable en build/vr, 2026-11-30) dio **25 archivos con conflictos**: Makefile, README.md, main.c,
control_settings.c, launch_flags_table.c, device.c, game_options.mm, launcher.mm, menu.mm, los 13 `i18n/*.inc`,
tools/game_sites.py y tools/linux/appimage.sh, package.sh (estos dos por los nightly / canal de actualización).

| Ítem | Clase | Nota para VR |
|---|---|---|
| Las cascadas de sombra del sol vuelven a ser las del juego: el dither de Beta 1 dejaba una grilla de puntos (fd3665d, #1246 #1253 #1267 #1282) | **A** | resuelve la fila C de "cascadas con dither" de Beta 1: el dither ya no está |
| Crash de la pantalla de opciones vieja al bajar en Video > Avanzado (f82879c, #1299) | **A** | la página VR vive en la pantalla de Opciones del juego, que BOTW VR conserva; es esa pantalla |
| Intel: memoria global de shaders por dirección pasado el límite de storage buffer (a64ddaf, #1307) | **A** | arena, molinetes y agua de cascadas rotos con el driver de Intel en Windows |
| Los presets Savage ya no activan LOD alto fijo; actores de Savage al 1.15 de High (a64ddaf, e6c051f, #1311) | **A** | el pop-in de actores que causaba es peor en VR; resuelve la fila C de LOD alto fijo de Beta 1 (apagado) |
| El setup registra el pipeline en que murió el driver y lo saltea la próxima vez (6a26579) | **A** | verificar que cubra también los pipelines estéreo/multiview de VR en precompile.c |
| Nueva partida de Modo Maestro vuelve a andar (#1259); pistas de semillas Korok desde TitleBG.pack (#1248 #1292); LDC.64 molinetes Korok (#1245) | **A** | del juego, neutro para VR |
| Logros: apagados por defecto (settings v6), premios según IsGet, esperan 10 s y a que terminen cinemáticas/cargas (#1272 #1323 #1336) | **A** | baja el riesgo de los logros; nada específico de VR |
| Desalojo de glifos CJK (#1264), velocidad de texto Rápida/Instantánea (#1234), runas sin espera (#1225), nombres de lugares de Discord en runtime (#1328) | **A** | |
| El log dice quién cerró el juego y el paso de arranque antes de una ventana (#1271 #1281) | **A** | útil para fallas de arranque de VR (sin runtime OpenXR) |
| Los formularios de issues mandan los problemas solo-con-mods a SWMM+ | **A** | copiar la idea en los formularios de BOTW VR, con texto propio |
| CI: docker/setup-qemu-action v4 (#1310) | **A** | si el CI aarch64 (Steam Frame) de BOTW VR usa qemu-user-static, tiene la misma rotura en runners nuevos |
| Builds nightly y canal de actualización Estable / Nightly, `SAVAGEWIND_UPDATE_CHANNEL` (d6a33ae, daa08dd) | **B, dañino** | BOTW VR tiene sus releases (alpha-AAAA.MM.DD.N) y su actualizador: SW Update nunca debe ofrecer el nightly ni las claves de Savage Wind a un build de BOTW VR. Ocultar la fila del canal o apuntarla a los releases de BOTW VR; conflictos en appimage.sh, package.sh, launcher.mm |
| Debounce del stick derecho en menús (#1235), filas de la página Controles (#1221), movimiento del Steam Controller 2026 (#1273), movimiento de Steam Deck bajo Steam Input (#1289) | **C** | hle/input.c y hle/motion.c son donde los controles VR alimentan el estado del gamepad: verificar que el movimiento de un pad por Steam Input no pelee con los controles del visor y que el debounce no coma la entrada de menús en VR |
| Los nueve PRs de 6a26579 (parches del juego regenerados) | **C** | parches regenerados pueden mover los sitios que engancha BOTW VR (conflicto en tools/patches.py, game_sites.py): correr tools/vr/regress.py después del merge |
| Configuración: interruptor UI vieja, secciones plegables, botones de acción (#1252) | **C** | conflictos con los cambios de BOTW VR en la pantalla de inicio y la Configuración (filas VR, versión, banner del AppImage) |
| DLSS en Linux, HDR10 en Wayland, paquete NixOS (#1191) | **C** / **B** | DLSS en Linux: probar por ojo como DLAA; HDR10 en el escritorio es B (el visor tiene su swapchain); NixOS neutro |
| Ray tracing en AMD: rangos de push, sets de reflejos tardíos, huecos de arena, nombre del fallo (fd3665d, 92b2c7a, 25ea15f, 6a26579, f82879c) | **B** | el ray tracing está apagado en VR (3df2cd8); viene con el merge para el modo plano |
| Fondo duplicado de la rueda de runas en ventanas más anchas que 16:9 (#1305) | **B** | solo ultrawide plano |
| macOS en RecompLauncher (#1265) | **B** | no hay OpenXR en macOS |

**Recomendación (espera el OK):** son arreglos sobre Beta 1 que `merge-beta1` todavía no tiene, y algunos (crash de
opciones, memoria en Intel, puntos en sombras, pop-in de LOD) importan en VR. Mergear `upstream/test` (o el próximo
tag, si Savage Wind saca una Beta 2 pronto) en `merge-beta1` antes de que esa rama pase a `main`, para que el primer
release de BOTW VR sobre Beta 1 no salga con bugs conocidos de Beta 1; en la misma rama, mantener el canal de
actualización lejos del nightly de Savage Wind. Después, los pasos del plan de Beta 1 (builds en las tres
plataformas, regress.py, una ruta en el Quest 3).

## Savage Wind test después del merge del 2026-12-10 (hasta 3bdeeaa, 2026-12-14), clasificación

Fuente: `git log 1a7f10e..upstream/test` (34 commits, 2026-12-10/14, 201 archivos, unas +39.000 líneas), revisado
2026-12-14. Savage Wind sacó **0.7.1 (`v0.7.1-beta.1`, 2026-12-09)** en su `main`; sus cambios ya están en
`merge-beta1` por `test` (1a7f10e), salvo dos commits de FAQ de `main`. Ningún tag nuevo después; el `nightly` rodante
es 0.7.1-beta.1-nightly.202612141149 (el tag `nightly` local quedó viejo: `git fetch` se niega a moverlo, inofensivo).
Un merge de prueba de `upstream/test` sobre `merge-beta1` (worktree descartable en build/vr, ya borrado) da **24
archivos con conflictos**: README.md, docs/third-party.md, las dos plantillas de issues, runtime/main.c, settings.c,
fnprof.c, launch_flags_table.c, nvn/output_scale.c, nvn/vulkan/exec.c y los 14 `i18n/*.inc`.

| Ítem | Clase | Nota para VR |
|---|---|---|
| Caídas de fps al abrir diálogos o eventos: la CPU ya no espera las lecturas de exposición (29442f9, #1595) | **A, primero** | una caída al abrir un diálogo o girar la cámara es lo peor en el casco; verificar que las pasadas de cada ojo no lean la exposición por su cuenta |
| Discos rígidos: sin cortes mientras lee un archivo, código leído por adelantado al iniciar (29442f9, #1580) | **A** | tirones en VR |
| Intel: la caché de pipelines no se copia mientras se crea uno, el setup reintenta (358de91, #1502); huellas ya no negras (f321846) | **A** | |
| Santuarios con pack HD ya no cargan para siempre (3bdeeaa, SWMMPlus #16); la entrada de pack que deja un mod ya no cuelga el inicio (d33d94c, SWMMPlus #20) | **A** | |
| Setup: lista archivos dañados y ajenos (29442f9), toma el juego de un archivo NUP (238b029), Lugar para los archivos del juego en otro disco con enlaces en extracted/ (81022c3, e61fad0) | **A** | la carpeta del juego sale ahora de `rt_game_dir`: toda ruta VR que arme "extracted" por su cuenta tiene que usarla (buscar en runtime/vr, tools/vr y los scripts del AppImage); verificar que SWMM+ siga encontrando la instalación de BOTW VR por los enlaces |
| Gameplay > Saltar la animación de viaje rápido (9843a3c, #1263) | **A** | mejora de comodidad en VR (sin fundido largo en el casco); revisar la vista de carga VR |
| Sin regeneración en Modo Maestro, intensidad del Bloom 0-200 %, emblema de Modo Maestro con su opción de HUD, arreglos del reemplazo rápido, opciones del juego puestas en F1 sobreviven a una carga (#1652) | **A** | Bloom: menos bloom puede verse mejor por ojo; el resto es del juego |
| Avisos de logros sin overlay abierto (d8b4cff) | **A** | el aviso tiene que llegar al panel HUD de VR |
| Pirámides de FSR 3 en float de 32 bits (d3d8dbf), FSR conserva su contexto con escena más chica (092208e) | **A** | los upscalers en VR siguen siendo C por ojo; arreglos inofensivos |
| Windows: mandos sin DirectInput (04550f4) | **A** | |
| Los formularios de issues mandan las mejoras a Discussions (ca8e8e6) | **A** (idea) | choca con nuestras plantillas: quedarse con las de BOTW VR y copiar la idea con nuestras palabras |
| Semilla de pipelines con registros para MoltenVK y Mali (9492b3e) | **A** | verificar que las variantes stereo/multiview se siembren igual |
| **Mundo espejado** (57e2900, #1459): la escena terminada se da vuelta después de TAA/upscalers/FG, sticks, movimiento y sonido estéreo invertidos | **B, dañino** | dar vuelta la imagen de cada ojo invierte el paralaje (el mundo queda al revés en profundidad) y pelea con la pose de la cabeza y los controles VR. No se debe ofrecer en VR (ocultar la fila y forzar apagado, como el ray tracing) |
| Radio Tilink Beats (f81fc13, experimental, sesión multimedia de Windows) | **B** | apagada por defecto; neutral para VR, no vale la pena probarla |
| Presets de ventana 32:9, cámara del mundo para TAA/FSR3/DLSS/XeSS en 32:9 (3bdeeaa, #1244), parpadeo en 16:10/4:3, globos de diálogo en ventanas anchas, tiendas con HUD en los bordes, perfil HDR del monitor en Windows, llamadas al driver en Steam Deck | **B** | formas de ventana plana; verificar que el cambio de cámara del TAA no toque el TAA por ojo de VR (imágenes post 39-46 del ojo derecho) |
| Texto más nítido: capturas de texto de los layouts a la resolución de la ventana (eedd053, 358de91) | **C** | en VR la escala tiene que seguir el tamaño del panel HUD, no la altura de la ventana plana (escala de RS_MAP) |
| Mods con código: módulos `exefs/subsdk*` traducidos y enganchados al juego (d33d94c), `SAVAGEWIND_NO_CODE_MODS` | **C** | un mod de código puede engancharse en los mismos sitios que el código VR; pensar en forzarlo apagado en VR o un aviso en la página de Mods; la suite de regresión debería correr con él apagado |
| Distancia de dibujado: lugar para cada objeto colocado, Savage a 1,5x (3bdeeaa, #1556) | **C** | cuesta CPU/GPU doble en Stereo; medir con regress.py, el modo Rendimiento VR puede necesitar su propio factor |
| Página simple de botones (9843a3c), marcas en la página de Controles, deriva de inclinación al apuntar con movimiento (d62450f), los sticks ya no le quitan el aparato del santuario al giroscopio (358de91) | **C** | otra vez hle/input.c y hle/motion.c: no deben reasignar ni pelear con los controles VR |
| División de exec.c: descriptor sets a exec_desc.c (09f6e40), memoria del guest a exec_memory.c (a1c9dc7) | **C** | refactors debajo del código de render VR: el conflicto en exec.c; correr regress.py en todos los modos |
| Vida de las imágenes del ray tracing (29442f9, #1686) | **B** | RT está apagado en VR; traerlo para el modo plano |

**Hecho el 2026-12-15, más tarde:** `upstream/test` hasta 5ea9bbe (12 commits más: cuelgues en AMD, Intel y viaje
rápido, precompilación de shaders sin tirones, optimizaciones de Steam Deck - hilo de render, despachador, generador de
código -, parches de código .pchtxt/.ips, búsqueda en ajustes, Equip Set) mergeado, 9 conflictos: nuestros flags de VR
junto a `-DSW_RUNTIME`, el hook de fnprof junto a las llamadas de cola del despachador, la creación de instancia y
dispositivo de VR con la tasa de sombreado forzada de RADV descartada y `scalar_block`, el renderizado foveado junto a
los borrados de cascada, las claves de programa multiview junto a `lean`, Snapdragon GSR junto al afilado único de FSR 1,
el bucle del launcher en vivo con la medición de precompilación, la página VR junto a Búsqueda (sus filas se pueden
buscar en la pantalla de inicio). El código del juego se regeneró (clang se cayó con -j32 en tres archivos generados:
memoria; con -j12 compilaron).

**Hecho el 2026-12-15 (con el OK del dueño):** `upstream/test` hasta 3bdeeaa mergeado (rama `merge-sw-3bdeeaa`, en
`main`). Los 25 archivos con conflictos: las plantillas de issues y el README de BOTW VR se mantienen; settings y las 14
traducciones toman los dos lados; las sondas VR de fnprof pasan a las nuevas banderas de perfil/hooks; main.c toma
`rt_game_dir`; el foveado de device.c con la nueva compuerta de pipelines; exec.c: `cbuf_info` se movió a exec_desc.c y
los buffers de constantes de los ojos son ahora un hook que consulta primero (`vk_exec_cbuf_vr`); las imágenes del Mundo
espejado pasan de 38-44 a 51-57 (VR usa 38-50) y las de generación de cuadros a 6/7. En VR: **Mundo espejado apagado y
su fila oculta** (`rt_mirror()` falso en VR; todo lector del ajuste lo consulta; `test_vr_mirror_off.py`, en la suite:
sin el bloqueo los dos ojos salían espejados); el juego en vivo de Configuración pasa `rt_game_dir`; un mod de código
cargado en VR deja una nota en el log (siguen permitidos) y la suite corre con `SAVAGEWIND_NO_CODE_MODS=1`. Las
capturas de texto nítido van al tamaño de la ventana, que en VR es el del ojo (1374x1440): lo verifica `menu-text`. El
build plano vuelve a enlazar (una llamada de VR sin su `#ifdef`, desde el 2026-12-11). Tests unitarios: los mismos 47 de
58 targets del Makefile pasan antes y después (los otros 11 tampoco enlazan en `main`).

## Savage Wind 0.7.2 y test después del merge del 2026-12-15 (hasta a50cc99, 2026-12-23), clasificación

Fuente: `git log 5ea9bbe..upstream/test` (25 commits, 2026-12-15/23, 340 archivos, unas +49.600 / -4.000 líneas), las
notas de **0.7.2 (`v0.7.2-beta.1`, a1dbf05 en el `main` de upstream, 2026-12-21)** y su CHANGELOG.md, revisado el
2026-12-23. Casi toda la lista de 0.7.2 (Mundo espejado, Tilink Beats, búsqueda de opciones, mods de código, historial
de partidas, Reflex, distancia de dibujado...) ya estaba en `main` por los merges del 2026-12-15 y está clasificada
arriba. Esta tabla cubre solo lo posterior a 5ea9bbe: los últimos lotes de 0.7.2 (hasta c03c909) y dos commits grandes
para 0.7.3 (6c34eec, a50cc99, 2026-12-23). Un merge de prueba (`git merge-tree main upstream/test`, sin worktree) da
**30 archivos con conflictos**: README.md, docs/third-party.md, la plantilla de bug, Makefile, runtime/main.c,
settings.h, control_settings.c, hle/input.c, pc_cursor.c, services/fs.c, launch_flags_table.c, nvn/glyphs.c,
nvn/vulkan/device.c, nvn/vulkan/exec.c, ui/launcher.mm, tools/gen_collectibles.py, tools/patches.py y los 13
`i18n/*.inc`. El `nightly` rodante es 0.7.2-beta.1-nightly.202612231220 (el tag local `nightly` sigue viejo, sin
importancia).

| Ítem | Clase | Nota para VR |
|---|---|---|
| Vuelven los fps perdidos desde 0.7.2 con DLSS, FSR 3, XeSS y TAA (6c34eec, #1859) | **A, primero** | si la pérdida entró antes de 5ea9bbe ya está en `main`, y el TAA por ojo de VR la paga dos veces: comparar los fps del visor de regress.py antes y después |
| La memoria del juego compartida con la GPU antes de que el juego escriba ahí (f2ae7b4, #1644): en Windows la importación perdía escrituras de ese momento | **A, primero** | una corrupción aleatoria en Windows, la plataforma VR principal |
| Compilación del código del juego en Apple Silicon y **Linux ARM** (a50cc99, #1867, #1878); en Steam Deck de 26 a 15 min (d4b1a22, #1771); "Leyendo el código del juego" más rápido; la compilación deja más PC a otros programas | **A, primero para ARM** | la build de Steam Frame es Linux aarch64: verificar el arreglo con nuestra build zig/aarch64 |
| Crashes: Linux al iniciar (a50cc99, #1865), Magnesis (#1829), Intel HD/UHD y preparación de shaders en AMD (cbe2bba, d4b1a22), pérdida del dispositivo con XeSS/FSR (#1749, #1763), hilos que no arrancan (a4500b8), salir con DLSS en Linux y por la capa fossilize de Steam (70af4ba, 007696b, #1808) | **A** | el crash al iniciar en Linux y la salida limpia importan para el AppImage y Steam Frame |
| PCs con 8 GB de RAM, cargas largas a fps altos (#1812), un procesador lógico por núcleo en Windows (#1803), cachés de shaders leídas de una pasada desde disco rígido | **A** | VR siempre corre a 72-120 fps: el arreglo de cargas a fps altos aplica |
| Reflejos en el agua de luces finas, puntos del enfoque, escala de render sobre 100 % promediada por píxel (#1765, #1720); vectores de movimiento: árboles quietos con el suyo (#1785), movimiento de árboles lejanos (a50cc99) | **A** | el parpadeo y el pop-in se notan más en cada ojo; los vectores también alimentan el TAA por ojo de VR |
| Apuntado por movimiento a cualquier fps (#1856), giroscopio del DualSense con Bluetooth que se traba (f85d3e2), inclinaciones chicas del stick derecho apuntan otra vez (#1772) | **C** | hle/motion.c e input.c: no deben tocar el camino de los controles VR; correr `test_gyro` y los tests de entrada VR |
| **Botones movidos a disposición Xbox** y sus arreglos (a50cc99, #1874 #1829 #1868), botones frontales (#1835), Back + Start (#1831), botón de durabilidad (#1838), gatillos adaptativos, hápticos del DualSense (#1676) | **C, riesgo** | otra vez bindings.c e input.c (conflicto): los controles de movimiento VR escriben el estado del gamepad; una disposición movida no debe cambiar los botones de los gestos VR (A/B, X/Y). Si lo hace, forzar la disposición Nintendo en VR, como Mundo espejado |
| **Jugar directo desde un archivo NUP** (6c34eec, #424 #1165 #1557); archivos extraídos a NUP y vuelta en la Configuración (a50cc99); SWMM+ 1.4.0 lo sigue | **C, riesgo** | services/fs.c choca con VR; cualquier ruta de runtime/vr, tools/vr o los scripts del AppImage que lea `extracted/` por su cuenta se rompe con un juego NUP: tiene que pasar por la capa de archivos del juego (`rt_game_dir`). Probar con la partida 100 % |
| Niebla volumétrica, Debanding (6c34eec) | **C** | niebla: costo por ojo, y si es en espacio de pantalla (puede diferir entre ojos); el debanding probablemente ayuda en las escenas oscuras del visor |
| 40 fps, tamaño de ventana propio, catorce filtros de pantalla en lugar de Pantalla CRT (6c34eec, a50cc99) | **B** | 40 fps en un visor marea (ocultarlo en VR, como el límite de F5); el tamaño de ventana y los filtros son para la ventana plana y no deben llegar a los ojos |
| Contornos en enemigos y objetos (#1379), hasta 200 balizas de luz (#1729), mapa interactivo (#1308), imágenes propias del compendio (#638), santuarios con cualquier objetivo del sensor (#1669), enemigos que persiguen más lejos (#1374), Aspecto de armadura, **Saltar cinemáticas**, accesibilidad, trucos, pistas de mapa, logros, volúmenes de Voz y Efectos | **A** | del lado del juego, todo apagado por defecto; los contornos son una pasada de post: verificar que los dos ojos coincidan. Saltar cinemáticas es una mejora de confort en VR |
| Arreglo de las sombras de contacto del sol (#1840), efecto de teletransporte (#1850), Montaña de la Muerte (#1852), cadenas de Dako Tah a 75-110 fps (#1864) | **A** | las sombras de contacto son en espacio de pantalla: mirarlas por ojo |
| Ritmo de la generación de cuadros y la caja de Link en los vectores (f85d3e2, `SAVAGEWIND_VK_FG_GATE`) | **B** | la generación de cuadros está apagada en VR; solo un conflicto en exec.c |
| Pantallas más altas que 16:9 (#1839), cambios de ventana (#1849), tirones en Steam Deck | **B** | solo ventana plana |
| Estación de radio Mi música (#1842), logros informados a RecompLauncher | **B** | neutro para VR, apagado por defecto |
| Una línea `[perf]` en el log cada 10 s: cargas, relojes, temperaturas, memoria, desglose del tiempo de cuadro (ddda5d0, 70af4ba) | **A** | útil en los logs de jugadores VR |
| Algunas ideas de TotK Recomp (MIT), escritas de nuevo | nota | conflicto en docs/third-party.md: conservar las dos listas |

**Mergeado el 2026-12-24** hasta **8ddd0b7** (`upstream/test` de ese día: además "Broken shapes in the sky on AMD
Linux, arrows at high frame rates, faster champion recharge and quick menus"), rama `merge-sw-8ddd0b7`. Los 30
conflictos conservaron ambos lados; lo que conviene saber:
- Imágenes de post-proceso: las nuevas 45-60 de Savage Wind (cubo del entorno, debanding, niebla volumétrica, filtros
  de pantalla, contornos) pasaron a 58-73, después de las 38-57 de VR (`POST_IMAGES` 74, runtime/nvn/vulkan/exec.c).
- La copia sin HUD ahora es un dibujo (el arreglo de redondeo sRGB de Savage Wind) para una imagen de una capa; la
  imagen de dos capas de Multiview se sigue copiando con blit, igual en los dos ojos.
- `vkCreateDevice` sigue siendo el `vr_vk_create_device` de VR (un segundo `vkCreateDevice` común que dejó la fusión
  hacía que el runtime rechazara la sesión: lo detectó `launcher-first`), con el hook de salida de Savage Wind después.
- El proceso del juego de la configuración en vivo arranca con prioridad normal (el nuevo argumento `background` de
  `plat_spawn` en false).
- Tests unitarios: pasan los 77. regress.py `--quick`: 37 de 40 en la primera corrida; `colour-in-headset` y
  `eyes-stereo` pasaron al repetir (el mundo cambió entre capturas, una captura perdida); `improvised-weapons` (la
  antorcha) falló en ambas, por culpa de la prueba: el grip de cada ronda de 40 s saca el arma o la guarda, y la
  duración del arranque elegía qué ronda se medía (la antorcha daba -1, guardada). test_vr_swing_hits.py ahora mide una
  ronda que deja el arma en la mano; pasa con la versión fusionada y con el `main` anterior.

**Mergeado el 2026-12-27** hasta **bcb17bc** (0.7.3), rama `merge-sw-073`: ver [DEVLOG.es.md](DEVLOG.es.md).

**Mergeado el 2026-12-25** hasta **b418bd1** (FSR 4, menús rápidos con el mouse, líneas finas en TAA), misma rama. Un
conflicto, la tabla generada de opciones de arranque. La imagen de su TAA liviano con las últimas 8 lumas: una por ojo (74 la
del derecho, `POST_IMAGES` 75). Pruebas unitarias 77 de 77; la suite entera 63 de 66 (2026-12-25), con las tres fallas ya corregidas (una era una falla real, el suelo en Multiview: DEVLOG).

## BetterVR

Última revisión: 1.0.2 (07abe22, 2026-11-21). Lo portado y lo que falta está en
[BETTERVR-GAP.es.md](BETTERVR-GAP.es.md) y las filas BVR de [FEATURES.es.md](FEATURES.es.md); acá solo la versión.
Nada más nuevo que 1.0.2 al 2026-11-30 ni al 2026-12-14 (último commit sigue siendo 07abe22); sin filas candidatas para BETTERVR-GAP.es.md.

Revisado el 2026-12-23: **1.0.3** (59f6193, publicado el 2026-12-19, "Fog, flurry rushes and fire"). Filas candidatas
para BETTERVR-GAP.es.md (todavía sin agregar: cada una pide mirar FEATURES.es.md y el visor primero, porque varias
pueden no pasar en la build nativa):
- **Las partículas y la niebla lejana miran a la posición del jugador en el mundo**, no a la rotación de la cabeza
  (cada partícula con un shader nuevo). Acá: las llamas de un fuego quedan verticales con la cabeza inclinada 45 grados (fake_xr,
  2026-12-26); la niebla lejana no cambia con la cabeza ladeada 45 grados (al amanecer, en cuatro lugares); al girarla tampoco (los dos ojos de un cuadro girados 20 grados entre sí, 2026-12-27, caso `canted-stereo`).
- ~~**El cel-shading difiere entre ojos** porque la exposición se mide por ojo~~: no en Multiview, el modo por defecto (un
  cuadro del juego por par, cada textura de exposición leída una vez para los dos ojos, `SAVAGEWIND_LOG_EXPOSURE=1`,
  2026-12-25). En Stereo la luz de los ojos difiere como mucho 0,4% en escenas quietas a las 6 y las 12 h (caso
  `canted-stereo`, 2026-12-27); sin medir mientras la luz cambia.
- ~~Crash en Magnesis o Stasis cuando desaparece el objeto apuntado~~: el arreglo de Savage Wind (#1829) está desde b418bd1; con
  una caja de hierro que desaparece agarrada o apuntada con Magnesis, o paralizada con Stasis, el juego sigue (2026-12-27, casos
  `rune-gone-*`).
- ~~El mundo que se mueve con la cabeza dentro de una Bestia Divina~~: hecho 2026-12-26, propio: las cámaras del paisaje de afuera se dejan como están y el ojo queda quieto al girar la cabeza (caso `world-still`).
- ~~**Ráfaga de golpes al blandir la espada** (un gesto)~~: hecho el 2026-12-25, implementación propia (A11).
- Cascadas de sombras mezcladas, para que la línea entre ellas no se mueva al inclinar la cabeza.
- ~~La guía 3D (X) muestra los objetos en mano y un espacio de equipo mantenido~~ (2026-12-27: el dibujo del objeto, con la mano en su lugar; X sigue siendo el mapa); ~~nueva mira del arco~~ (acá hay arco propio o un solo punto, sin cruz del juego) y un **contador de
  flechas 3D** junto a la mano del arco.
- La selección rápida de armas/runas muestra el mundo 3D (con el tiempo congelado) y el HUD no se mueve al mirar
  alrededor.
- Guardar el arco al hombro devuelve espada y escudo; el parry un poco más permisivo en primera persona.
- La mira y la runa Cámara abren donde mirás, y desde ellas abren el inventario y el mapa.
- ~~Caballo: la cámara vuelve a girar sentado en primera persona~~ (acá gira, parado y andando, caso `ride-swim`); escalada: ~~el cuerpo de Link más abajo y atrás~~ (no hace falta: al frente, arriba y a lo largo de la pared no se ve, 2026-12-27).
- ~~Los menús de tienda ya no congelan el mundo~~ (los nuestros van en la pantalla virtual, caso `shop`); ~~videos y subtítulos
  ya no se cortan~~ (acá se ven enteros: un recuerdo coincide con su archivo de borde a borde, 2026-12-27, caso `memory`); ~~opción de suavizado para grabar~~
  (O27, 2026-12-27).
No es para VR: el mod multijugador y MK8DX VR anunciados en las mismas notas.

## SWMM+

Última revisión: v1.0.3 (2026-11-29). v1.0.2: vuelven a instalarse mods de archivos sueltos del juego, abren paquetes
de más de 4 GiB, Archivo > Instalar carpeta de mod… (Steam Deck), `swmm maphd` (mapa del mundo más nítido hecho con
los archivos del propio jugador, por línea de comandos). v1.0.3: abren paquetes de ~20 GB en Windows (packs de texturas
HD), el navegador de mods lista fuentes de descarga alternativas, Archivo > Instalar desde enlace…. Todo del lado de
SWMM+: nada que cambiar en BOTW VR (**C** hasta integrarlo; `maphd` puede ayudar al mapa en el panel VR). Sin integrar: desde Beta 1 la Configuración de Savage Wind lo instala. Para
revisar cuando se mergee Beta 1: que encuentre la carpeta y el binario de BOTW VR, que los mods que despliega carguen
en VR, y qué mods rompen VR (cámara, HUD, modelo del jugador). Los bugs de mods van a sus issues; los de BOTW VR,
solo bugs de VR.

Revisado el 2026-12-14 hasta **v1.2.0** (2026-12-13):

| Versión | Qué | Clase | Nota para VR |
|---|---|---|---|
| v1.0.4 | conserva los íconos de botones de Savage Wind sobre los de un mod; se actualiza solo | **C** | los íconos también se dibujan en el panel HUD de VR |
| v1.0.5 | página de LUTs; **carpeta de datos del juego en Ajustes** (encuentra el `.AppImage.home` de un AppImage portable); aviso de mods con parches de código | **A** (carpeta) | ese ajuste es cómo SWMM+ puede encontrar los datos de BOTW VR: probarlo con el AppImage de BOTW VR (su propio nombre de home) |
| v1.1.0 | conversor Wii U de SWMM 0.2.6 (modelos, animaciones, sonidos, Havok, efectos...); carpetas de LUTs, LUTs propios; números de orden de carga compartidos con la Configuración | **C** | modelos y física convertidos es donde el cuerpo y las manos en VR pueden romperse: va en la nota "Mods en VR" |
| v1.1.1 | sin restos en temp, conversión de texturas más rápida, `swmm controllers` (mods de UI de botones), vista de choques, modpacks, **ayudante de crashes** (lee el log del juego), copias de partidas, página de compatibilidad | **C** | el ayudante lee el nombre y la ruta del log de Savage Wind: verificarlo con el de BOTW VR |
| v1.1.2 | tablas de enlaces de efectos y sonidos de mods 1.6.0 llevadas a 1.9.0 (crash de Navi, #17) | **A** | menos crashes al iniciar con mods; nada que cambiar acá |
| v1.1.3 | desinstalar ya no cierra SWMM+ | **B** | solo SWMM+ |
| v1.1.4 | **mods con código** (`exefs/subsdk9`, necesita los mods de código de Savage Wind, d33d94c); arreglo del crash por la entrada de la tabla de tamaños (#20) | **C** | ver la fila de mods con código arriba: un mod de código en VR no está probado y puede engancharse en los sitios del código VR |
| v1.2.0 | Editor de personaje: héroe propio, siete razas, modelos de pelo propios, como mod | **C** | cambia el modelo del jugador: en VR hay que revisar cuerpo, manos y lo que se oculta en primera persona (cabeza, pelo); listarlo entre los mods que pueden romper VR |

Revisado el 2026-12-23 hasta **v1.4.1** (2026-12-23):

| Versión | Qué | Clase | Nota para VR |
|---|---|---|---|
| v1.3.0 | los mods con parches de código `.pchtxt` / `.ips` se instalan con ellos (necesita el nightly 0.7.1 de Savage Wind del 2026-12-15 o más nuevo); página de compatibilidad, filtro Switch / Wii U; hueco del cuello del personaje propio | **C** | los parches cambian el código del juego como los mods de código: misma nota (sin probar en VR, pueden caer en los sitios de los hooks VR) |
| v1.3.1 | los mods quitados ya no dejan sus tamaños de memoria (#26) | **A** | ~300 MB de vuelta; VR necesita la memoria |
| v1.3.2 | el personaje propio usa la ropa de otros mods; el pelo largo en una pieza | **C** | modelo del jugador: lo que se oculta en primera persona (cabeza, pelo) en VR |
| v1.3.3 | el mismo merge sea cual sea el orden (#30); efectos Wii U copiados con otro nombre (#29); errores al cambiar de perfil (#26) | **B** | solo SWMM+ |
| v1.4.0 | **lee el juego desde un archivo NUP** como Savage Wind después de 0.7.2 | **C** | solo importa cuando BOTW VR tome el código NUP (ver la fila de arriba) |
| v1.4.1 | los objetos de un mod reciben al menos el tamaño de memoria del juego (#33) | **A** | menos crashes en la pantalla de carga con mods; nada que cambiar acá |
