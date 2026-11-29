# Upstreams a vigilar

*In English: [UPSTREAMS.md](UPSTREAMS.md)*

BOTW VR se construye sobre proyectos de otros. Esta página lista cada uno, la última versión revisada acá, cómo ver si
hay novedades y qué se trajo o se dejó afuera a propósito. Revisarla después de cada release de un upstream, y al
menos una vez por semana mientras publiquen seguido. Actualizar la línea "Última revisión" y las tablas cada vez.

| Upstream | Qué es para BOTW VR | Última revisión |
|---|---|---|
| [Savage Wind](https://github.com/Revivedx/SavageWindRecomp) | el recomp sobre el que está este fork (remoto git `upstream`) | **0.7.0-beta.1** (tag `v0.7.0-beta.1`, 9e6b1d6, 2026-11-28), revisado 2026-11-29, **todavía sin mergear** |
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

## Plan de merge de Beta 1 (propuesto, espera el OK)

Un merge de prueba de `v0.7.0-beta.1` sobre `main` (488913e) en un worktree descartable (2026-11-29) dio **34 archivos
en conflicto, unos 70 bloques**: `exec.c` 19 (dos grandes donde ambos lados agregaron código en el mismo lugar: el
estéreo sincrónico contra el spike de ray tracing, y las copias de texturas; casi todo "quedarse con ambos"),
`launcher.mm` 10, `menu.mm` 3, `game_options.mm` 3, más input, framepace, main, settings, device, linux, Makefile,
README y un bloque en cada uno de los 13 archivos de traducción.

**Recomendación: un merge real del upstream, no cherry-picks.** Beta 1 son dos semanas de cambios en el render, el
build del código del juego (PGO, `-O2`, el arreglo de los bucles que reconstruye el código del juego) y la UI; elegir
solo el rendimiento chocaría igual en los mismos archivos, y el próximo release volvería a chocar. Pasos:

1. Primero commitear (o guardar en una rama) el trabajo sin commitear del checkout: toca los mismos archivos.
2. En una rama `merge-beta1` en su propio worktree: `git merge v0.7.0-beta.1`, resolver; conservar todo bloque `SW_VR`.
3. Cambios VR en la misma rama: en VR, las Opciones del juego mantienen su pantalla (la página VR), F5 y la
   generación de frames apagados, los presets de ray tracing ocultos; la página Mods avisa los riesgos en VR.
4. Compilar (x86_64, Windows, Steam Frame aarch64), correr `tools/vr/regress.py`, jugar una ruta en el Quest 3,
   comparar tiempos de frame con docs/vr/PERFORMANCE.es.md.
5. Publicar como la próxima alpha y anotar acá qué se mergeó y qué se apagó.

Si no se aprueba el merge completo, el orden de cherry-picks sería: el chequeo de CPU del AppImage, 2a51d02
(rendimiento), la precompilación de shaders viejos, los arreglos de crashes, la lista de archivos en disco rígido, y
la memoria para texturas HD.

## BetterVR

Última revisión: 1.0.2 (07abe22, 2026-11-21). Lo portado y lo que falta está en
[BETTERVR-GAP.es.md](BETTERVR-GAP.es.md) y las filas BVR de [FEATURES.es.md](FEATURES.es.md); acá solo la versión.
Nada más nuevo que 1.0.2 al 2026-11-29.

## SWMM+

Última revisión: v1.0.1 (2026-11-28). Sin integrar: desde Beta 1 la Configuración de Savage Wind lo instala. Para
revisar cuando se mergee Beta 1: que encuentre la carpeta y el binario de BOTW VR, que los mods que despliega carguen
en VR, y qué mods rompen VR (cámara, HUD, modelo del jugador). Los bugs de mods van a sus issues; los de BOTW VR,
solo bugs de VR.
