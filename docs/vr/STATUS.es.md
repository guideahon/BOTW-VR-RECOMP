# BOTW VR: estado

*In English: [STATUS.md](STATUS.md)*

Resumen corto de lo hecho y lo que falta, al **2026-12-27** (sobre Savage Wind 0.7.3, `test` hasta bcb17bc; último release
[alpha 2026.12.27.4](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.27.4), sobre la misma). Cada feature con sus
tres controles (implementada, validada por IA, validada en el visor): [FEATURES.es.md](FEATURES.es.md). Lo hecho día a
día: [DEVLOG.es.md](DEVLOG.es.md). Los upstreams y lo pendiente de ellos: [UPSTREAMS.es.md](UPSTREAMS.es.md).

**Números:** 213 features; 197 implementadas, 188 validadas por los tests automáticos (fake_xr, el simulador de
manos), 4 validadas en el visor, 1 fallando en el visor (O18, Multiview). La suite de regresión
(`tools/vr/regress.py`, [TESTING.es.md](TESTING.es.md)) tiene 117 casos (27 para 2026.12.10.2). La suite entera corrió por última vez el 2026-12-27 sobre el código de 2026.12.27.4: 112 de 116. De los otros cuatro, `swmm` (preguntaba mientras cargaba) y `runes` (antes pasaba sin que hubiera bomba) eran de las pruebas, corregidos; `window` falló solo en la pantalla virtual y pasó dos veces en la del monitor; `head-shadow` no tuvo sol, y después falló una vez más porque faltaba la cabeza en una imagen, **sin explicar**: 7 de 7 desde entonces, y 120 imágenes ocultándola y mostrándola sin ninguna mal.

## Dónde está el código

| Dónde | Qué tiene | Publicado |
|---|---|---|
| tag `vr-2026.12.27.4` (a1a465d) | la guía de los lugares del cuerpo con el dibujo de lo que hay; sin leer fuera de una tabla al sacar el arco (podía cerrar el juego); menús, mapa y mira dibujados sin la ventana oculta del monitor | sí: Windows, x86_64 (firmado), Steam Frame aarch64 (firmado) |
| tag `vr-2026.12.27.3` (bb3ee76) | Savage Wind 0.7.3 (`test` hasta bcb17bc); visores con las pantallas giradas hacia afuera; la mira bien tras una traba; la vista de espectador estabilizada | sí: Windows, x86_64 (firmado), Steam Frame aarch64 (firmado) |
| `main` (2026-12-27) | Savage Wind 0.7.2 y `test` hasta b418bd1; Multiview por defecto, con niebla, oclusión, rayos y vectores de movimiento propios de cada ojo; renderizado foveado; la vista de espectador; Magnesis girado con la muñeca; la ráfaga blandiendo; cerrar un menú sin que la vista gire; guardar el arco devuelve el arma | sí: `vr-2026.12.27.2` |
| tag `vr-2026.12.27.2` (5c3f762) | lo de la fila de arriba, y: ningún brazo suelto de su control, el piso quieto al girar la cabeza, el gesto de soltar, los menús rápidos en 3D, la mira y la runa Cámara hacia donde mirás, armas elementales y varas blandiendo | sí: Windows, x86_64 (firmado), Steam Frame aarch64 (firmado) |
| tag `vr-2026.12.27.1` (b570619) | lo mismo; no compilaba para Windows | solo Linux x86_64 |
| tag `vr-2026.12.10.2` (1a9c9ed) | Savage Wind 0.7.1 / 0.7.2 debajo, el arreglo de oclusión (animales congelados, probablemente), daltonismo en el visor, AppImages firmados y actualizaciones instaladas en el lugar, turco | sí: Windows, x86_64 (firmado), Steam Frame aarch64 (firmado) |
| tag `vr-2026.12.10.1` | 28.4 + el equipo al correr, sin disco en la boca, consejos de carga de VR, rueda de stamina al lado de los Elegidos, el arreglo de Actualizar (issue #2) | sí |
| `merge-beta1` | la rama por la que pasaron los merges de Savage Wind hasta 2026.12.10.2 | - |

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

## Rendimiento (medido en Linux, 2026-12-12)

Ryzen 9 9950X3D, RTX 3090, fake_xr, ojos de 1374x1440, el preset Rendimiento encendido, Meseta de los Albores:
**Multiview 196,5 fps en el visor (Automático desde 2026-12-12; 165,9 antes de recortar sus copias de constant buffers, +18%), Estéreo 122,5** (116,7 antes de recortar los chequeos
por draw del hilo que traduce, +5%, 4 rondas intercaladas). Todos los modos están limitados por el hilo que traduce (un
núcleo ocupado ~97%; su perfil ya es plano: el bucle de comandos, los draws, los descriptor sets). Windows, 2026-11-25:
Estéreo 98,5, Multiview 147,5, Mono 178,6. Detalle: [PERFORMANCE.es.md](PERFORMANCE.es.md),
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
| O18 | Multiview: humo, parte del suelo y un marcador de enemigo en un solo ojo; ventanas de objetos estiradas (visor, 2026-11-25) | el modo por defecto desde 2026-12-12: fake_xr muestra los ojos iguales en siete lugares (a 0 m) y, con los ojos separados, cada ojo dibujando desde su lugar (`test_vr_eye_shift.py`); los arreglos del HUD y del terreno vinieron después de ese reporte | un reporte en el visor con el build actual; capturar los dos ojos donde difiera (`SAVAGEWIND_VR_DUMP_EYES`) |
| B14 | El equipo parpadeando al correr: arreglado y probado a ~200 fps de fake_xr, pero con el equipo propio de la partida 100% el código viejo aguantaba a ese ritmo: el caso del tester necesita el ritmo del visor | arreglo sin confirmar en el visor; fake_xr a 90 Hz pasa con el equipo propio de la partida (2026-12-18, `body-run-gear-90`) | reporte del visor |
| H10 | Los marcadores sobre enemigos quedan en el panel del HUD, no a la profundidad del enemigo | conocido, "ignorar por ahora" en el checklist | ver "Falta implementar" |
| - | Animales y enemigos se congelan a unos metros y se mueven sólo de cerca (visor, 2026-11-24) | **probablemente arreglado en `merge-beta1` (2026-12-10):** VR ponía en cero todas las consultas de oclusión para ocultar el destello del sol, y Savage Wind encontró (#1361) que un sol "no visto" hacía que los enemigos no persiguieran; ahora sólo la del sol, informada como 1, como upstream | confirmarlo en el visor: una partida frente a animales y enemigos |
| - | 9 de 49 grupos de tests unitarios fallan en esta PC Linux (faltan bibliotecas o archivos) | igual antes y después de Beta 1 | correrlos en CI o instalar lo que necesitan |

### 3. A revisar después de mergear upstream ([UPSTREAMS.es.md](UPSTREAMS.es.md), clase C)

- ~~El movimiento de Steam Input / Steam Controller (hle/motion.c) no pelea con los controles del visor~~: peleaba,
  arreglado el 2026-12-18 (un giroscopio mecía la vista al apuntar; `gyro-aim`). ~~El debounce del stick
  derecho en los menús~~: revisado el 2026-12-18, solo toca el stick de un joystick; los controles de VR se aplican
  después (`vr_input_apply`).
- ~~Los parches del juego regenerados (6a26579)~~: la batería pasa en el build mergeado (56 de 56, 2026-12-18).
- ~~El "saltear el pipeline en el que murió el driver" de Setup para los pipelines estéreo y multiview~~: revisado el
  2026-12-18, Setup precompila solo las variantes planas (`ShaderKey.multiview` solo con `SAVAGEWIND_VK_MV_TEST`); las
  de VR se arman jugando, así que un crash del driver ahí no es de Setup. Medido desde una caché nueva hecha por Setup
  (49 s acá): Multiview armó 1660 pipelines jugando contra 1015 de Mono, y los congelamientos fueron los mismos (2 y 3,
  cargando): no hay tirones que arreglar.
- ~~CI: docker/setup-qemu-action v4, si el build aarch64 usa qemu~~: `vr-release.yml` instala `qemu-user-binfmt` por su
  cuenta (el nightly de upstream usa la acción); sus builds aarch64 pasaron (2026-12-11).
- ~~SWMM+ desde la Configuración de Beta 1~~: revisado 2026-12-18. Recibe el ejecutable de BOTW VR y su Launch entra
  al visor (`swmm`); los parches de código de un mod mantienen los hooks de VR en las funciones que cambian
  (`mod-code`: el arco apuntado con la mano con un mod que parchea la función de la flecha); un mod que reemplaza el
  pack `Bootup` deja los consejos de carga del juego; los formularios mandan los problemas solo-con-mods a SWMM+. Los
  mods que cambian la cámara, el HUD o el modelo de Link de formas que VR no espera son una pregunta para el visor: el
  formulario pide los mods en uso.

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
| H10 | Marcadores de enemigos a la profundidad del enemigo, no en el panel del HUD | proyectar cada marcador por ojo desde su posición en el mundo (hoy: donde la línea de los ojos cruza el panel, como BetterVR). Nota (2026-12-10): los marcadores se dibujan en la capa plana del HUD, así que uno a profundidad tiene que salir de ella (una capa o quad propio por marcador): más bien mediano |

### Mediano (semanas; el renderer o los tests)

| ID | Qué | Cómo |
|---|---|---|
| O18 | ~~Multiview por defecto~~: **Automático desde 2026-12-12** (165,9 contra 122,5 fps en el visor) | falta: el Escalado de Video (Automático elige Estéreo si está activo); la confirmación en un visor (vectores de movimiento por objeto desde 2026-12-18; las pasadas mixtas de 64x64 benignas) |
| O13 | Las sombras del sol una vez por par estéreo (apagado: las del ojo derecho salían mal) | ahora solo para Estéreo: Multiview, el modo por defecto, ya las dibuja una vez por par. Necesita el ajuste de cascadas del juego con la cámara izquierda del par (RE) |
| - | Más velocidad: el hilo que traduce es el límite en todos los modos (GPU 64-69%) | costos por draw (descriptor sets 1,2 ms, preparación 1,1 ms por cuadro); PGO contra PGO; medir una CPU más lenta |
| O17 | ~~Estéreo sincrónico~~ | ya no hace falta: Multiview, el modo por defecto, es un cuadro del juego por par |
| V15 | Profundidad para reproyección (encendida por defecto) | la profundidad de cada ojo ya va en Estéreo y Multiview (`test_vr_depth.py`, 2026-12-12); encenderla por defecto necesita un runtime que no pierda la GPU (Virtual Desktop la perdía): probar en el visor con SteamVR o Meta Link |
| O07 | ~~Renderizado foveado~~: **hecho 2026-12-12** (Opciones > VR, apagado por defecto) | falta: el veredicto en un visor limitado por GPU (Steam Frame: Turnip tiene la tasa por adjunto en Adreno 7xx), si Medio debería venir encendido ahí |
| - | Pruebas automáticas para las filas sin control de IA: A10 (sogas: el mapa tiene 37, amarran balsas y cuelgan lámparas; no se vio ninguna en los siete lugares mirados con la partida al 100%, 2026-12-26, así que hace falta otra partida u otro lugar; la antorcha es `torch-fire`, las espadas elementales son `swing-element`, las varas mágicas `swing-rod`), S01 (DLC), S13 (amiibo), S16 (Discord). Hechas desde entonces: B07, R05, I01-I03, I05, H09 y las charlas de I07 (`talk`, 2026-12-18), E05 (`events`, 2026-12-18) | escenarios de fake_xr como los casos de regresión: cocinar en una olla, comprar en una tienda |

### Grande (código del juego por encontrar: ingeniería inversa)

| ID | Qué | Código del juego a encontrar |
|---|---|---|
| U08, P15 | ~~Magnesis: girar el objeto con la muñeca; el agarre montando la foca de arena~~: **hecho 2026-12-15** | falta: un control en el visor |
| K09 | Roomscale completo: el cuerpo de Link movido adonde caminás, con sus propias colisiones | la actualización de posición del jugador y un shape cast (K07, el stick hacia la cabeza, es la versión parcial) |
| C34 | Escaleras exactamente como BetterVR (el estado de la escalera) | implementado por el signo del giro; probar en una escalera real antes de seguir |
| G14 | La guardia apuntada por la mano | probablemente no haga falta (Link gira hacia la vista): decidir tras probar en el visor |

### Hecho en parte, a terminar

| ID | Qué falta |
|---|---|
| K07 | Roomscale simple: verificado por la IA el 2026-12-14 (`test_vr_roomscale_wall.py`, en la suite: un paso en lo abierto lo sigue Link, un paso contra una roca se abandona y la vista vuelve sobre Link); falta: prueba en el visor |
| C32, I06, O06, S12 | Sólo validación: runtime Oculus de Meta, planear / escalar / nadar en el visor, runtimes de Linux (SteamVR, Monado, WiVRn), el teletransporte |
| V18, H10, U07 | el control de IA cubre una parte (ver sus filas) |

## Avisos sobre los tests

- Los tests de VR necesitan `build/vr/fake_xr.json` (`make fake-xr B=build`), si no corren en plano sin avisar.
- Nunca correr dos tests del juego a la vez (comparten la GPU; un huérfano retiene el puerto de control): antes, `pgrep -af 'savagewind extracted'`.
- Las capturas van bajo `build/vr/` en el HDD, no en /tmp; los tests usan la partida 100% `vrtest_save100`, con
  `SAVAGEWIND_NO_ACH_REWARDS=1` (si no, aparecen ~17 cofres de logros en cada corrida).
- Después de un build de Linux, `build/vr/fake_xr.json` apunta al `.so`: regenerarlo con `make VR=1 fake-xr` en Windows.
