# Probar con el visor

*In English: [CHECKLIST.md](CHECKLIST.md)*

Qué probar es la tabla de features, [FEATURES.es.md](FEATURES.es.md): cada fila tiene un ID, cómo probarla y tres
controles (implementada, validada por las pruebas automáticas de la IA, validada por una persona con el visor). La
columna humana se completa solo con lo que reporta el jugador.

## Este build: qué probar y qué ignorar

Las notas de cada release dicen lo mismo (pedido de un tester, 2026-11-25). Se actualiza con cada release; ahora
[alpha 2026.12.27.4](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.27.4) (publicado el 2026-12-27,
sobre Savage Wind 0.7.3). **Nada de esto se vio todavía en un visor.** Primero:

- **Una mano sobre un hombro o la cadera izquierda**: ¿el dibujo del arma, el arco o la piedra se ve bien y no molesta?
- Abrir y cerrar menús: ¿la imagen todavía se frena? Decí qué sistema y qué placa tenés.
- **Con un Pimax o un Valve Index** (pantallas giradas hacia afuera): ¿las sombras y la luz se ven iguales en los dos ojos?
  ¿Link camina hacia donde mirás? (nuevo en la .3)
- **Las manos:** ¿alguna todavía parpadea o salta por un momento? (un brazo colgaba al costado uno de cada cien cuadros)
- **El piso al girar la cabeza:** ¿queda quieto? (se movía hasta un grado)
- **Multiview es ahora el modo por defecto:** si algo se ve distinto entre los ojos, probá Opciones > VR > Renderizado >
  Estéreo y decí si se va (O18).
- **Gestos:** el de soltar (en 2026.12.10.2 no soltaba nada), la ráfaga blandiendo tras una esquiva perfecta, un arma
  elemental o una vara blandida, el escudo levantado empujado hacia adelante.
- **La mira y la runa Cámara** se abren hacia donde mirás; los menús rápidos se ven sobre el mundo en 3D.
- **Un fogón de noche, y la tierra vista desde una Bestia Divina.**

De 2026.12.10.x y 28.x, si no lo probaste: **los animales y enemigos se mueven y te persiguen desde lejos** (se congelaban a
unos metros; probablemente arreglado), el **daltonismo** (Accesibilidad) en el visor, los ajustes de video (escala de render,
Snapdragon GSR, presets), y:

- **Correr con armas y escudo puestos (B14):** ya no deberían aparecer y desaparecer, ni el cuerpo de Link. Probá
  correr y esprintar en diagonal con un mandoble y un escudo en la espalda. Si sigue, mandá el log y la frecuencia del visor.
- **Silbido sin disco celeste (G13):** con las dos manos en la boca ya no aparece el círculo celeste; el silbido sigue
  andando. Los discos de hombros y caderas siguen.
- **Consejos de carga de VR (H13):** las pantallas de carga muestran consejos de los controles y gestos del visor en
  tu idioma. `SAVAGEWIND_VR_TIPS=0` vuelve a los del juego. Decí si algún texto se corta o está mal traducido.
- **Rueda de stamina (H11):** en primera persona, arriba a la izquierda y a la derecha de los íconos de los Elegidos
  (antes tapaba la Gracia de Mipha).
- **De 28.x, si no los probaste:** manos que se mueven rápido no se cruzan (B12), caminar sin parpadeo del cuerpo
  (B13), la luz de antorchas igual en los dos ojos (V19), tercera persona con la cabeza girada (P16), escalar: A toma,
  B suelta (C36), arcos de centaleón: todas las flechas por el arco (R08), los tajos sin la animación de ataque (A07).
- **Actualizar dentro de la app (Linux y Steam Frame)** ahora abre la página del release nuevo de BOTW VR en vez de instalar algo; antes
  instalaba Savage Wind sin VR encima de BOTW VR ([issue #2](https://github.com/guideahon/BOTW-VR-RECOMP/issues/2)).
  **En 28.4 y anteriores no lo toques:** bajá la versión nueva de Releases, o usá AppImageUpdate.
- **Ignorar por ahora:** los marcadores sobre enemigos están en el panel del HUD, no a la profundidad del enemigo
  (conocido).

## Cómo probar

1. Abrí el juego en VR (el acceso de VR, `Savage Wind VR.exe` o el AppImage de Linux) y cargá una partida.
2. Elegí filas con **Validado humano** en ⬜ (sin probar), o las que cambiaron hace poco (la entrada más nueva de
   [DEVLOG.es.md](DEVLOG.es.md) las nombra).
3. Hacé lo que dice **Cómo probar**.

## Cómo reportar

Una línea por fila, con su ID:

```
C07 ok
G08 falla: el caballo no viene con las dos manos en la boca
I04 en parte: ahora sale centrada, pero sigue estirada
```

Cuando algo falla, si podés, mandá también:

- una captura de la ventana del juego en el monitor en ese momento (muestra el ojo izquierdo);
- el `savagewind.log` de la carpeta del juego (registra lo que hizo el modo VR: líneas `[vr]`);
- el visor, el runtime (VDXR de Virtual Desktop, SteamVR...) y su frecuencia.
- los pasos mínimos para reproducirlo, con el resultado esperado y el observado.

Para convertir un reporte en un caso de regresión automático, usá el runtime guionado y la guía de
[casos de regresión repetibles](TESTING.es.md). Un test que pasa con el runtime falso no reemplaza la prueba con visor;
las dos columnas de validación siguen separadas. No subas al repo partidas, archivos extraídos ni código generado; si
un issue necesita una partida, seguí las [reglas para contribuir](../../CONTRIBUTING.md).

La IA marca la fila (✅ anda, ❌ falla, 🟡 en parte) en [features.py](features.py), arregla lo que falló, y lo
arreglado vuelve a ⬜ hasta que se pruebe de nuevo.

## Steam Frame en standalone (ARM64)

El AppImage experimental para Linux ARM64 está en [Releases](https://github.com/guideahon/BOTW-VR-RECOMP/releases).
Estas filas hay que validarlas en el dispositivo; las pruebas de IA y la emulación no cuentan como prueba de visor o juego:

- **O10:** completar la configuración inicial y llegar al juego con los controles del Steam Frame. Si se frena, usá
  la ruta completa que muestra la pantalla de error (normalmente `~/.local/share/savagewind/savagewind.log`, o bajo
  `$XDG_DATA_HOME/savagewind/`; `SAVAGEWIND_DATA_ROOT` cambia la carpeta de datos) e indicá el porcentaje. El 82% es la etapa de
  compilación del código del juego; adjuntá el log entero porque el error visible puede decir solo `1 error generated`.
  Sumá la versión del
  AppImage y de SteamOS, el driver Vulkan, cuánto tardó la configuración y las opciones VR elegidas.
- **V08:** fijate si 1440 líneas por ojo se ven nítidas y fluidas; probá 1080 si cae el rendimiento. En Windows con
  escritorio 1920x1080 y la opción Pantalla completa guardada, elegí 1440 o 1800 líneas por ojo, reiniciá y confirmá
  que el log `[vr]` informa esa resolución y no 1080. Si sigue limitada, adjuntá las líneas `[window] VR` y de los
  swapchains de los ojos.
- **P01:** recentrá sentado a tu distancia normal. Contá si ves la nariz, la cara o el gorro; no deberías tener que
  inclinarte hacia adelante para ocultarlos. Para una comparación controlada, iniciá con `SAVAGEWIND_VR_EYE_FORWARD=0.22`.
- **Estéreo / escala:** mirá un objeto que se mueva rápido mientras girás la cabeza y comprobá que ningún ojo se atrase
  ni muestre un cuadro viejo. En Opciones > VR compará Escala del mundo y Separación entre ojos al 100%; si los objetos
  cercanos generan efecto de ojos cruzados, probá Separación entre ojos al 80%. Informá qué valores te resultaron
  cómodos y adjuntá el log si aparece `[vr] skipped stereo composition`.
- **C19 / H05:** tocá el botón menú del visor para pausar; mantenelo 0,6 s para abrir el overlay de Savage Wind y
  volvé a mantenerlo para cerrarlo. X debería seguir abriendo el mapa; no debería hacer falta el teclado.
- **S04:** compará Snapdragon GSR 1 con Off o FSR 1 en el mismo modo de calidad. Contá la nitidez, los artefactos y
  el rendimiento en los dos ojos; incluí la frecuencia del visor y la resolución.

## Antes de reportar un cierre o una pantalla negra

- Las primeras líneas `[vr]` del log dicen qué runtime y qué visor encontró.
- `SAVAGEWIND_VR=0` (o el acceso plano) muestra si también pasa sin VR.
