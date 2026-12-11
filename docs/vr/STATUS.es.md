# BOTW VR: estado

*In English: [STATUS.md](STATUS.md)*

Resumen corto de lo hecho y lo que falta, al **2026-12-10** (código hasta `main` 1a9c9ed, 2026-12-10; último release
[alpha 2026.12.10.2](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.10.2), sobre Savage Wind 0.7.1 / 0.7.2). Cada feature con sus
tres controles (implementada, validada por IA, validada en el visor): [FEATURES.es.md](FEATURES.es.md). Lo hecho día a
día: [DEVLOG.es.md](DEVLOG.es.md). Los upstreams y lo pendiente de ellos: [UPSTREAMS.es.md](UPSTREAMS.es.md).

**Números:** 203 features; 183 implementadas, 160 validadas por los tests automáticos (fake_xr, el simulador de
manos), 4 validadas en el visor, 1 fallando en el visor (O18, Multiview). La suite de regresión
(`tools/vr/regress.py`, [TESTING.es.md](TESTING.es.md)) tiene 27 casos, todos pasando para 2026.12.10.2 (2026-12-10, todos los modos).

## Dónde está el código

| Dónde | Qué tiene | Publicado |
|---|---|---|
| tag `vr-2026.12.10.2` = `main` (1a9c9ed, 2026-12-10) | Savage Wind 0.7.1 / 0.7.2 debajo, el arreglo de oclusión (animales congelados, probablemente), daltonismo en el visor, AppImages firmados y actualizaciones instaladas en el lugar, turco | sí: Windows, x86_64 (firmado), Steam Frame aarch64 (firmado) |
| tag `vr-2026.12.10.1` | 28.4 + el equipo al correr, sin disco en la boca, consejos de carga de VR, rueda de stamina al lado de los Elegidos, el arreglo de Actualizar (issue #2) | sí |
| `merge-beta1` | la rama por la que pasaron los merges de Savage Wind; ahora igual a `main` | - |

## Hecho del 2026-11-25 al 2026-11-30

| ID | Qué | Cómo se comprobó |
|---|---|---|
| O24 | Opciones > VR > Rendimiento (encendido por defecto): distancia Potato y SMAA sólo en el visor, +25-31% fps | fake_xr, todos los modos de renderizado |
| O25 | Versión propia de BOTW VR, alpha-AAAA.MM.DD.N, en la pantalla de inicio y en los archivos | el workflow de release rechaza un tag que no coincide |
| B12 | Estéreo: las manos en movimiento en el mismo lugar en los dos ojos (tester de 26.2: manos cruzadas) | `test_vr_hands_moving.py`: de 3-12 muestras de diferencia a 0 |
| P16 | Tercera persona con la cabeza girada: la vista girada una vez, no dos | vista fuera de "juego + cabeza" en 22,3% de las actualizaciones -> 0 |
| P10 | Escalando: el ojo desde el hueso de la cabeza, a 0,12 m de la pared (estaba 0,38 m sobre la cabeza) | `test_vr_climb.py` (ahora se dirige a la pared) |
| C36 | Escalando, esquema Quest: A sigue siendo A, B suelta | `test_vr_gestures` |
| R08 | Arcos de disparo múltiple: todas las flechas por el arco | `test_vr_bow.py --others 2`; caso `bow-multishot` |
| A07 | Los tajos ya no hacen el ataque de Link por defecto ("cuatro brazos") | `test_vr_attack_arms.py`; caso `attack-no-anim` |
| B13 | Estéreo: el cuerpo de Link posado una vez por par (parpadeo al caminar) | `test_vr_body_walk.py`: 19-34% -> 2-9%; caso `body-walk-stereo` |
| V19 | Estéreo: la luz de antorchas en el mismo lugar en los dos ojos | Kakariko de noche 2,2-7,6% -> 0,5-1,2%; caso `fire-light-stereo` |
| H11 | La rueda de stamina a la derecha de las habilidades de los Elegidos (tapaba la Gracia de Mipha) | `test_vr_stamina.py`; caso `stamina-wheel` |
| B14 | Armas y escudo puestos ya no parpadean al correr | `test_vr_body_run.py`: 856-1289 cuadros sin girar -> 0; caso `body-run-gear` |
| G13 | Sin disco guía en la boca (el silbido sigue andando) | `test_vr_slot_guide.py`; caso `no-mouth-disc` |
| H13 | Consejos de carga de VR: 16 consejos de controles en el idioma del juego | `test_vr_tips.py`; caso `vr-loading-tips` |
| O26 | AppImage x86_64: Vulkan por software (lavapipe) sin driver, `.zsync` de AppImageUpdate, nombres sin "Linux" | `tools/linux/test_catalog_window.sh`, `catalog-test.yml` |
| - | La suite de regresión: cada prueba que alguna vez encontró un bug, antes de cada release | `tools/vr/regress.py` (`make vr-regress`) |
| - | Savage Wind 0.7.0-beta.1 mergeado (sólo en la rama): generación de frames, ray tracing y el tope de 30 fps de F5 apagados en VR; la estimación de VRAM cuenta los dos ojos | 40 de 49 grupos de tests unitarios (los otros 9 fallan igual antes del merge), suite 25/25 |

## Rendimiento (medido en Windows, 2026-11-25)

Ryzen 9 9950X3D, RTX 3090, fake_xr, ojos de 1718x1800, 5 corridas intercaladas: **Estéreo 98,5 fps en el visor,
Multiview 147,5, Mono 178,6**, los tres limitados por el hilo que traduce (GPU 64-69%). Opciones > VR > Rendimiento
suma 25-31%. Automático = Estéreo. Detalle: [PERFORMANCE.es.md](PERFORMANCE.es.md),
[PERFORMANCE-PLAN.es.md](PERFORMANCE-PLAN.es.md).

## Falta corregir

Bugs y pendientes sobre lo que ya existe, en orden. Cada punto dice cómo saber que está hecho.

### 1. Antes del próximo release

| # | Qué | Por qué | Hecho cuando |
|---|---|---|---|
| 1.1 | ~~La actualización de la app instala Savage Wind encima de BOTW VR~~ ([issue #2](https://github.com/guideahon/BOTW-VR-RECOMP/issues/2)): **arreglado y publicado en [2026.12.10.1](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.10.1), issue cerrado el 2026-12-10.** El AppImage consulta sólo `guideahon/BOTW-VR-RECOMP` (tags `vr-*`, compara su propia versión, el archivo de su plataforma) y ACTUALIZAR abre la página del release nuevo: no instala nada. Los builds hasta 28.4 siguen con el bug: las notas del release les dicen que no usen su Actualizar | rompía la instalación (un tester de Steam Frame recompiló ~20 min) | publicado; después cerrar el issue #2. Los builds de VR de Windows no traen SW Update, así que nunca lo tuvieron |
| 1.2 | ~~`main` tiene trabajo sin publicar (caf6d4a)~~: **publicado como 2026.12.10.1** (regress 25/25, los tres archivos) | los testers siguen en 28.4 | `regress.py` pasa, `BOTWVR_RELEASE` actualizado, los tres archivos en el release ([checklist](CHECKLIST.es.md)) |
| 1.3 | ~~Decidir cómo llega Beta 1 a `main`~~: **hecho el 2026-12-10.** Beta 1 y `upstream/test` (0.7.1, lotes 1-5 de 0.7.2) mergeados por `merge-beta1` en `main` ([UPSTREAMS.es.md](UPSTREAMS.es.md)); el canal nightly queda fuera de VR. Suite de regresión 27 de 27 sobre el build mergeado (todos los modos), tests unitarios de VR pasan, updater 27 de 27 | los testers siguen sobre la base anterior | un release con los tres builds (CI: Windows y Steam Frame no se compilan acá), un recorrido en el Quest 3 |
| 1.4 | ~~Llevar el commit del 2026-11-30 de `main` a `merge-beta1`~~: **hecho el 2026-12-10** (`main` mergeado en ella, todo hasta b56fe7a) | - | - |

### 2. Bugs conocidos

| ID | Qué | Estado | Próximo paso |
|---|---|---|---|
| O18 | Multiview: humo, parte del suelo y un marcador de enemigo en un solo ojo; ventanas de objetos estiradas (visor, 2026-11-25) | experimental, apagado por defecto; fake_xr muestra los ojos iguales en siete lugares | un reporte en el visor con el build actual; capturar los dos ojos donde difiera |
| B14 | El equipo parpadeando al correr: arreglado y probado a ~200 fps de fake_xr, pero con el equipo propio de la partida 100% el código viejo aguantaba a ese ritmo: el caso del tester necesita el ritmo del visor | arreglo sin confirmar en el visor | reporte del visor; o fake_xr limitado a 90 Hz |
| H10 | Los marcadores sobre enemigos quedan en el panel del HUD, no a la profundidad del enemigo | conocido, "ignorar por ahora" en el checklist | ver "Falta implementar" |
| - | Animales y enemigos se congelan a unos metros y se mueven sólo de cerca (visor, 2026-11-24) | **probablemente arreglado en `merge-beta1` (2026-12-10):** VR ponía en cero todas las consultas de oclusión para ocultar el destello del sol, y Savage Wind encontró (#1361) que un sol "no visto" hacía que los enemigos no persiguieran; ahora sólo la del sol, informada como 1, como upstream | confirmarlo en el visor: una partida frente a animales y enemigos |
| - | `test_vr_climb.py`: el rumbo de Link deriva decenas de grados entre `goto`s, distinto en cada corrida (probablemente por los fps) | el test ahora lo corrige; la causa no se midió | medir la deriva contra los fps |
| - | 9 de 49 grupos de tests unitarios fallan en esta PC Linux (faltan bibliotecas o archivos) | igual antes y después de Beta 1 | correrlos en CI o instalar lo que necesitan |

### 3. A revisar después de mergear upstream ([UPSTREAMS.es.md](UPSTREAMS.es.md), clase C)

- El movimiento de Steam Input / Steam Controller (hle/motion.c) no pelea con los controles del visor; el debounce del
  stick derecho en los menús no se come la entrada de VR.
- Los parches del juego regenerados (6a26579) pueden mover los lugares que engancha BOTW VR: `regress.py` después del merge.
- El "saltear el pipeline en el que murió el driver" de Setup cubre también los pipelines estéreo y multiview (precompile.c).
- CI: docker/setup-qemu-action v4, si el build aarch64 usa qemu.
- SWMM+ desde la Configuración de Beta 1: encuentra la carpeta y el binario de BOTW VR; qué mods rompen VR (cámara,
  HUD, modelo del jugador); los formularios mandan los problemas sólo de mods a SWMM+.

### 4. Esperando el visor

199 filas nunca se vieron en un visor. Las cambiadas hace poco, para probar primero: **B12, B13, B14, V19, P16, P10,
C36, R08, A07, H11, H13, G13, O24**, después la lista anterior (B10, B01, V08, V18, H10, C34, G14, O10, K07). Reportar
por ID con `savagewind.log`. También abierto: el catálogo de AppImage ([PR 12743](https://github.com/AppImage/appimage.github.io/pull/12743)),
su test pasa desde 28.3, espera a los mantenedores del catálogo.

## Falta implementar

Lo que todavía no está hecho, por tamaño. Una fila con ID está en [FEATURES.es.md](FEATURES.es.md); las de BetterVR
también en [BETTERVR-GAP.es.md](BETTERVR-GAP.es.md).

### Chico (días; sin ingeniería inversa)

| ID | Qué | Cómo |
|---|---|---|
| - | ~~Actualización instalada en el lugar, como hace Savage Wind~~: **hecha el 2026-12-10; el secreto cargado el 2026-12-10.** Clave propia de BOTW VR (la mitad pública en `runtime/vr/botwvr_update_key.h`, la privada la guarda el mantenedor), `vr-release.yml` firma cada AppImage cuando está el secreto `BOTWVR_UPDATE_KEY` (y comprueba que sea la clave del build); un release con el `.sig` se instala en el lugar, uno sin él abre su página | un release y una actualización desde él en un AppImage real. Windows: SW Update en el zip de VR con la misma clave (no hecho) |
| O08 | Vista de espectador / grabación en el monitor (más ancha, sin HUD) | una tercera vista (el ojo izquierdo ensanchado) dibujada en la ventana cuando Opciones > VR > Ocultar la ventana está apagado. Nota (2026-12-10): en juego la ventana no se presenta para nada por defecto (`SAVAGEWIND_VR_MIRROR`: un present retenido por el sistema congelaba el visor), así que primero hay que resolver eso: más bien mediano |
| H10 | Marcadores de enemigos a la profundidad del enemigo, no en el panel del HUD | proyectar cada marcador por ojo desde su posición en el mundo (hoy: donde la línea de los ojos cruza el panel, como BetterVR). Nota (2026-12-10): los marcadores se dibujan en la capa plana del HUD, así que uno a profundidad tiene que salir de ella (una capa o quad propio por marcador): más bien mediano |
| - | Generación de frames, ray tracing y el tope de F5 en VR (apagados desde Beta 1) | medir cada uno por ojo; encender sólo lo que mantiene los ojos iguales y suma fps |
| - | SWMM+ para BOTW VR (la Configuración de Beta 1 lo instala) | apuntarlo a la carpeta y el binario de BOTW VR; lista de mods que rompen VR (cámara, HUD, modelo del jugador) |

### Mediano (semanas; el renderer o los tests)

| ID | Qué | Cómo |
|---|---|---|
| O18 | Terminar Multiview y hacerlo el modo por defecto (Automático) | las diferencias entre ojos en el visor (humo, suelo, marcadores, ventanas de objetos), vectores de movimiento por objeto, los pases de reflejos mixtos de 64x64; +50% fps sobre Estéreo |
| O13 | Las sombras del sol una vez por par estéreo (apagado: las del ojo derecho salían mal) | encontrar qué lee el ojo derecho del pase de sombras con un cuadro de atraso; +3-6% fps |
| - | Más velocidad: el hilo que traduce es el límite en todos los modos (GPU 64-69%) | costos por draw (descriptor sets 1,2 ms, preparación 1,1 ms por cuadro); PGO contra PGO; medir una CPU más lenta |
| O17 | Estéreo sincrónico (un cuadro del juego por par, traducido dos veces) | prototipo a 79,6 fps; [SYNC_STEREO.md](SYNC_STEREO.md); sólo vale si Multiview no se puede terminar |
| V15 | Profundidad para reproyección (encendida por defecto) | reintentar con el lock de la cola de OpenXR (Virtual Desktop perdía la GPU) |
| O07 | Renderizado foveado | variable rate shading dentro de los pases del juego (VDXR no ofrece `XR_FB_foveation`); sólo sirve cuando el límite es la GPU (standalone, Steam Frame) |
| - | Pruebas automáticas para las 28 filas sin control de IA (B07, A10, R05, I01-I03, I05, I07, H09, E05, S01-S16...; S07, V09, V17 y S02 hechas el 2026-12-10) | escenarios de fake_xr como los casos de regresión: tirar un objeto, montar a caballo, cocinar, prender pasto con una antorcha |

### Grande (código del juego por encontrar: ingeniería inversa)

| ID | Qué | Código del juego a encontrar |
|---|---|---|
| U08 | Magnesis: girar el objeto con la muñeca | dónde el manager de Magnesis (main+0x1e15f18) empuja el cuerpo; `RigidBody::setAngularVelocity` |
| P14 | Cámara de tercera persona sin colisión donde molesta | el paso de colisión de la cámara |
| P15 | La cámara montando una foca de arena | el estado de montar la foca |
| B08 | La cabeza de Link conserva su sombra en primera persona | los flags de vista de materiales del modelo (BetterVR 1.0.2: bit 4 de opciones de vista, estado de material 0x8000) |
| K09 | Roomscale completo: el cuerpo de Link movido adonde caminás, con sus propias colisiones | la actualización de posición del jugador y un shape cast (K07, el stick hacia la cabeza, es la versión parcial) |
| C34 | Escaleras exactamente como BetterVR (el estado de la escalera) | implementado por el signo del giro; probar en una escalera real antes de seguir |
| G14 | La guardia apuntada por la mano | probablemente no haga falta (Link gira hacia la vista): decidir tras probar en el visor |

### Hecho en parte, a terminar

| ID | Qué falta |
|---|---|
| K07 | Roomscale simple: prueba en el visor caminando contra una pared; Link sigue y la vista vuelve |
| C32, I06, O06, S12 | Sólo validación: runtime Oculus de Meta, planear / escalar / nadar en el visor, runtimes de Linux (SteamVR, Monado, WiVRn), el teletransporte |
| V18, H10, U07, C35 | el control de IA cubre una parte (ver sus filas) |

## Avisos sobre los tests

- Los tests de VR necesitan `build/vr/fake_xr.json` (`make fake-xr B=build`), si no corren en plano sin avisar.
- Nunca correr dos tests del juego a la vez (comparten la GPU; un huérfano retiene el puerto de control): antes, `pgrep -af 'savagewind extracted'`.
- Las capturas van bajo `build/vr/` en el HDD, no en /tmp; los tests usan la partida 100% `vrtest_save100`, con
  `SAVAGEWIND_NO_ACH_REWARDS=1` (si no, aparecen ~17 cofres de logros en cada corrida).
- Después de un build de Linux, `build/vr/fake_xr.json` apunta al `.so`: regenerarlo con `make VR=1 fake-xr` en Windows.
