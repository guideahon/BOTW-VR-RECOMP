# Upstreams a vigilar

*In English: [UPSTREAMS.md](UPSTREAMS.md)*

BOTW VR se construye sobre proyectos de otros. Esta página lista cada uno, la última versión revisada acá, cómo ver si
hay novedades y qué se trajo o se dejó afuera a propósito. Revisarla después de cada release de un upstream, y al
menos una vez por semana mientras publiquen seguido. Actualizar la línea "Última revisión" y las tablas cada vez.

| Upstream | Qué es para BOTW VR | Última revisión |
|---|---|---|
| [Savage Wind](https://github.com/Revivedx/SavageWindRecomp) | el recomp sobre el que está este fork (remoto git `upstream`) | **0.7.0-beta.1** (tag `v0.7.0-beta.1`, 9e6b1d6, 2026-11-28), revisado 2026-11-29, **mergeado** en la rama `merge-beta1` (2026-11-29) |
| [BetterVR](https://github.com/Crementif/BotW-BetterVR) | el mod VR de Cemu (Wii U); la referencia del comportamiento VR ([BETTERVR-GAP.es.md](BETTERVR-GAP.es.md)) | **1.0.2** (07abe22, 2026-11-21) |
| [SWMM+](https://github.com/Revivedx/SWMMPlus) | el gestor de mods de Savage Wind (BNP, ports Wii U a Switch y 1.6.0 a 1.9.0) | **v1.0.1** (0d55f84, 2026-11-28), sin integrar |

## Cómo revisar

```bash
# Savage Wind: tags nuevos y lo que tiene la rama test para el próximo release
git fetch upstream --tags
git tag -l 'v*' | sort -V | tail -3
git log --oneline --no-merges <último tag revisado>..upstream/test
gh release view -R Revivedx/SavageWindRecomp            # las notas; CHANGELOG.md tiene la lista completa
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

## BetterVR

Última revisión: 1.0.2 (07abe22, 2026-11-21). Lo portado y lo que falta está en
[BETTERVR-GAP.es.md](BETTERVR-GAP.es.md) y las filas BVR de [FEATURES.es.md](FEATURES.es.md); acá solo la versión.
Nada más nuevo que 1.0.2 al 2026-11-29.

## SWMM+

Última revisión: v1.0.1 (2026-11-28). Sin integrar: desde Beta 1 la Configuración de Savage Wind lo instala. Para
revisar cuando se mergee Beta 1: que encuentre la carpeta y el binario de BOTW VR, que los mods que despliega carguen
en VR, y qué mods rompen VR (cámara, HUD, modelo del jugador). Los bugs de mods van a sus issues; los de BOTW VR,
solo bugs de VR.
