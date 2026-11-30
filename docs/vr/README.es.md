# BOTW VR Recomp (en español)

*In English: [README.md](../../README.md)*

**BOTW VR Recomp** es un fork de [Savage Wind Recomp](https://github.com/Revivedx/SavageWindRecomp) (un port nativo
para PC de *Breath of the Wild* 1.9.0, armado desde tu propia copia del juego) con un modo de VR para PC por OpenXR:
estéreo, seguimiento 6DOF de la cabeza, primera persona (o tercera), el HUD flotando adelante, los brazos de Link
siguiendo tus manos, los gestos de [BetterVR](https://github.com/Crementif/BotW-BetterVR), combate con movimiento, el
arco apuntado con las manos, Magnesis con la mano, tirar objetos con la mano y vibración.

No trae archivos del juego, claves ni firmware: necesitás tu propia copia, extraída de tu propia Nintendo Switch.

## Instalar

- **Versión publicada:** en [Releases](https://github.com/guideahon/BOTW-VR-RECOMP/releases) hay un zip para
  Windows y un AppImage para Linux. En Windows, abrí **`Savage Wind VR.exe`**; `savagewind.exe` inicia el modo
  plano. El código del juego se arma en tu PC desde tus archivos la primera vez.
- **Desde el código:** `Install BOTW VR.bat` en la raíz del repositorio pide tus carpetas y hace el resto.
- **Paquete para otro dispositivo:** [PC Maker](MAKER.es.md) compila en la PC y prepara una carpeta transferible
  para Windows, Linux o Steam Frame.
- Paso a paso, cómo extraer tu juego y la forma manual: [SETUP.es.md](SETUP.es.md).

## Jugar

Todas las opciones de VR están en el juego: Pausa > Sistema > Opciones > **VR** (también desde las opciones de la
pantalla de título): vista, cinemáticas, giro, confort, manos, combate, arco, HUD, resolución de los ojos. Ahí mismo,
**Guía de controles** muestra qué hace cada botón y gesto.

**Opciones > VR > Renderizado** elige cómo se dibujan los ojos (se aplica al reiniciar): **Automático** (por defecto: Estéreo por ahora), **Estéreo** (el más probado), **Multiview** (mucho más rápido pero experimental, sólo con **Funciones experimentales** encendido: algunos efectos pueden verse en un solo ojo) o **Mono** (la misma imagen en cada ojo, sin profundidad 3D: para quienes ven con un solo ojo, o por velocidad). La resolución inicial por ojo es 1440 líneas. Si el rendimiento baja, probá **Opciones > VR >
Resolución de los ojos > 1080** (se aplica al instante; en la misma página están el overlay de FPS, la escala de render y el upscaler); las
resoluciones más altas consumen más GPU. El overlay de Savage Wind se abre con F1
en el teclado. En un gamepad común también se puede abrir con Guide o Atrás + Start; en VR, un toque del botón menú
abre la pausa y mantenerlo 0,6 s abre el overlay. X/View sigue abriendo el mapa.

El esquema de controles de fábrica (para Quest):

| Control | En el juego | Control | En el juego |
|---|---|---|---|
| A | aceptar, interactuar | B | cancelar, guardar (un toque) |
| stick izquierdo | caminar; clic: agacharse; mantenido: correr | stick derecho | girar; arriba: saltar; clic: inventario; mantenido: la mira |
| gatillo derecho | lo de la mano derecha (atacar, tensar, la runa); mantenido: menú de armas; cargando algo: soltalo para tirarlo | gatillo izquierdo | cubrirse y fijar, parry al apretar; mantenido: menú de escudos |
| grip derecho | sacar o guardar el arco; mantenido: menú de arcos | grip izquierdo | agarrar; con el arco afuera, mantenido: menú de flechas |
| Y | la runa; mantenido: menú de runas | X | el mapa |
| botón menú | toque: pausa; mantener 0,6 s: overlay Savage Wind | las dos manos en la boca + los dos gatillos | silbido |

Los lugares del cuerpo (de BetterVR): hombro derecho + grip, el arma; hombro izquierdo, el arco; cadera izquierda, la
runa; cadera derecha mantenido, soltar lo de esa mano. Tajos y estocadas con el arma en la mano atacan donde va tu mano.

## Estado y pruebas

**Temprano.** Corre en un Quest 3 por Virtual Desktop. Cada feature, con lo que comprobaron las pruebas automáticas
(un runtime OpenXR falso y un simulador de manos) y una persona con el visor, está en la tabla:
**[FEATURES.es.md](FEATURES.es.md)**. Cómo probar y reportar por ID: [CHECKLIST.es.md](CHECKLIST.es.md). Lo que
BetterVR hace y este mod todavía no: [BETTERVR-GAP.es.md](BETTERVR-GAP.es.md). El plan: [../VR-PLAN.es.md](../VR-PLAN.es.md),
con el [plan de acción de rendimiento](PERFORMANCE-PLAN.es.md).
La bitácora: [DEVLOG.es.md](DEVLOG.es.md). Lo hecho y lo que falta, en corto: [STATUS.es.md](STATUS.es.md).
Rendimiento (cómo medir, dónde se va el tiempo, la comparación con BetterVR): [PERFORMANCE.es.md](PERFORMANCE.es.md).
Los upstreams a revisar (Savage Wind, BetterVR, SWMM+), qué se trajo de cada uno y qué no: [UPSTREAMS.es.md](UPSTREAMS.es.md).
Para convertir un reporte en un caso de regresión repetible: [TESTING.es.md](TESTING.es.md).

La referencia técnica (todas las variables, cómo se engancha al juego, las pruebas) está en inglés:
[../VR.md](../VR.md) y [re-notes.md](re-notes.md).

Como Savage Wind, está escrito casi entero por una IA (Claude Code), dirigida, probada y revisada por una persona. Se
agradece toda ayuda, desde features nuevas hasta jugarlo y reportar lo que ves: cualquiera con un agente de IA puede
tomar una fila de la tabla.

## Créditos

El diseño de VR, los controles, los gestos y la forma de Magnesis siguen a
[BetterVR](https://github.com/Crementif/BotW-BetterVR) de Crementif y colaboradores (su análisis de tajos, de Acudofy,
está portado bajo MIT en `third_party/BetterVR`). BetterVR a su vez agradece al
[proyecto de decompilación de BotW](https://github.com/zeldaret/botw) de leoetlino y otros.

**Agradecimiento especial** al usuario de Reddit [amzukk1](https://www.reddit.com/user/amzukk1/) por muchísimas
pruebas en el visor: build tras build de reportes sobre los ojos, las manos, la tercera persona y Multiview.
