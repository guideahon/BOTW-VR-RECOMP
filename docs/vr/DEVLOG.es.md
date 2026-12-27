# BOTW VR: bitácora de desarrollo

*In English (shorter): [DEVLOG.md](DEVLOG.md)*

Registro de lo hecho, cómo se probó y lo que queda. Lo más reciente arriba. Los detalles técnicos de cada cambio están
en [../VR.md](../VR.md) (variables, tests) y la ingeniería inversa en [re-notes.md](re-notes.md); lo que hay que
probar con el visor puesto, en [CHECKLIST.es.md](CHECKLIST.es.md); el estado de cada feature, en
[FEATURES.es.md](FEATURES.es.md).

## 2026-12-27 (Savage Wind 0.7.3)

- **Un teletransporte lejano pedido mientras Link trepa dejaba el juego a 25 fps** (los marcadores y la medición usan el mismo). La
  pared lo traía de vuelta en cada actualización y el teletransporte lo mandaba otra vez, un movimiento de kilómetros para la
  física del juego: 36 ms por cuadro, hasta dos minutos. Ahora insiste hasta 2 s y llega (2 de 2, 4 km en 2,1 s; el recorrido que
  lo mostró: 40 ms por cuadro antes, 3 después); si algo lo retiene igual, se rinde y lo dice (ese final no se dio en ninguna
  corrida). Caso `tp-climb`.
- **Tirones, separando las trabas del programa de monitores**: 33 s caminando y diez menús abiertos o cerrados, ninguno propio del
  juego de más de 25 ms (una corrida). Justo después de un teletransporte lejano todavía hay, hasta 343 ms junto al castillo en
  una corrida; yendo directo en otra, 29 y 43 ms en 36 s. Todavía no se sabe la causa (2026-12-27).
- **Tirones en la PC de pruebas: la causa está fuera del juego.** Un programa de monitores corría `xrandr --query` cada 3 s, que
  revisa los monitores y traba el driver de NVIDIA en las dos placas 150 ms, dos veces: un programa mínimo de Vulkan, sin el juego,
  espera lo mismo. `xrandr --current` da la misma respuesta en 3-8 ms. Los tirones medidos acá antes, también los de los menús, los
  incluyen; lo que queda sin eso está sin medir. Nuevo: `SAVAGEWIND_VK_REC_SLOW=<ms>` registra cada pedido al driver que tarde más
  que eso (2026-12-27).
- **La guía de los lugares del cuerpo muestra qué hay ahí** (la guía de objetos en mano de BetterVR 1.0.3, hecha por nosotros): los
  discos de los hombros están detrás de la cabeza, nunca a la vista; ahora, con una mano en un hombro o en la cadera izquierda, el dibujo
  del juego del arma, el arco o la piedra sheikah aparece delante, a 26 grados de ese lado, atenuado si Link ya lo tiene en la mano. Es la
  piedra, no la runa en uso; la cadera derecha (soltar) no tiene. BetterVR abre su guía también con X, que acá es el mapa. Se lee de los
  archivos del jugador fuera del hilo del juego (`vr_slot_icons.c`). Solo con el juego 1.9.0. Caso `slot-pictures`. Sin ver en un visor.
- **El juego podía cerrarse al sacar el arco por primera vez** (2026.12.27.1 a .3): la línea del registro sobre la imagen del contador
  de flechas leía fuera de una tabla de nombres. Casi siempre solo ensuciaba el registro; el mismo error en los dibujos nuevos cerró el
  juego en una de dos corridas. La tabla ya tiene todos los nombres, y no compila si falta uno (2026-12-27).
- **Abrir un menú, el mapa o la mira frenaba el juego 0,3 s** en X11 (hasta 1,7 s): con la ventana del monitor oculta, lo normal,
  esos cuadros igual pasaban por ella y X11 retenía el primero. Ahora se dibujan en una imagen nuestra (`frame_own`, device.c).
  48 aperturas y cierres: 9 cuadros retenidos antes, ninguno ahora. Caso nuevo `menu-hitch`; pasan los 26 casos con menús y
  ventana. Medido solo con NVIDIA en X11; no en Windows ni en Steam Frame (2026-12-27).
- **La mira tras una traba, otra vez**: una traba mientras giraba la hacía parecer guardada por un cuadro; la vista se tomaba de
  nuevo desde la mira a medio girar (4,4 grados corrida) y lo girado no se le restaba a la vista. El tiempo se cuenta en cuadros del
  juego y se da por guardada a los 15. Caso `scope-stall`: diez paradas, y la vista al guardarla (2026-12-27).
- **Unido Savage Wind 0.7.3** (`test` hasta bcb17bc). Su oclusión ambiental a media resolución y sus rayos de luz se hacen para
  cada ojo con la cámara propia de ese ojo. Windows: una compilación VR nunca arranca un `SW Update.exe` viejo de Savage Wind.
- **La mira con el juego trabado al abrirse**: frenado 1,3 s en ocho momentos de la apertura, termina a 0,0-0,4 grados de donde
  mira el jugador (el código viejo: 48 grados corrida, una de las ocho). Caso nuevo `scope-stall`.
- **Velocidad** (3 vueltas cada una, Multiview): 188,0 cuadros por segundo del visor, antes 186,0; p95 de un par 5,8 ms, antes 6,0.
- **La suite entera: 107 de 109.** `frustum`: una nube sobre el lugar en una de sus tres corridas (ahora pide cielo despejado y la
  misma luz; pasó dos veces desde entonces). `cook`: A en la olla no empezó nada en cuatro intentos; **sin explicar**, 6 de 6 desde
  entonces con la misma compilación. La sospecha era un empujón perdido camino a la página de materiales, pero con uno menos
  igual cocina; ahora la prueba va a esa página en cada intento y guarda sus fotos. Unitarias: `test-two-button-rows` no enlazaba
  (de upstream; arreglado).
- **Los visores con los paneles girados (Pimax, Index; `FAKE_XR_CANT`), en Multiview, tenían las sombras en otro lugar en el ojo
  derecho**: las sombras de un cuadro del juego se hacen con la mirada del ojo izquierdo. Ahora los dos ojos miran hacia donde va
  la cabeza, cada uno con el campo que cubre su panel (antes 8 a 22% de diferencia de luz, ahora 0,0%). Además el frente de la
  cabeza era el del ojo izquierdo, corrido lo que gira el panel: ahora es el medio de los dos. Casos `canted` y `canted-stereo`;
  este último muestra también que la niebla lejana no depende del giro de la cabeza (BetterVR 1.0.3 arregló una que sí). En los
  demás visores no cambia nada.
- **Vista de espectador estable** (O27, Opciones > VR, apagada por defecto; BetterVR 1.0.3 tiene una): la imagen del monitor sigue
  la cabeza con 0,3 s de retraso, un recorte 18% más cerrado que se mueve contra el temblor. Un temblor de un grado queda en
  menos de 0,2; la inclinación queda.
- No visto en un visor. Las sombras de lámparas de 0.7.3 son trazado de rayos, apagado en VR; el desvanecido de la distancia Savage
  solo se ve con Opciones > VR > Rendimiento apagado (pone la distancia mínima en el visor): leído, no probado en VR.

## 2026-12-27 (el menú de runas volvía solo a las bombas)

- **El menú de runas, abierto con la mano izquierda en alto, volvía a la primera runa medio segundo después**: con el menú
  abierto Link no se dibuja, así que no se sabe qué tiene en las manos, y la guardia de la mano levantada lo tomaba por un sí,
  también sin escudo. Su ZL lleva la elección al principio de la fila. En un menú rápido ya no hay guardia con la mano; el
  gatillo izquierdo sigue igual. Caso nuevo `rune-stays` (el código viejo no lo pasa).
- La suite entera sobre la primera compilación de alpha 2026.12.27.1, 106 casos: pasaron 105; `camera-rune` falló por lo de
  arriba (en 2 de 4 corridas). Además empujaba el stick tanto que la fila seguía de a dos o tres runas: ahora de a una.
- **Dos pruebas que fallaban por el clima o por la respiración de Link**, en la segunda corrida entera: `taa-stereo` y
  `taa-multiview` comparaban una corrida bajo una nube con otra al sol (ahora las dos esperan el sol); `head-shadow-multiview`
  medía una sola imagen de una sombra que se mueve 20 filas con la respiración de Link (ahora la del medio de tres).
- Las otras de las seis fallas de esa corrida: `mirror-off` pedía, además de no espejar, una imagen igual de parecida (otra
  nube); `swing-element` pedía más pasto quemado del que un corte deja siempre; `scope-look` encontró una real: **la mira no
  llega a donde mira el jugador si el juego se traba al abrirla** (2,3 s, 4,5 grados). Arreglada para la próxima versión.
- **Alpha 2026.12.27.1 salió sin su zip de Windows**: un `#include` dentro de `#ifdef __linux__` (Xarishark lo había visto, pull
  request 4) y una variable llamada `far`, una macro de `windows.h`. 2026.12.27.2 es igual con las dos cosas arregladas. Caso
  nuevo `windows-syntax`: todos los fuentes leídos por un compilador para Windows, desde Linux, en 3 segundos.
- **Windows: un `SW Update.exe` que quedó en la carpeta de un Savage Wind sobre el que se descomprimió el zip de VR no se
  arranca nunca** (ni búsqueda, ni actualización, ni recuperación): habría vuelto a poner Savage Wind. Lo encontró el pull
  request 3 de sandymac; el cambio es propio. Revisado en los objetos de un compilador cruzado (los de VR ya no lo nombran),
  no se corrió en Windows.

## 2026-12-26 (las espadas elementales y las varas mágicas hacen su magia con el gesto; la mira y la runa Cámara se abren hacia donde mirás y se apuntan; escala de render sobre 100% en Multiview; capturas 15 veces más rápidas)

- **Un brazo colgaba al costado de Link durante un cuadro, suelto de su control, más o menos uno de cada cien cuadros**: el
  juego calcula sus modelos en varios hilos, y las mangas y guantes calculados mientras se resolvía el brazo lo encontraban sin
  resolver o a medio escribir. Link, lo que viste y lo que tiene en las manos se calculan ahora de a uno
  (`SAVAGEWIND_VR_SKEL_LOCK=0`: como antes). En 1218 cuadros seguidos con la cabeza y las manos quietas: 11 así antes, ninguno
  ahora. Caso nuevo `arm-steady`. Lo encontró `mv-vectors`, cuyos vectores demasiado largos eran de ese brazo; esa prueba además
  contaba, con la cabeza girando, lo que dibuja un solo ojo, y ya no. Sin ver en un visor.
- **La pantalla de título decía "Savage Wind alpha"**: dice "BOTW VR alpha" y la fecha de la versión (pull request 5, de sandymac,
  probado en un Steam Frame; acá, en la imagen que va al visor, con fake_xr).
- **Link visto de atrás en los ojos durante un cuadro, cada tanto, al abrir el mapa**: el mapa aparecía en la mitad del cuadro,
  una de sus cámaras era la del juego, y el hilo que presenta todavía tenía "en el mundo" como respuesta. Ese cuadro no se
  muestra; el visor conserva el anterior (`SAVAGEWIND_VR_WORLD_HOLD=0`: como antes). Es raro: se vio en una de tres corridas
  de `map-close-stereo`, y con el arreglo se atajó uno en 99 aperturas (sin él no apareció ninguno en otras 99).
- La suite entera, 105 casos: pasaron 101. `map-close-stereo` llevó al cuadro de arriba; `bow-multishot` tensaba a horas fijas,
  que caían en pausas del juego, y ahora apunta a 45 grados, donde la guía entra en la imagen del ojo; `arm-rig` repite el
  giro de la muñeca si Link se mueve en el medio; `mv-vectors` era el brazo de arriba.
- **Una franja de cielo más azul, de borde recto, en el 12% izquierdo del ojo izquierdo, en Estéreo**: el velo de los haces de
  luz se dibuja sobre láminas de aire tan anchas como una vista con el eje en el medio, y la del ojo está descentrada. Ahora
  las láminas siguen el campo del ojo. En Multiview no se vio ninguna. `SAVAGEWIND_VR_SLICE_FIX=0`: como antes. Caso
  `air-slices`. No visto en un visor.
- **La pantalla virtual aparecía por un cuadro, cada tanto, en las escenas del comienzo**: el juego no había puesto cámara para
  ese cuadro. El visor conserva la imagen anterior, hasta tres cuadros seguidos (`SAVAGEWIND_VR_WORLD_HOLD=0`: como antes). Con
  el arreglo, ninguno en seis grabaciones; sin él, en dos de cuatro. El caso `events` ahora mira todos los cuadros, no muestras.
- **En primera persona el piso nadaba al girar la cabeza**: el ojo se mantenía 22 cm adelante de la cabeza de Link hacia donde
  mira el jugador, así que girar la cabeza también lo llevaba de costado, 6 cm por 15 grados, además del movimiento real que ya
  da el visor. Lo cercano se corría hasta un grado. Ahora el ojo queda quieto y el cuerpo dibujado de Link se pone detrás. Con
  un giro de 15 grados el mundo se corre 0,0 grados de mediana (antes de 0,1 a 0,5). Al trepar, nadar, montar o planear, donde
  el cuerpo no se gira, el ojo acompaña recién pasados los 60 grados. `SAVAGEWIND_VR_EYE_STILL=0`: como antes. No visto en un
  visor.
- **El carcaj y la tableta sheikah no giraban con el cuerpo de Link**: con la cabeza girada quedaban en el aire.
- **Dentro de una Bestia Divina el paisaje de afuera se dibujaba desde otro lugar, y la vista podía girarse sola** (árboles
  flotando en el cielo de Vah Ruta; de 90 a 180 grados después de un tirón de un cuarto de segundo). Ahí el juego arma otras dos
  cámaras a partir de la nuestra, una en el espacio del paisaje y otra 500 m detrás; cada una se tomaba por la de Link y
  recibía otra vez su vista, unas 12000 veces por minuto, contra 1 a 3 ahora. Se dejan como las hace el juego.
  `SAVAGEWIND_VR_OUTER_CAMERA=0`: como antes. No visto en un visor.
- "El mundo que se mueve con la cabeza dentro de una Bestia Divina" de BetterVR 1.0.3 llevó a las tres de arriba. Caso
  `world-still`: las cuatro Bestias y la Meseta.
- La suite entera, entonces de 103 casos, pasó 101: `events` falló por el destello de arriba, y `depth-multiview` comparaba una
  corrida al sol con otra nublada (ahora las dos al mediodía y despejadas).
- **El gesto de soltar no soltaba nada desde el 2026-12-10** (también en la versión publicada 2026.12.10.2): Savage Wind 0.7.2
  pasó el soltar del menú rápido de Y a X, con Y para ordenar, y el gesto seguía apretando Y. Ahora aprieta X, y la
  compilación falla si los dos se vuelven a separar. Lo encontró un test que no estaba en ninguna suite: caso `drop`.
- **En Multiview un fuego casi no iluminaba el piso a su alrededor, y lo iluminado cambiaba al inclinar la cabeza**: cabeza
  abajo, el interior de la olla de encima. La iluminación calcula el lugar de cada píxel con su profundidad y el centro de la
  vista, que la función del juego que arma esas constantes (main+0x1238e6c) leía de su propia proyección: 0, cuando el campo
  de los ojos está descentrado. Cada punto quedaba corrido 0,4 m a 3 m en fake_xr. Las dos lecturas ahora dan el centro del
  campo (sitios `view_offset_ctx` y `view_offset_scene`: hay que regenerar el código del juego). Piso junto al fuego, rojo
  menos azul: 49 -> 139 derecho; interior de la olla cabeza abajo: 160 -> 12. Reemplaza el arreglo del 2026-11-27, que
  corregía el bloque al enlazarlo y solo en Estéreo (`SAVAGEWIND_VR_RAY_FIX`, eliminada). `SAVAGEWIND_VR_LIGHT_OFFSET=0`: como
  antes. Casos `fire-ground` y `fire-ground-stereo`. Sin ver en un visor.
- **Las llamas quedan verticales en el mundo con la cabeza inclinada 45 grados**: el arreglo de partículas de BetterVR 1.0.3 no
  hace falta para el fuego. La niebla lejana no se revisó.
- **Tests desactualizados**: 21 tests de VR no estaban en ninguna suite y 11 fallaban.
  Diez estaban desactualizados; `drop` había encontrado una falla real. Ahora son casos.
- **Los menús rápidos se abren sobre el mundo en 3D**, como BetterVR 1.0.3 (implementación propia). El juego no dibuja la
  escena con uno abierto, solo una copia plana y borrosa de la ventana, que hasta ahora iba a la pantalla virtual. Los ojos
  conservan sus últimas imágenes del mundo, nítidas, con profundidad y quietas en su lugar al girar la cabeza, y el menú solo
  flota adelante, donde se abrió. El mundo es una imagen fija: girando mucho se ve su borde. En Multiview y en Estéreo.
  `SAVAGEWIND_VR_QUICK_3D=0`: como antes. Casos `quickmenu-world` y `quickmenu-world-stereo`. Sin ver en un visor.
- **Al abrir un menú aparecía por un cuadro la ventana entre barras, con HUD y todo, en los ojos**: un cuadro de juego dibujado
  cuando el juego ya había salido no tenía imagen de los ojos y usaba la de la ventana. Ahora no se muestra.
- **Las flechas que quedan, junto a la mano del arco** (el contador 3D de BetterVR 1.0.3, propio), en el color del tipo, en rojo
  sin ninguna, con el arco en la mano en primera persona. Se leen del inventario; el mismo número que el HUD del juego.
  `SAVAGEWIND_VR_ARROW_COUNT=0`: no se muestra. Caso `arrow-count`. Sin ver en un visor.
- **La lista de capas del visor tenía lugar para seis**: la guía de los lugares del cuerpo siempre visible, con la viñeta y el
  HUD, se pasaba y escribía sobre otra memoria. Ahora entran todas.
- Pruebas: tres que pedían Multiview (`parry`, `scope-look`, `camera-rune`) corrían en Mono, porque ganaba el valor por defecto
  del lanzador; ahora gana el modo pedido. `scope-look` y `supersample` fallaron una vez cada una por la propia prueba (una lectura
  vacía; medir con la luz todavía subiendo). `ladder-real` falló una vez y no volvió a fallar; la causa no se conoce.
- **Las espadas de fuego, hielo y rayo solo cortaban al agitarlas con la mano**: el elemento salía, y la carga se gastaba,
  solo con los ataques del botón. La IA del arma busca un ataque antes de su paso de ataque, que es donde se arma el gesto, y
  el juego lo borra al final de cada cuadro. Ahora el gesto se le muestra a la IA ahí, una vez por golpe y desde un tajo de
  verdad (6 rad/s): 1000 de los 4000 de carga por tajo, igual que el ataque del juego, y nada por la vuelta a guardia. Sitio
  nuevo `weapon_mode_reset` (hay que regenerar el código del juego). `SAVAGEWIND_VR_SWING_ELEMENT=0`: como antes. Caso `swing-element`: el
  pasto quemado y la carga comparada con el ataque del juego. Sin ver en un visor.
- **Las varas mágicas lanzan al agitarlas, y hacia donde mirás.** Solo lanzaba el botón de ataque, con la animación de Link por
  encima del brazo del jugador, y el hechizo salía hacia donde mira Link: a un costado con la cabeza girada. Ahora un tajo le
  muestra a la IA de la vara un ataque al final del cuadro, como con las espadas pero en el modo en que ella lanza, así que
  el hechizo sale sin ningún ataque de Link; uno por tajo, 100 de los 400 de carga como con el botón, y nada por la vuelta.
  El hechizo, también el del botón, se gira hacia la vista, arriba y abajo incluidos (sitio nuevo `magic_aim`: hay que
  regenerar el código del juego). `SAVAGEWIND_VR_SWING_ROD=0`: el gesto solo golpea. Caso `swing-rod` (vara de fuego y vara
  meteoro, la cabeza 40 grados al costado); las otras cuatro varas también pasan, corridas una vez. Sin ver en un visor.
- **La antorcha funciona con la mano, ahora con prueba** (`torch-fire`; el juego no cambió): la punta puesta en el fuego de
  la olla de una posta la enciende, sigue encendida tras un teletransporte, y agitada en el pasto alto lo quema (del 32 al
  41 % del pasto de adelante negro, menos del 1 % antes). `--off`, sin acercarla al fuego, falla.
- **La prueba del arco miraba el tiro equivocado** (`bow-multishot` y `mod-code` fallaron en la corrida entera: faltaba el
  arco de puntería). Sus manos siguen un guion por reloj, una vuelta cada 40 s; una ya había pasado antes de que el juego
  estuviera listo y dejó el arco en la mano, así que el gesto de la vuelta siguiente lo guardó. La puntería se dibujaba (1500
  píxeles en la vuelta anterior). Ahora la prueba toma una vuelta con el arco en la mano. El juego no cambió.
- **El stick derecho no podía apuntar la mira ni la runa Cámara.** Hacia arriba era el salto (X), que cierra la mira; hacia
  los lados era el giro por pasos. Mientras una está abierta en la pantalla virtual el stick la apunta, y al cerrarla no hay
  salto ni paso de giro hasta que el stick vuelve al centro.
- **Cubrirse levantando la mano nunca hacía la parada.** El empujón del escudo se miraba solo con el gatillo izquierdo apretado;
  con la mano levantada (Opciones > VR) no hacía nada. Ahora sí, una vez que la mano se quedó quieta arriba: levantarla y
  bajarla, que también son rápidos, no cuentan. La guardia se sostiene 0,25 s desde el empujón, porque el brazo estirado queda fuera
  del alcance de la mano levantada y A sola no es una parada. Caso nuevo `parry`. Sin ver en un visor.
- **El zoom y el autorretrato de la runa Cámara.** El zoom va en la cruceta, que ningún control de VR daba ahí, y el gatillo
  derecho, el ataque, cerraba la cámara; el autorretrato es X, el stick derecho hacia arriba, que quedó tomado por la
  puntería de arriba (nunca salió en una versión). Con la Cámara abierta el gatillo derecho acerca, el izquierdo aleja e Y da vuelta la
  cámara; sus carteles muestran esos botones. Desde la mira se abren el inventario y el mapa, y desde la Cámara el
  inventario y el álbum (X, lo propio del juego), como ya lo hacían. Caso `camera-rune`. Sin ver en un visor.
- **La mira y la runa Cámara se abren hacia donde mirás**, como BetterVR 1.0.3 (implementación propia): se abrían hacia donde
  apunta la cámara del juego, que ni la cabeza ni el giro por pasos mueven, hasta 180 grados aparte. Se giran con la propia
  entrada de cámara del juego en 0,1 s, y se sostienen mientras el juego levanta la mira 7 grados al abrirla; al cerrarla la
  vista queda como estaba, más lo que la giró el stick. `SAVAGEWIND_VR_SCOPE_LOOK=0`: como antes. Caso `scope-look`: cinco
  posiciones de la cabeza y la runa Cámara, 0,0 grados de error. Sin ver en un visor.
- **Escala de render sobre 100% en Multiview**: se promedia el área de cada píxel en los dos ojos, como en plano y en
  Stereo; era una sola muestra bilineal y el detalle lejano parpadeaba. El parpadeo del detalle más fino al moverse un quinto
  de píxel baja de 8-10 a 6-7 niveles de gris con 125% y 150%; cuesta 0,12 ms por cuadro en esta máquina (de 159 a 156 fps con
  150%). En vivo: `opt scene_area_down 0|1`. Caso `supersample`.
- **Comprar, comprobado (I07)**: el caso `shop` compra dos veces flechas de fuego en el mostrador de Kakariko con A: en la
  pantalla virtual, 20 rupias menos cada vez, y el mundo de vuelta hacia el mismo lado. Sin fallas. El comando `rupees`
  ahora lee la billetera al preguntarle.
- Las capturas de fake_xr leen la imagen desde memoria con caché del CPU: una toma tardaba 4,5 s y ahora 0,3.

## 2026-12-25 (Savage Wind b418bd1; ráfaga con el gesto; niebla, oclusión, debanding y contornos en Multiview; cinco pruebas que fallaban por azar)

- **En Multiview, el modo por defecto, el suelo no se fundía con lo que tiene encima.** Tablas y piedras con bordes duros
  sobre el pasto, tallos flotando sobre el borde pelado del terreno, y el agua baja dibujada distinta. Un dibujo que lee un destino atado a su propia pasada (la profundidad contra la que se prueba)
  recibía una vista de una capa, el shader de dos capas no la aceptaba y en su lugar iba una textura vacía: profundidad 0.
  Igual en los dos ojos, así que no lo vio ninguna prueba: comparaban ojo contra ojo. Ahora esas lecturas reciben las capas
  de los dos ojos, y las copias para GPUs sin lazos de lectura (AMD viejas, Intel) llevan también el derecho: con
  `SAVAGEWIND_VK_FEEDBACK_COPY=1` el suelo salía negro. `SAVAGEWIND_VR_MV_BOUND_READS=0`: como antes. Caso `modes-match`:
  Multiview contra Mono en Kakariko; difieren hasta 2% de los bloques de las tablas y 8% del borde de la orilla, y con la
  falla al menos 19% y 39%. Sin ver en un visor.
- **Cocinar, comprobado (I07)**: el caso `cook` toma cinco manzanas del inventario, camina hasta la olla de un establo y
  aprieta A; se ve en primera persona con la vista quieta, hasta la tarjeta del plato y de vuelta. Sin fallas.
- La cámara del ojo derecho sale de la del izquierdo en doble precisión y en un solo paso (`vr_sync.c` `eye_step`): con los
  ojos en un mismo lugar los 538 bloques de cámara de un cuadro son idénticos. `SAVAGEWIND_VR_SYNC_FLOAT=1`: como antes.
- **Guardar el arco sobre el hombro izquierdo devuelve el arma sobre la que se sacó (G15)**, como BetterVR 1.0.3.
  `SAVAGEWIND_VR_WEAPON_BACK=0`: apagado. Caso `weapon-back`.
- **Unido Savage Wind `test` hasta b418bd1** (FSR 4, menús rápidos con el mouse, líneas finas en TAA). Su TAA liviano
  guarda ahora las últimas 8 lumas de cada píxel en una imagen: acá cada ojo tiene la suya (casos `taa-stereo`,
  `taa-multiview`).
- **Ráfaga con el gesto (A11)**: la esquiva perfecta pide el botón de ataque, una vez para arrancar la ráfaga y otra por
  golpe, y un tajo ya no lo aprieta (A07): hacía falta Y. Mientras dura la cámara lenta de la esquiva un tajo lo aprieta, y
  las dos manos vibran al abrirse la ventana. El estado es el del juego (vr_skel.c `vr_player_flurry`).
  `SAVAGEWIND_VR_FLURRY_SWING=0`: apagado. Caso `flurry-swing`: un Moblin real fijado y el estado de la esquiva escrito en
  el jugador (un script no puede sincronizar el golpe del enemigo); el juego arranca su ráfaga y el tajo siguiente es el
  golpe siguiente. Con la opción apagada falla, como debe.
- **Niebla volumétrica, Oclusión ambiental más fina, Debanding y Contornos no hacían nada en Multiview (V20)**, el modo por
  defecto: el menú los aceptaba y en la escena de dos capas solo corrían el color y la nitidez. Ahora cada ojo los recibe
  con su profundidad y su cámara. Los filtros de pantalla quedan solo en la ventana del monitor.
- **Cómo se midió** (caso `scene-post-multiview`): entre dos tomas el mundo cambia mucho más que estos efectos, así que
  `SAVAGEWIND_VR_POST_EYES=1` se los da solo al ojo izquierdo y el derecho, en el mismo lugar, es ese mismo cuadro sin
  ellos. Niebla 0,23 niveles, oclusión 3,7, debanding 0,4, apagados 0,000; con los dos ojos, 0,000 de diferencia. Queda:
  con los ojos en un mismo punto no se distingue de quién es la cámara que usó el derecho; verlo en un visor.
- **Velocidad con todo apagado** (`bench.py`, Multiview, intercalado): 186,3 fps en el visor contra 186,7 antes (medianas de 7 corridas de cada una).
- **Al cerrar un menú la vista giraba de golpe uno o dos cuadros** (los dos modos estéreo, primera persona). En los
  primeros cuadros de vuelta el juego entrega una mezcla de su cámara y la nuestra (95% nuestra, después 99,8%); como no era
  igual a ninguna, se tomaba por la del juego y se le sumaban otra vez el giro de la cabeza y los giros que no se pasan a la
  vista (`c.turn`): 178 grados en el caso que lo mostró (`map-close-stereo`, un cierre de cada doce, un ojo para cada lado).
  Con el jugador girado 50 grados: 228 saltos en 30 cierres; ahora 0 (`vr_camera.c` `blended_view`, `blended_cameras` en
  el comando `vr`; `SAVAGEWIND_VR_BLENDED=0`: como antes). La cámara de la figura de Link del inventario, que se fija una
  vez más al cerrarse el menú, tampoco se toma ya por la del mundo. Casos `menu-heading-stereo` (0 en 10 cierres) y
  `menu-heading-multiview` (1 salto en 8 cierres sin el arreglo, 0 con él). Sin ver en un visor.
- **Magnesis: el giro de la muñeca ya no escribe en un objeto que desapareció**: el hilo que lo escribe vuelve a mirar el
  cuerpo antes de cada escritura y se detiene 50 ms después del último cuadro que lo pidió. Encontrado leyendo el código
  (BetterVR 1.0.3 arregló un crash parecido); acá no se vio ningún crash, y no se probó que el objeto desaparezca en medio
  de un giro. Pasan `magnesis-spin` y `magnesis-spin-stuck`.
- **Pruebas que fallaban por azar**, corregidas: la sombra de una nube entre dos tomas (`colour-in-headset` repite la
  ronda), una antorcha que ve un solo ojo y brilla sobre el borde (`fire-light-stereo` deja afuera los bordes; sin el arreglo
  de V19 sigue dando 40%, límite 4), el último cuadro del menú (`eyes-stereo`), el enemigo fuera de la vista
  (`flurry-swing`); clima y hora fijos (`colour-in-headset`, `body-walk`), rondas repetidas si
  el arma quedó guardada o no salió flecha (`attack-no-anim`, `gyro-aim`), `mod-code` corre su mod dentro de la suite.

## 2026-12-18 (vectores de movimiento por objeto de Multiview para el TAA; B14 a 90 Hz; un cuadro de la cámara del juego después del mapa; controles Pico y Cosmos; un giroscopio que mecía la vista; parches de código de mods en VR; una charla en la pantalla desde que empieza)

- **Multiview no tenía vectores de movimiento de sus objetos**: con Opciones > VR > Rendimiento apagado (TAA en el
  visor), la gente, los animales y el cuerpo de Link recibían sólo el movimiento de la cámara, así que todo lo que se
  movía se emborronaba. Dos fallas: sus pasadas dejaban afuera el target de movimiento, y la historia de los vectores
  (`mvec.c`) nunca encontraba el cuadro anterior - un cuadro de multiview son dos presents y el anterior se buscaba un
  present atrás, donde no se dibuja nada (0% de los draws emparejados; ahora 99,4%, 11-13% dibujados con movimiento).
- **Ahora**: cada pasada multiview dibuja un target de movimiento de dos capas (una por ojo); los programas de
  movimiento conservan la clave multiview del draw. La historia guarda las constantes del juego, la cámara del ojo
  izquierdo, así que la posición anterior del ojo derecho es la del izquierdo llevada al clip space del derecho:
  `P_R V_R V_L^-1 P_L^-1` (`vr_sync_eye_clip`), guardada en los primeros bytes del slot de historia
  (`mvec_set_eye_clip`) y aplicada en el vertex shader de movimiento cuando `gl_ViewIndex == 1`.
- **Casos nuevos `mv-vectors` y `mv-vectors-one-eye`** (`tools/vr/test_vr_mv_vectors.py`): Multiview con Rendimiento
  apagado en Kakariko al mediodía (gente caminando), mirando hacia abajo al cuerpo de Link, y Hateno, tres cuadros cada
  uno; se leen las dos capas. Ahora: vectores de objetos en 8-35% de la imagen de cada ojo, las cantidades de los ojos a
  menos de 0,4% y sus vectores a 0,0003-0,0014 (NDC); con los ojos en un mismo lugar (`--ipd 0`) iguales en los dos (a
  lo sumo 0,00025). El build sin el arreglo de la historia: 0,000% en todos los cuadros (falla).
- **Herramienta**: `SAVAGEWIND_VR_MV_VECTORS=<archivo>` (builds de VR): cuando aparece el archivo, el target de
  movimiento de dos capas del cuadro siguiente se lee después de sus pasadas de escena en `<archivo>.txt` (cuánto se
  escribió por ojo, largo medio, cuán separados). `SAVAGEWIND_VR_MV_DIFF` no sirve para esto: sus lecturas después de
  cada pasada dejan sin emparejar los draws de ese cuadro, así que sus vectores son todos cero.
- **Velocidad** (`bench.py --ab 3`, Multiview en Kakariko): Rendimiento encendido (el default, SMAA, sin vectores)
  216,0 contra 218,2 fps en el visor antes (ruido: las corridas pareadas a 0,2-2,2); Rendimiento apagado 180,4 contra
  192,2 (-6%: el costo de los vectores, como lo paga Estéreo).
- **Las pasadas mixtas de 64x64 no son una falla**: el único target de reflejos cúbico toma prestada la profundidad
  de escena por ojo como profundidad auxiliar; ahí no se dibuja nada por ojo.
- **B14 al ritmo de un visor**: `test_vr_body_run.py` con `FAKE_XR_HZ=90` pasa con la partida del claymore y con el
  equipo propio de la partida 100% (0 cuadros sin girar); caso nuevo `body-run-gear-90`.
- También corridos: `test_vr_taa.py --mode multiview` (pasa), tests unitarios 61/61, el build plano.
- **Al cerrar el mapa: un cuadro de la cámara del propio juego en un ojo** (Stereo; ambos ojos en Multiview). En la
  suite completa `eyes-stereo` falló en `after_minus_0` (88% distinto: el ojo izquierdo veía a Link de espaldas, el
  derecho en primera persona), una de cada dos corridas. El juego pone su cámara tres veces por cuadro; en el primer
  cuadro después del mapa, el mapa seguía arriba en las dos primeras (quedaban como las del juego: tercera persona) y ya
  no en la tercera (la nuestra), así que el cuadro contaba como juego y iba al ojo izquierdo. 5 de 7 cierres tenían uno;
  el test sólo veía los que caían en su captura. Ahora `vr_world_view` vuelve de la pantalla virtual al mundo sólo
  entre cuadros: un cuadro que empezó en la pantalla se queda ahí (`SAVAGEWIND_VR_WORLD_LATCH=0`: como antes). Si
  alguna vez se manda uno así queda en el log ("a frame with the game's camera in it went to the eyes") y
  `test_vr_menu_flicker.py` los cuenta. Caso nuevo `map-close-stereo` (seis cierres del mapa): sin el cambio 6 cuadros
  así y 2 vistos separados (falla); con él 0.
- **Dos fallas de tests que mostró la suite**: `mv-layers` leía el ack de fake_xr a mitad de escritura (sus bytes en
  cero en el sistema de archivos del HDD): fake_xr ahora lo escribe aparte y lo renombra encima, y los tests saltean uno
  ilegible. `ride-swim`: el caballo salvaje, montado en los Picos Gemelos, corrió al río mientras Link lo calmaba:
  Link salió nadando (flags 410), o quedó parado en el agua honda sin caminar ni galopar (0,02 m, 0,21 m). Ahora la
  parte del caballo se repite una vez cuando falla cualquier cosa de ella, y la salida de cada corrida queda en
  `build/vr/play_horse.out.txt`.
- **Los controles Pico y Vive Cosmos no tenían asignaciones en un runtime que los conoce**: sus perfiles necesitan
  `XR_BD_controller_interaction` y `XR_HTC_vive_cosmos_controller_interaction`, que el juego nunca activaba; un runtime
  rechaza un perfil con su extensión apagada. Ahora el juego las activa cuando el runtime las ofrece
  (`SAVAGEWIND_VR_CONTROLLER_EXTS=0`: no, como antes). fake_xr ahora comprueba cada asignación sugerida contra las rutas
  de la especificación para nueve perfiles y rechaza el perfil de una extensión sin ella (`FAKE_XR_CONTROLLER_EXTS=0`:
  no ofrecidas). Caso nuevo `controllers` (`tools/vr/test_vr_controllers.py`): ofrecidas, los nueve aceptados; no
  ofrecidas, los tres quedan afuera y el resto se acepta. Con el lado del juego apagado falla (tres rechazados). Sus
  botones todavía no se prueban (C29: P).
- **El cuadro que retiene el pestillo tampoco se muestra**: en la pantalla virtual era la cámara propia del juego por
  un cuadro entre el mapa y el juego (`after_minus_0` de `eyes-mono`, la batería después del pestillo: la captura cayó
  en él). Ahora el visor conserva la imagen anterior (`SAVAGEWIND_VR_WORLD_HOLD=0`: se muestra, para comparar).
- **El giroscopio de un control movía la vista al apuntar**: con un joystick, un servidor DSU o los sensores propios de
  una portátil dando movimiento, el apuntado por movimiento del juego giraba su cámara de apuntar, y VR arma la vista
  con esa cámara: tensando el arco, el mundo se mecía 13-30 grados de un lado a otro con el giroscopio (nuevo
  `tools/vr/fake_dsu.py`, un servidor DSU que oscila 120 grados/s cada 2 s). En VR el giroscopio ya no apunta
  (`source` de `motion.c`: el control virtual, quieto, salvo en un aparato de santuario, cuya inclinación no es la
  vista); `SAVAGEWIND_VR_GYRO_AIM=1`: como antes. Caso nuevo `gyro-aim` (`test_vr_gyro_aim.py`): la vista se mueve 0,0
  grados al tensar; con el comportamiento viejo 19,4 (falla).
- **Revisado, nada que arreglar**: (1) "el rumbo de Link deriva entre `goto`s" (`test_vr_climb.py`): en campo abierto
  camina exactamente hacia donde apunta la cabeza, 8 `goto`s en Multiview y en Estéreo (180,0 +- 0,1 grados); la deriva
  eran sus caminatas hacia la pared terminando escalando (flags 0x90), que el `goto` siguiente no cortaba, con la cámara
  de escalar girando sola. (2) El debounce del stick derecho en los menús solo toca el stick de un joystick: los
  controles de VR se aplican después. (3) Setup precompila solo las variantes planas, así que su "saltear el pipeline
  en el que murió el driver" nunca ve los de VR; desde una caché nueva hecha por Setup (49 s) Multiview armó 1660
  pipelines jugando contra 1015 de Mono, con los mismos congelamientos (cargando). (4) El release aarch64 de VR instala
  su propio qemu.
- **Una charla mostraba la imagen de los ojos hasta que se dibujaba su cuadro de diálogo**: VR lleva una charla a la
  pantalla virtual al empezar (antes del primer dibujo del cuadro: cambiar cuando ya dibuja perdía el texto y las
  opciones, 2026-11-24), pero solo para eventos cuyo nombre empieza con `Npc_`; el del pintor de Kakariko es
  `NPC_artist_009`, que pasaba a la pantalla tarde, por "a dialogue". Ahora cualquiera de los dos
  (`SAVAGEWIND_VR_NPC_CASE=0`: como antes). Caso nuevo `talk` (`test_vr_talk.py`, I07): Link camina hasta el pintor
  con el stick, la A del control: la primera línea de VR de la charla es la pantalla virtual, solo capas quad
  (1374x772) mientras dura, A hasta el final (4 veces) y vuelve el mundo; la regla vieja falla. La suite suma también
  `events` (`test_vr_events.py`, que no estaba): cada modo de eventos y uno retenido a 30 fps como la entrada del
  Maestro Kohga, en la pantalla a 30 cuadros por segundo (E05). Anotado, todavía no es un bug: los viajeros del camino
  (`Npc_TripMaster_00`, `Npc_Road_002`) caminan, así que empezar a hablarles es cuestión de suerte, y una charla no
  terminó en 60 toques de A (probablemente una pregunta repetida; para mirar en el visor).
- **Mods en VR (sección 3 de STATUS)**: los parches de código de un mod (SWMM+ convierte un `.pchtxt` / `.ips` en
  `savagewind-code/<mod>/patches.txt`) hacen que las funciones que cambian se traduzcan de nuevo al iniciar, y los
  cambios de VR al juego son sitios de hook dentro de las funciones del juego: caso nuevo `mod-code`
  (`test_vr_mod_code.py`), que instala un mod que reescribe una instrucción de la función donde se dispara una flecha
  y corre el test del arco con él: la función corre desde la biblioteca del mod y la flecha sigue volando hacia donde
  apunta la mano (-53 grados, la cabeza en 0). Un cambio sobre el propio sitio del hook se deja afuera (queda el de
  Savage Wind); sin los sitios en la función reconstruida (`SAVAGEWIND_CODEMODS_NO_SITES=1`, desarrollo) la flecha
  vuela hacia donde mira la cabeza y el caso falla. Mods de archivos: un mod que reemplaza el pack `Bootup` del idioma
  deja los consejos de carga del juego (queda en el log); el resto de VR dibuja encima de los archivos del juego. El
  caso propio de SWMM+ (`swmm`) pasa; los formularios de issues ya mandan los problemas solo-con-mods a SWMM+.

## 2026-12-17 (los ojos de Multiview distintos tras teletransportes: la copia de sombra del sol por ojo, constantes de cámara viejas)

- **La entrada del 2026-12-15 estaba mal**: la forma 4 de xlate_lean (NO_TINT) no separaba los ojos; la falla aparecía
  en uno de cada seis arranques (cada "pasa" del bisecado fue suerte). Los builds de VR vuelven a usar todas las formas
  (xlate_lean 127).
- **La causa**: la copia de sombra del sol, de 448x448 y tres capas (R16), a veces queda marcada como de la cámara y se
  hace por ojo. El `shadow_twin_layer` de upstream refrescaba entonces su gemela de profundidad con los números de capa
  del juego (la capa L es la 2L + ojo en una imagen por ojo), así que la gemela guardaba cascadas viejas: los rayos de
  luz, el terreno lejano y el cielo distintos entre los ojos (los rayos, 4-153%). La máscara de la gemela ahora cubre
  las capas de los dos ojos y `cascade_clear_all` no toca las imágenes por ojo. `SAVAGEWIND_VR_MV_FORCE=448x448` hace
  la copia por ojo en cada arranque, así la falla ya no depende de la suerte.
- **Los rayos de luz usaban la cámara del ojo izquierdo en los dos ojos**: sus constantes (la proyección y después la
  vista inversa) quedaban en la caché por dirección de `sync_cam_buf` después de que `UpdateUniformBuffer` las cambiara,
  y `vr_sync_patch_any` buscaba los registros solo por la vista. La entrada de la caché ahora se compara con las
  actualizaciones más nuevas; los registros también se encuentran por la vista inversa, y una proyección en las cuatro
  filas anteriores pasa a ser la del ojo derecho.
- **Velocidad**: el arreglo de los rayos y el de set_reuse (abajo) al principio le costaban a multiview un 8% (220,9 a 203,4 fps del visor,
  `bench.py --ab 3`): cada actualización rehacía un set con los bloques de los ojos, y cada bloque escrito de nuevo se
  volvía a buscar bajo el lock de los cuadros. El set ahora sigue los rangos de la tabla de multiview, y la búsqueda
  guarda su copia de los registros hasta que se hace uno nuevo: 220,3 contra 222,4 antes (ruido).
- **opt set_reuse**: un descriptor set con las copias de constantes de los ojos se conservaba después de que una
  actualización las cambiara (sus copias nunca le decían al memo qué actualizaciones las tocan); ahora cualquier
  actualización lo rehace.
- **Caso nuevo `mv-layers`** (`tools/vr/test_vr_mv_layers.py`): Multiview con los ojos a 0 m y el mismo campo, la copia
  de sombra forzada por ojo, dos vueltas por Kakariko (mediodía, una noche de lluvia) y el Castillo de Hyrule; compara
  las imágenes de los rayos, los bloques de cámara, los desenfoques y las imágenes de los ojos. El build anterior: 18
  fallas; ahora pasa (rayos a lo sumo 0,27% distintos, 95 de 95 bloques de cámara con la del ojo, las imágenes a
  0,00-0,07 de 255).
- **Herramientas**: `SAVAGEWIND_VR_MV_DIFF=<archivo>` (builds de VR): cuando aparece el archivo, las pasadas del cuadro
  siguiente se comparan ojo contra ojo, objetivo por objetivo (y draw por draw para los objetivos de ancho
  `SAVAGEWIND_VR_MV_DIFF_W`: constantes, texturas, shaders) en `<archivo>.txt`. fake_xr `FAKE_XR_FOV_SYM=1`: los dos ojos
  con el mismo campo simétrico. validate.py `--only`, `--no-menus`. `swing-hits` cuenta los pasos del sensor
  (`swing_sensor_steps`): leyendo cada 0,2 s se perdía el corte en una de cada cuatro corridas.
- El acantilado de Kakariko en y 90 (una mancha abajo a la izquierda distinta entre los ojos) se tomó por ruido de sombras
  del juego. No lo era (2026-12-25: en Multiview faltaba la capa del terreno que se funde con los objetos).

## 2026-12-15, de noche (la suite completa del merge: una forma de traducción separaba los ojos de Multiview; el test del caballo)

- **Los ojos de Multiview distintos desde el merge**: `eyes-multiview` (los ojos a 0 m) encontró 0,9-4,7% de la imagen
  distinta entre los ojos en ocho corridas, una mancha suave sobre el terreno lejano y el cielo, contra 0,00% en el build
  anterior. Bisecado con los interruptores de upstream (`SAVAGEWIND_OPT_OFF`): todos apagados, 0,4%; el culpable
  `xlate_lean`, su forma 4 (MAXWELL_LEAN_NO_TINT: sin el código del tinte por draw en los shaders de fragmento); sin las
  formas 8, 32 o 1 + 64 seguía fallando (readback_keep apagado solo pasó una vez, de casualidad). Los builds de VR ahora
  usan xlate_lean 123 por defecto (el resto de las formas sigue): 0,32% y 0,98% en dos corridas. Por qué la falta del
  tinte separa los ojos todavía no lo encontré (`SAVAGEWIND_OPT_ON=xlate_lean=127` lo vuelve a poner para investigarlo).
- **ride-swim**: cada corrida monta otro caballo salvaje en otro terreno: el mismo stick hizo caminar a uno 4,5 m en 3 s
  y a otro 27,7 m, y Link a pie caminó igual en los dos builds (15,6 contra 15,7 m): los umbrales eran 10 m y 10 m, ahora
  2 m caminando y 3 m espoleado (un caballo quieto, 0,01 m, sigue fallando), y el freno se sostiene 1,5 s (con 0,8 uno
  seguía a 1,9 m/s).
- **Corridas viejas borradas**: el disco se llenó (89 GB de carpetas de tests viejas); regress.py deja las tres corridas
  más nuevas junto a su `--out` (`SAVAGEWIND_REGRESS_KEEP`).

## 2026-12-15, a la noche (rama test de Savage Wind hasta 5ea9bbe integrada; pasan todos los tests unitarios)

- **Merge**: 12 commits más de `upstream/test` (hasta 5ea9bbe: cuelgues en AMD, Intel y viaje rápido, precompilación de
  shaders sin tirones, el hilo de render, el despachador y el generador de código de la Steam Deck, parches de código
  .pchtxt/.ips, búsqueda en ajustes, Equip Set), 9 conflictos (docs/vr/UPSTREAMS.es.md). El código del juego se
  regeneró; con -j32 clang se cayó en tres archivos generados (memoria), con -j12 compilaron. Las filas de la página VR
  están en la nueva búsqueda de ajustes de la pantalla de inicio (en el juego son las Opciones > VR del juego).
- **La suite rápida**: 36 de 39; `eyes-stereo` (la primera imagen después del menú -, una vez) y `fire-light-stereo`
  (conocido) pasaron al repetirlos; `magnesis-spin` había agarrado una placa de hierro grande, que no gira con el giro
  (su peso o una restricción; el giro la soltó como debe): el test ahora prueba otra vez desde un paso al costado
  cuando pasa eso.
- **Pasan todos los objetivos `test-*` (61; fallaban 18, igual en main)**: los tests que enlazan SDL3 lo toman de DEPS
  (`TEST_SDL`: suponían un SDL3 del sistema; se corren con LD_LIBRARY_PATH=$DEPS/lib, un rpath se rompe con un espacio
  en la ruta); stubs propios de BOTW VR para lo que los tests no enlazan (`rt_mirror` en ocho, `control_settings_live`,
  el reloj del vigilante de ajustes en vivo); `test-two-button-rows` encuentra imgui; `gen_collectibles.py` lee las
  unidades Static del campo principal desde Pack/TitleBG.pack como el runtime (un RomFS extraído las tiene solo ahí:
  encontraba 7 Koroks de 900); `test-sw-update` avisa que es solo de Windows en otros sistemas. `test-cli` (compila el
  juego entero antes): su script contra el binario ya compilado, 0 fallas.

## 2026-12-15, más tarde todavía (Magnesis: la muñeca gira el objeto sostenido, U08)

- **U08 hecho**: con algo sostenido por Magnesis, apretar el grip de la mano principal lo gira como gira la mano
  (GetMagnesisHeldBodySpin de BetterVR: una velocidad angular hacia la rotación del momento del grip por el giro de la
  mano desde entonces, 15 por radián de atraso, a lo sumo 20 rad/s); al soltarlo queda como se dejó mientras Magnesis lo
  sostenga (librado al juego, volvía al cuarto de vuelta más cercano al del agarre). `SAVAGEWIND_VR_MAGNESIS_SPIN=0`:
  apagado. `vr` da magnesis_body_yaw y magnesis_spin_rate.
- **Cómo** (docs/vr/re-notes.md): el cuerpo sostenido desde la acción (+0x250, +0x48, +0x190: el RigidBody de ksys,
  comprobado con el user data de su hkpRigidBody), su rotación desde el movimiento del hkpRigidBody, la velocidad
  angular en el accesor de movimiento del RigidBody (+0x140) desde un hilo propio cada 100 us mientras gira o sostiene:
  escrita una vez por cuadro desde el hilo del juego siempre quedaba pisada antes de que Havok la tomara. El hilo para
  en cuanto Magnesis suelta o el cuerpo deja de comprobarse.
- **Herramientas**: `mem find hkt:` (transformaciones de Havok cerca de un punto) y `mem find near:` (floats seguidos).
- **Test** `tools/vr/test_vr_magnesis_spin.py` (caso `magnesis-spin`): la caja de hierro agarrada, la mano girada 60
  grados con el grip apretado: la caja gira 60,0; soltado el grip y la mano de vuelta: queda (0,0). Con 30 y 45 igual.
  `--no-spin` es el control negativo (falla: 0,0).
- **La foca de arena (P15, en parte)**: el bit 1 << 17 de los flags de movimiento (IS_RIDING_SAND_SEAL de BetterVR) se
  lee como `seal`: sobre una foca, el grip lejos de los slots ya no agarra (A haría saltar a Link; BetterVR cuenta la
  foca como montar ahí), y no se aplica ningún control del caballo. `test_vr_gestures` (188 comprobaciones; sin el
  cambio fallan 2). La vista sobre la foca sigue la cabeza de Link como en todos lados. No se vio en el juego: las
  focas las pone la ubicación automática del juego, nunca en un lugar fijo al que un test pueda ir.
- **Objetos que no giran** (una puerta, un bloque que se desliza: BetterVR los saltea por un flag del gestor de
  Magnesis que acá no encontré): el giro se rinde con un objeto que no se acerca a un giro de más de 20 grados pedido
  durante 0,6 s, hasta el próximo agarre (caso `magnesis-spin-stuck`: `SAVAGEWIND_VR_SPIN_DRY=1` pide el giro y no
  escribe nada).
- **Queda**: el visor.

## 2026-12-15, más tarde (B08 arreglado: la sombra conserva la cabeza con las opciones de vista de los materiales)

- **Hallazgo** (un solo arranque, los bytes de la cabeza escritos a mano con `mem write` y capturas entre medio, en el
  campo al mediodía): la tabla en +0x58 de la unidad tiene las opciones de cada material para dos vistas, 12 bytes cada
  una; el byte 0 vale 0x09 y **el bit 0 de la vista 0 pone al material en las pasadas de la cámara**. Apagado para la
  cara, la cabeza, los ojos, las pestañas y los materiales del pelo, la cabeza no se dibuja en ningún ojo (en Stereo ni
  en Multiview) y la pasada del sol la sigue teniendo: la sombra conserva la cabeza. El bit 3, o el byte de la vista 1,
  no cambiaron nada; los interruptores de las formas (+0x30, +0x33) ya no se tocan (`SAVAGEWIND_VR_HEAD_SWITCHES`
  1|2|3 los vuelve a usar para comparar, 0 no oculta nada).
- **`vr head shown` dejaba la cabeza oculta**: con la vía de los materiales sin usar, lo apagado se restauraba solo
  al ocultar. Ahora se restaura siempre que esa vía no se usa, así que el cambio en vivo funciona (y un test puede
  comparar en un arranque). Una unidad liberada y vuelta a crear en la misma dirección empieza de cero (se compara su
  +0x58).
- **Las bolsas del cinturón** ya no se ocultan con el pelo (un modelo de armadura `_Extra_` lleva las dos cosas; se
  saltean los `Mt_Pouch*`).
- **Test** `test_vr_head_shadow.py` reescrito a un solo arranque: materiales, mostrada, aplastada y materiales otra vez
  con `vr head`, cada captura esperando al sol (hasta cuatro intentos; una vez quedó una nube aun con `weather clear`).
  Bajo el ojo cuenta los colores del pelo (oculta 0,00%, dibujada 11-21%, el contorno de +0x30 1,0%: la pose de reposo
  mueve la cabeza entre capturas y las comparaciones píxel a píxel fallaban); la parte más alta de la sombra a menos de
  40 filas de la de la captura mostrada (aplastada: más de 50 por debajo). Casos de la suite `head-shadow` y
  `head-shadow-multiview`; `--switches 0` y `--switches 3` son los controles negativos (fallan).

## 2026-12-15 (rama test de Savage Wind hasta 3bdeeaa integrada; la sombra de B08 no tenía cabeza)

- **Merge**: `upstream/test` de Savage Wind hasta 3bdeeaa (0.7.2: arreglos de tirones en diálogos y en discos rígidos,
  Mundo espejado, mods de código, `rt_game_dir`, la compuerta de pipelines `cache_gate`, avisos de logros sin overlay,
  más distancia de dibujo en Savage), 24 archivos en conflicto, resueltos en `merge-sw-3bdeeaa`. Las imágenes de post
  de VR siguen en 38-50 y las del espejo pasaron a 51-57; la imagen 5 de la generación de cuadros es de VR, la 6/7 del
  espejo. Compila VR y plano (`vr_sync_mode` protegido con SW_VR).
- **Mundo espejado apagado en VR**: `rt_mirror()` da falso en VR sin importar el ajuste (cada ojo espejado invierte el
  paralaje y se pelea con la pose de la cabeza y las manos); la fila no aparece en Opciones dentro del visor. Test
  `tools/vr/test_vr_mirror_off.py` (caso `mirror-off`): cada ojo antes y después de `set mirrored_world 1` se parece a
  sí mismo y no a sí mismo espejado (correlación). Los mods de código (`exefs/subsdk*`) cargan en VR con una nota en el
  log; la suite corre con `SAVAGEWIND_NO_CODE_MODS=1`.
- **La suite sobre el merge**: 45 de 47. `depth-multiview` pasó al repetirlo (su referencia Stereo dio 24% y después
  7,8%, ya conocido). `head-shadow` falló dos veces y, mirado de cerca, pasaba por casualidad: **la sombra de B08 no
  tenía cabeza**, también en main. Los interruptores de la forma en +0x30 y +0x33 se habían tomado por los de las dos
  vistas; de a uno, +0x33 solo deja la sombra sin cabeza y +0x30 solo conserva la cabeza en la sombra pero deja el
  contorno de la cabeza bajo el ojo con los colores de la túnica (con +0x33 va una pasada de profundidad de la
  cámara). Quedan los dos en cero (nada bajo el ojo) y B08 figura en parte en FEATURES;
  `SAVAGEWIND_VR_HEAD_SWITCHES 1|2|3` los elige para comparar y `SAVAGEWIND_VR_TRACE_HEAD` registra las formas
  ocultas (entre ellas las bolsas del cinturón de Link, de un modelo `_Extra_`: a revisar).
- **head-shadow reescrito**: el clima fijo en despejado (en un arranque una nube tapó el sol y no hubo sombra), la
  parte más alta de la sombra medida sobre la imagen difuminada (mostrada 125-144, aplastada 207-270, con el
  interruptor de la sombra conservado 154-161: `--switches 1` es el control positivo de esa medida), la cabeza no
  dibujada bajo el ojo como antes; la cabeza de la sombra se informa y se exige solo con `--want-shadow`. El contorno
  que deja +0x30 solo bajo el ojo se vio en las capturas: entre arranques la pose de reposo de Link y la luz cambian más
  que él, así que ninguna medida lo detectó de forma fiable. El cambio en vivo `vr head` no cambia nada en pantalla (a revisar).
- **Queda**: la sombra de B08 (hecha más tarde el mismo día, arriba); builds de Windows y Steam Frame del merge; prueba con el visor.

## 2026-12-14 (tres verificaciones más por IA: roomscale contra una roca, la vista con el menú rápido, el planeador)

- **Roomscale contra una roca (K07)**: `tools/vr/test_vr_roomscale_wall.py` (escrito el 2026-12-12, corrido ahora): un
  paso de 50 cm en lo abierto mueve a Link 0,53 m; un paso de 60 cm contra la roca delante del comienzo de la Meseta lo
  mueve 0 m, el roomscale se rinde y el ojo vuelve a 0,18 m de su cabeza. Con roomscale apagado (control negativo)
  fallan 3 de 4 chequeos. En la suite (`roomscale-wall`). El arranque de los tests ahora reintenta una respuesta cortada
  (antes fallaba y dejaba el juego corriendo: `stop_game` ahora mata el proceso solo si falla matar el grupo).
- **Un menú rápido no gira la vista (C35)**: `vr` da `view_yaw` (el rumbo con que se dibuja la vista).
  `tools/vr/test_vr_quickmenu_view.py` abre el menú de armas (el grip sobre el hombro derecho), elige con el stick
  derecho y suelta el grip con el stick todavía empujado, como elige un jugador: el juego gira su cámara 178 grados y
  la vista se queda en 0. Con `SAVAGEWIND_VR_KEEP_VIEW=0` la vista termina 27 grados corrida (control negativo; soltar
  primero el stick no mostraba el bug). El mismo empuje sin menú gira la vista 112 grados (control positivo). En la
  suite (`quickmenu-view`).
- **El planeador (I06)**: `tools/vr/test_vr_glide.py` en el Dominio Zora, 40 m arriba: el salto del esquema Quest (stick
  derecho arriba) lo abre (flags 1 << 15), baja a 3,1 m/s, el stick izquierdo lo lleva 15 m en 2 s, el ojo a 0,28 m de
  su cabeza. Sin salto aterriza y el test falla. `play_water.py` apretaba B (cancelar): por eso su planeador no siempre
  abría. En la suite (`glide`).

## 2026-12-12 (el hilo que traduce +5%; Multiview por defecto; la profundidad de los ojos en Multiview; renderizado foveado; modo foto)

- **Escaleras sobre una escalera real (C34)**: la colocación del mapa (Map/MainField/*_Dynamic.smubin, leída con el
  lector BYML del conversor de partidas) tiene escaleras: las de los fuertes bokoblin a la orilla del río están en el
  agua (Link nada ahí), las de las Tierras altas Gerudo en tierra. `tools/vr/test_vr_ladder_real.py` pone a Link a
  1,5 m de una (-1583,6, 143,1, 2381,7), gira la cabeza hacia ella y lo sube con el stick, después gira la cabeza 0 /
  90 / -90 / 180 grados y empuja adelante. Sin el giro del stick de BetterVR sube 3,5 m en 2 s cada vez: acá el juego
  lee el stick respecto de Link en la escalera. Con el giro (encendido hasta ahora) no subía nada mirando 90 grados al
  costado. El giro queda apagado por defecto (`SAVAGEWIND_VR_LADDER=1`: encendido); la prueba está en la suite
  (`ladder-real`). (`look` no dirige la marcha en primera persona: la vista descuenta los giros rápidos de la cámara del
  juego; la dirige la cabeza.)

- **Multiview +18% (166,9 -> 196,5 fps en el visor)**: perfilado, el hilo que traduce de Multiview gastaba ~12% en
  copiar y rellenar con ceros el bloque de constantes por ojo (cb3): las 64 filas de cámara del ojo derecho iban
  después de todo el bloque declarado (4032 filas en uno indexado dinámicamente) y el hueco se rellenaba cada vez -
  1,3 GB por segundo contra 75 MB de datos del juego. Ahora las filas del ojo derecho van primero y los bytes del juego
  después (translate.c cbuf_ref, exec.c cbuf_info), armado directo en la memoria transitoria, con el rango terminando
  en los bytes del juego (una lectura más allá da 0 por el acceso robusto, como en el camino de un solo ojo). La
  búsqueda de filas de cámara saltea las filas que no tienen norma 1. Igualdad de ojos, ojos separados,
  eyes-multiview, manos, tercera persona, profundidad: sin cambios. Escribir el diseño viejo en el lugar (sin la
  segunda copia) no ganaba nada: el costo era el relleno. Las búsquedas del parche (4-5% cada una) son lecturas de
  memoria, no comparaciones: un filtro más barato no cambió nada y quedó afuera.

- **El hilo que traduce, perfilado en Linux** (`perf record` sobre el juego en Estéreo, fake_xr): el hilo ocupado ~97%,
  el límite. ~5% se iba en preguntar, casi en cada draw, si el visor muestra el juego (`vr_world_view`: recorría las
  pantallas, el evento y la pausa del juego cada vez, más una lectura del reloj), desde el salto del destello del sol
  (preguntado antes de comparar los hashes de shader), el campo de los ojos en las constantes, `vr_sync_mode` en cada
  comando de una lista y la llamada del censo de sync. Ahora: la respuesta se guarda 32 preguntas dentro de un cuadro
  presentado por hilo, los hashes primero, el modo una vez por lista, el censo solo con su variable. **Estéreo 116,7 ->
  122,5 fps en el visor** (4 rondas intercaladas, Meseta de los Albores, el preset Rendimiento). Lo que queda es plano:
  el bucle de comandos (~10%), `draw_` (~15%), descriptor sets, constant buffers; la espera activa de 60 us del grabador
  es el ajuste de upstream.
- **Multiview es la elección de Automático** (165,9 fps en el visor contra 122,5 de Estéreo): estaba frenado desde un
  reporte en el visor (2026-11-25: humo, suelo, un marcador en un solo ojo) que las pruebas de igualdad de ojos, con los
  ojos a 0 m, no podían volver a ver. `tools/vr/test_vr_eye_shift.py` (caso `eyes-apart-multiview`) mira con los ojos
  separados: en un mismo arranque se captura la cabeza en A, después corrida a la derecha una IPD (B: su ojo izquierdo
  donde estaba el derecho de A), y de nuevo en A (C). El ojo derecho de A contra el izquierdo de B, menos el derecho de
  A contra el derecho de C (lo que se movió en esos segundos: agua, hojas), muestra cualquier cosa que un ojo haya
  dibujado desde el lugar del otro. Kakariko, cuatro direcciones, el 60% de arriba de la imagen (las manos de Link,
  abajo, siguen a la cabeza con su propio retardo): Multiview 1,8, -0,6, 0,2, -0,7% por encima del tiempo; Estéreo
  igual. La IPD sola cambia 12-29% de la imagen, así que la prueba puede ver un pase así. Multiview ya no está detrás de
  Funciones experimentales; el texto de Renderizado en los 14 idiomas lo dice.
- **La profundidad de los ojos en Multiview (V15)**: `SAVAGEWIND_VR_DEPTH=1` hacía que Automático volviera a Estéreo.
  La profundidad de Multiview es por ojo (dos capas); sus candidatos quedaban afuera (`cam_best` toma imágenes de una
  capa) y el ojo derecho, el segundo present del cuadro, llegaba después de que se soltaran los candidatos. Ahora la capa
  del ojo presentado va a su swapchain de profundidad, la del derecho desde la profundidad guardada del par. fake_xr
  guarda la profundidad de cada vista en un `shot` (`<tag>_depth.pgm`, 16 bits) y la anota en el log;
  `tools/vr/test_vr_depth.py` (caso `depth-per-eye`): en Multiview y Estéreo los dos ojos reciben profundidad con el
  mundo (82%), la del derecho no es la del izquierdo y es la del izquierdo vista desde el derecho (en la grilla común de
  los campos: Multiview 15 pasos, Estéreo 12). Sigue apagada por defecto (Virtual Desktop perdía la GPU con ella).
- **Renderizado foveado (O07)**: Opciones > VR > Renderizado foveado (`vr_foveated`,
  `SAVAGEWIND_VR_FOVEATED=low|medium|high`, apagado por defecto, al reiniciar, 14 idiomas). El adjunto de
  VK_KHR_fragment_shading_rate dentro de las pasadas del juego: las pasadas de escena de los ojos a tamaño completo
  reciben un mapa de celdas de 16x16, 1x1 alrededor de donde cae el eje de cada ojo en su imagen (Estéreo: 0,62 / 0,38
  a lo ancho en fake_xr; el campo unión de Multiview: 0,50), 2x2 y 4x4 más afuera (Alto: 12 / 23 / 64%). Una capa por
  ojo; Multiview usa las dos. Todos los pipelines gráficos llevan el estado de tasa solo con la opción encendida, así
  que entonces los pipelines precompilados se compilan de nuevo. RTX 3090: con ojos de 1440 líneas no cambia nada (el
  límite es la CPU); a 2160 la GPU ocupada baja de 85,5% a 79% (Bajo) y 76,5% (Medio, Alto); a 3600 (limitado por GPU)
  13,7 -> 16,0 fps en el visor. `test_vr_foveated.py` (caso `foveated`): el borde de la imagen en bloques de 4x4 (el
  gradiente en los bordes de bloque 15 veces, en Estéreo mucho más), el centro igual que apagado, en Multiview y
  Estéreo. Opciones > VR > Funciones experimentales (ya no hay nada detrás) deja de mostrarse.
- **Modo foto en el visor (S11)**: la vista de la cámara libre llegaba a los ojos tal cual - sin seguimiento de la
  cabeza, la misma imagen en los dos ojos, primera persona activa. Ahora la cabeza se aplica sobre ella como sobre la
  cámara del juego en tercera persona (primera persona apagada mientras está activa). Comando `freecam on|off|toggle`;
  `tools/vr/test_vr_photo.py` (caso `photo-mode`): girar la cabeza 60 grados cambia el 92% de la imagen, los ojos
  difieren, primera persona vuelve después.
- **B07**: `tools/vr/test_vr_improvised.py` (caso `improvised-weapons`): una Antorcha (Weapon_Sword_043) y una Rama
  (044) equipadas con `save_equip.py`, sacadas con el agarre del hombro y blandidas con la mano: en la mano derecha, su
  sensor de ataque encendido solo durante el corte.
- **La suite con el nuevo modo por defecto**: 29 de 36 al principio. Las fallas eran de las pruebas: `throw`,
  `ride-swim` y `fire-light-stereo` fallan de vez en cuando también con el build de antes de hoy (el paso de un caballo
  salvaje; las antorchas de Lurelin en 4,1-4,4% contra un límite de 4%), `depth-multiview` pasó en una segunda corrida
  (su referencia de Estéreo se movió 8-24% entre corridas), los márgenes de `eyes-apart-multiview` estaban mal
  (diferencias del tiempo por debajo de cero; el mínimo de IPD) y están corregidos. `head-shadow` compara tres
  arranques y el pasto se mueve entre ellos más que la sombra de una cabeza: pasa y falla igual con el mismo build;
  `vr head shown|materials|squeeze` cambia el ocultamiento de la cabeza en vivo para compararlo en un solo arranque
  (pendiente: una medida que vea ahí la sombra de la cabeza).

## 2026-12-11 (cámara de tercera persona a través de paredes, P14; un intento con el hilo que traduce)

- **Cámara a través de paredes** (Opciones > VR, `vr_camera_through_walls`, `SAVAGEWIND_VR_CAMERA_THROUGH_WALLS=1`;
  apagada por defecto, 14 idiomas): el juego acerca su cámara por la línea hacia la cabeza de Link cuando algo está
  detrás; la cámara mantiene su distancia libre (la más larga sin acercar de los últimos 2 s, guardada mientras siga
  acercada) sobre la misma línea. No es de BetterVR (que saltea la colisión sólo en primera persona, por velocidad).
  La roca frente al inicio de la Meseta, la cabeza dada vuelta: los 6,0-6,7 m del juego pasaban a 1,86-2,07 m; con la
  opción 6,8 m (`tools/vr/test_vr_through_walls.py`, caso `through-walls`; `SAVAGEWIND_VR_TRACE_WALLS=1` lo registra).
- **Encontrado:** las variables de entorno de las opciones de VR leían "1" como apagado en cualquier interruptor no
  listado (suponen encendido por defecto): ahora están la Vista de espectador y ésta.
- **El hilo que traduce:** perfilado en Stereo (`bench/profile.py`): las zonas del propio perfilador sólo pesan mientras
  graba. Saltear el contador de ciclos en las zonas sin grabar no midió nada (118,6 contra 119,8 fps de visor, 3
  corridas cada uno): no se dejó.
- **Magnesis (U08):** `play_magnesis.py` ahora elige Magnesis siempre (la fila de runas desde su inicio, un empujón
  mueve dos lugares), agarra con A (el layout de Quest) y sigue la espada soltada por su objeto; el agarre en sí todavía
  no prendió (la espada quedó en pasto alto): el paso siguiente antes del giro con la muñeca.

## 2026-12-11 (la cabeza de Link conserva su sombra en primera persona, B08)

- **Encontrado en la Switch** (los comandos `mem` del control, fake_xr): el objeto que recibe `vr_skel_calc` para Link
  es la unidad de modelo del juego (vtable; el FMDL en +0xe0); sus formas de dibujo, una por material, están en +0x20
  (cantidad en +0x10), cada una con su envoltorio de material en +0x28 (FMAT en +0x10, el nombre en FMAT+0x10). Las de
  Link: Belt_A, Belt_C, Earring, Eyeball_L, Eyeball_R, Eyelashes, Face, Head, Lower_Skin, Underwear, Upper_Skin. El +0x58
  de la unidad tiene las opciones de vista de los materiales (11 x 2 vistas, 12 bytes cada una, bit 0 la pasada
  principal, como el layout de Wii U de BetterVR), pero limpiarlas no cambió nada por sí solo; los bytes +0x30 y +0x33
  de una forma son los interruptores de dibujo de sus dos vistas: en cero, la forma no se dibuja y la sombra de Link la
  sigue teniendo (la sombra va por otro lado).
- **Ahora:** en primera persona la cara, la cabeza (el pelo), los ojos y las pestañas se apagan (un casco: todas sus
  formas), en vez de aplastar los huesos de la cabeza, que se llevaba también la sombra; la tercera persona los
  devuelve (`head_by_materials`; `SAVAGEWIND_VR_HEAD_SHADOW=0`: los huesos aplastados). `vr` head_shapes_hidden los cuenta.
- **Test** `tools/vr/test_vr_head_shadow.py` (caso `head-shadow`): mirando abajo al mediodía, la imagen bajo el ojo como
  la de huesos aplastados (5,4 contra 29,7 con la cabeza visible) y más sombra adelante que aplastada (20,4% contra
  17,3%). Tercera persona, escalar, caminar, ataques y manos en movimiento siguen pasando.

## 2026-12-11 (vista de espectador; sombras una vez por par y Multiview investigados)

- **Vista de espectador (O08):** Opciones > VR > Vista de espectador (`vr_spectator`, `SAVAGEWIND_VR_SPECTATOR`; apagada
  por defecto): la ventana se muestra y se actualiza en juego (como `SAVAGEWIND_VR_MIRROR=1`) y `window_eye` copia la
  imagen sin HUD del ojo presentado (la del visor), su centro 16:9 en un recuadro 16:9 a lo ancho de la ventana, negro
  arriba y abajo. En los 14 idiomas. `tools/vr/test_vr_spectator.py` (caso `spectator`): ~120 frames por segundo
  dibujados así, ninguno al apagarla, recuadros 16:9 (ojo 1374x1440 -> 1374x772 en la ventana de 1374x1363). La imagen
  misma de la ventana no se puede capturar en juego (el comando `shot` guarda la imagen del juego); sigue el riesgo por
  el que el espejo era opcional (un present retenido por el sistema congelaba el visor, X11), así que la opción dice que
  se apague si el visor tironea.
- **Sombras del sol una vez por par (O13), investigado, no hecho:** volcados los buffers de constantes de un par
  (`SAVAGEWIND_VR_CBUF_DIFF`, `[cbuf-full]` ahora con el tamaño del destino): las pasadas de sombra (896x896) leen el
  bloque de cascada en el slot k=3, 256 bytes, uno por cascada; entre los ojos su traslación se mueve ~0,3 en espacio de
  recorte (cascada 0: -142,11 contra -142,42 a escala 0,185, ~1,7 unidades del mundo), por eso las sombras del ojo
  derecho se movían con los mapas del izquierdo. Las pasadas de iluminación no tienen esas filas tal cual (ninguna
  coincidencia exacta en los otros bloques del frame derecho: están combinadas con la cámara), así que reemplazar los
  bloques no alcanza: el arreglo es que el ajuste de cascadas del juego use la cámara izquierda del par en el frame
  derecho (ingeniería inversa), por ~4% de fps.
- **Multiview contra Stereo con los ojos separados:** un test que capturaba los dos modos en los mismos lugares con
  separación real no pudo compararlos: el rumbo de la cámara del juego cambia entre arranques (y el campo de Multiview
  es simétrico), izquierdo contra izquierdo ya difería 46-87%. Fuera de la suite; primero necesita fijar el rumbo por
  comando.

## 2026-12-11 (ray tracing y generación de frames medidos en VR; SWMM+ testeado)

- **Ray tracing en Stereo** (`SAVAGEWIND_RT=1`, `bench/validate.py`, siete lugares, ojos a 0 m): los ojos coinciden
  (peor captura 3,5%, como el 3,0% del propio Stereo), pero **40 fps de visor contra 123**: queda apagado en el visor (S17).
- **Generación de frames** (`SAVAGEWIND_VR_FG=1 SAVAGEWIND_FG=fsr3`): 176 "fps de visor" contra 123, los ojos coinciden
  en `validate.py` y `test_vr_stereo_sync.py` - pero cada frame generado cierra un frame de OpenXR con las imágenes de
  ojo del último frame real (`vk_frame_end` -> `vr_frame_record` -> `vk_vr_images`): el visor nunca recibe una imagen
  interpolada, sólo repeticiones, y el runtime reproyecta por su cuenta. Queda apagada (S05). Una de verdad necesitaría
  FSR 3 por ojo con la historia de cada ojo, y sólo sirve por debajo de la frecuencia del visor.
- **SWMM+** (`tools/vr/test_vr_swmm.py`, en la suite como `swmm`): la pregunta de SWMM+ de la Configuración escribe el
  settings.yml de SWMM+ con el ejecutable de BOTW VR y lo arranca; el Launch de SWMM+ (`SWMM_LAUNCHED=1`) entra directo
  al juego con "Abrir esta pantalla primero" encendido, y el visor recibe el mundo (483 frames en 2 s). 7 de 7 (S18).
- **Encontrado en el camino:** `tools/venv` había entrado a git como symlink en el merge de 0.7.2 (`git add -A tools`),
  lo que dejó el venv de `main` apuntándose a sí mismo al mover `main`; sacado de git, `.gitignore` cubre también un
  link, venv rehecho. La biblioteca de código del juego de `main` también era la de antes del merge (`make gen` otra vez).

## 2026-12-10 (publicada alpha 2026.12.10.2)

- **Publicada** [alpha 2026.12.10.2](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.10.2): la
  primera sobre Savage Wind 0.7.1 / 0.7.2, y la primera con AppImages firmados (`<AppImage>.sig`; el de x86_64
  verificado con la clave del build: `openssl` "Verified OK"). Zip de Windows, AppImages x86_64 y Steam Frame aarch64.
- **Antes:** suite de regresión 27 de 27 (todos los modos) sobre el build mergeado; los Tests de CI fallaron en
  `i18n_check`: el turco, un idioma que agregó upstream, no tenía ninguno de los 180 textos de BOTW VR, y la línea nueva
  del botón de actualizar no tenía traducción: agregados, Tests en verde.
- **Sus notas:** el primer arranque vuelve a preparar el juego (generador nuevo) y se rehacen los shaders; en 28.4 o
  anterior no tocar ACTUALIZAR (#2); desde esta versión ACTUALIZAR instala sola la próxima versión de BOTW VR.

## 2026-12-10 (Savage Wind 0.7.1 y 0.7.2 mergeados en main)

- **Mergeado:** `main` en `merge-beta1` (2026.12.10.1 y lo posterior), después `upstream/test` (89 commits: 0.7.1 y
  los lotes 1-5 de 0.7.2), después `merge-beta1` en `main`. 24 + 37 archivos con conflictos; cómo se resolvió cada uno
  está en [UPSTREAMS.es.md](UPSTREAMS.es.md). VR mantiene su versión, su updater y su clave; el canal nightly de Savage
  Wind no se muestra en los builds de VR; la página VR pasó al id 40, las post images de VR después de las de GTAO.
- **Encontrado en el camino, probablemente los animales congelados (2026-11-24):** VR ocultaba el destello del sol
  poniendo en cero todas las consultas de oclusión; Savage Wind 0.7.1 encontró (#1361) que un sol "no visto" hace que
  los enemigos no persigan. Ahora sólo la del sol, informada como 1, como upstream. Falta confirmarlo en el visor.
- **Tests:** suite de regresión 27 de 27, todos los modos (`video-settings` falló primero: el preset Savage de Savage
  Wind 0.7.1 está a escala 100%, no 150%; el test ahora lee la del preset); tests unitarios de VR pasan; updater 27 de
  27. Una primera corrida se cortó al arrancar (`the game code has no address for byml_get_string`): la biblioteca de
  código del juego era la de antes del merge (`make` la volvió a enlazar); `make gen` y recompilar lo arreglaron - la
  pantalla de inicio de un jugador la regenera.
- **Queda:** un release (Windows y Steam Frame los compila sólo CI), un recorrido en el Quest 3.

## 2026-12-10 (Ajustes de video en el visor: un control automático)

- **`tools/vr/test_vr_video.py`** (Stereo, fake_xr, cada ajuste cambiado en vivo con `set`): Escala de render 150
  dibuja la escena a 1,5 veces la imagen del ojo (V09), Snapdragon GSR al 75% la dibuja más chica y la sube con
  `sgsr1`, con los ojos igual de distintos en brillo que sin él (V17), y los presets Potato y Savage se aplican (escala,
  upscaler, antialiasing) con la escena a la mitad y a 1,5 veces (S02). Los dos ojos capturados e iluminados en cada
  paso, ~250 cuadros de mundo por segundo. En la suite como `video-settings` (27 casos).
- **Lo que necesitó el test:** `vr` ahora dice `scene_per_mille` (el tamaño de la escena 3D contra la imagen final:
  escala de render dividida por el modo del upscaler); `set graphics_preset <nombre>` aplica un preset como la página
  de Opciones.
- **Encontrado al escribirlo:** con un upscaler, la Escala de render se multiplica con el modo del upscaler (GSR al 75%
  con Calidad: 50%); sin él, la Escala de render cambia sólo la escena 3D (el HUD sigue nítido). La "nitidez" de las
  imágenes no mide la escala: el supermuestreo la baja (menos aliasing) y el sharpening de Potato la sube.
- **Ayudante de capturas** `tools/vr/vr_shots.py` (los dos ojos con el `shot` de fake_xr, cada línea confirmada y cada
  archivo leído sólo cuando está completo): lo usan los tests de color y video; una corrida falló leyendo un archivo a
  medio escribir.

## 2026-12-10 (Actualizar instala los releases firmados de BOTW VR)

- **Clave de firma propia de BOTW VR** (ECDSA P-256, hecha con openssl): la mitad pública en
  `runtime/vr/botwvr_update_key.h`, la privada fuera del repositorio (en la máquina del mantenedor; entra como el
  secreto `BOTWVR_UPDATE_KEY`). Los builds de VR llevan sólo esta clave, no la de Savage Wind: un release de Savage
  Wind nunca puede pasar (issue #2, por partida doble).
- **`vr-release.yml`** firma cada AppImage con el secreto (`tools/sign_update.py`, sube `<AppImage>.sig` junto) y se
  detiene si el secreto no es la clave del build; sin el secreto avisa y el release sale sin firmar.
- **El AppImage:** un release con su `.sig` se descarga, se verifica (tamaño, el sha256 de GitHub, la firma), se
  arranca una vez (`--update-health`) y reemplaza al AppImage en uso, como hace Savage Wind; uno sin `.sig` (todos
  hasta 2026.12.10.1) sigue abriendo su página (`update_opens_page`). La dirección de descarga tiene que ser la de BOTW VR.
- **Tests:** `make test-update-appimage` 27 de 27 (nuevos: `vr_signed_release_installed`,
  `vr_signed_with_another_key_refused`); `make test-update-core` pasa; el binario de VR tiene la clave de BOTW VR y no
  la de Savage Wind.
- **Queda:** el secreto (lo carga el mantenedor), después un release firmado y una actualización desde él en un AppImage
  real. Windows: SW Update no está en el zip de VR.

## 2026-12-10 (Daltonismo en el visor; formularios de issues propios)

- **Daltonismo (Colour vision) nunca llegaba al visor (S07):** Accesibilidad > Daltonismo se aplica al presentar la
  imagen en la ventana (`vk_present_draw`, present_cvd.frag), pero los ojos toman la imagen del juego antes (la copia
  sin HUD y el HUD aparte, `vr_hud_prepare`): un jugador daltónico no tenía nada en VR. Ahora la misma matriz se
  aplica a la imagen de cada ojo y a la del HUD (`vr_colour_vision`, vr_cvd.frag; se conserva el alfa del HUD; lineal
  o sRGB según el formato), en imágenes propias (post images 46-48). Apagado (lo normal): no corre nada.
- **Test nuevo** `tools/vr/test_vr_colour.py` (Stereo, los dos ojos con el `shot` de fake_xr, esperando cada captura):
  Saturación -100 deja los dos ojos en gris (colorido 0,0 contra 78), volver a 0 lo recupera, tritanopía mueve los
  colores de los ojos 51 y 61 (el mundo solo: 3,4 y 3,7). Sin el arreglo: 3,5 y 2,6, FALLA (el control negativo). En
  la suite de regresión como `colour-in-headset` (26 casos). `colour_vision` y `colour_vision_strength` ahora se pueden
  cambiar en vivo con el `set` de control (no estaban en su tabla).
- **Formularios de issues propios de BOTW VR** (`.github/ISSUE_TEMPLATE`): el reporte de bug pide la versión de BOTW
  VR, el build (Windows, x86_64, Steam Frame), el visor y el runtime, Opciones > VR > Renderizado, primera o tercera
  persona, el ID de la feature y los mods; los bugs en plano van a Savage Wind. El pedido de feature remite primero a
  FEATURES y STATUS.
- **Revisados y pasados a un tamaño más:** O08 (vista de espectador) necesita la ventana presentada en juego, apagada
  porque los presents retenidos por el sistema congelaban el visor; H10 (marcadores a profundidad) necesita sacar los
  marcadores de la capa plana del HUD.
- **Queda:** la actualización instalada en el lugar necesita una clave de firma de BOTW VR (secreto de CI): lo decidís vos.

## 2026-12-10 (publicada alpha 2026.12.10.1)

- **Publicada** [alpha 2026.12.10.1](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.10.1): `BOTWVR_RELEASE` actualizado (149ef08), tag
  `vr-2026.12.10.1`, `vr-release.yml` corrido dos veces (x86_64 + Windows, aarch64): zip de Windows, AppImages x86_64
  y Steam Frame aarch64 (con `.zsync`). Notas: el aviso de la issue #2 para 28.4 y anteriores, novedades, qué probar.
  [Issue #2](https://github.com/guideahon/BOTW-VR-RECOMP/issues/2) cerrada.
- **Suite de regresión:** 22 de 25 la primera vez; `pair-anchor-stereo` y `body-walk-stereo` perdieron capturas y
  `eyes-stereo` corrió a 41 fps (mínimo 115) mientras otro programa usaba la GPU (un servidor de LLM). Con la GPU
  libre: 3 de 3, o sea 25 de 25. Debilidad del arnés: el `send()` de los tests espera 5 s la confirmación y sigue
  igual, así que con el juego lento el pedido de captura se pisa.
- **El updater con los datos reales** (los 28 releases reales, servidos localmente: se había agotado el límite sin
  autenticar de GitHub): con 28.4 instalada dice que está al día; con 26.2 ofrece 28.4 con el archivo y la página
  correctos y no instala; con 12.10.1 dice que está al día.

## 2026-12-10 (Actualizar dentro de la app ya no instala Savage Wind encima de BOTW VR, issue #2)

- **Por qué pasaba:** el AppImage consultaba los releases de Savage Wind (`REPO` en update_appimage.c) y los comparaba
  con la versión de BOTW VR, `alpha-2026.11.28.4`, que no es una versión de Savage Wind: una que no se puede leer cuenta
  como más vieja que cualquiera, así que todo release de Savage Wind parecía más nuevo y, firmado con la clave de
  Savage Wind (que el build trae), pasaba el control de seguridad y reemplazaba el AppImage de VR. Los builds de VR de
  Windows no traen SW Update: nunca les pasó.
- **Ahora (builds SW_VR):** el AppImage consulta sólo `guideahon/BOTW-VR-RECOMP`, toma sólo tags `vr-*`, compara el
  release propio de BOTW VR (`uc_vr_release_cmp`: `vr-2026.11.28.4` = `alpha-2026.11.28.4`, un `.N` que falta es 0) y
  necesita el archivo de su plataforma (`-x86_64.AppImage`, `-aarch64.AppImage`); ACTUALIZAR abre la página de ese
  release (`xdg-open`, `update_open_page`) y `appimage_install` se niega: los releases de BOTW VR no están firmados,
  así que no se instala nada solo. `savagewind update` dice "BOTW VR <release> is out" con la página. Los builds planos
  no cambian.
- **Pruebas:** `make test-update-core` (versiones y elección de BOTW VR; los releases de Savage Wind descartados, con el
  selector viejo como control negativo); `make test-update-appimage` con un build de VR de la herramienta, 25 de 25
  (nuevos: `vr_savage_wind_not_offered`, con el build plano ofreciéndolo como control negativo;
  `vr_own_release_shown_not_installed`). Esa suite no linkeaba desde 476b6ee (2026-11-11: `plat_exe_path`, `APPDIR`);
  arreglado en el test. El binario real compilado con VR sólo nombra el feed de BOTW VR; la consulta en vivo a GitHub
  quedó limitada por cuota en ese momento.
- **Falta:** los builds hasta 28.4 siguen con el bug (las notas del próximo release tienen que decirlo); instalar en el
  lugar necesita una clave de firma propia de BOTW VR (STATUS, falta implementar).

## 2026-12-10 (la documentación al día; lo que falta)

- **La tabla de features** tiene lo hecho del 2026-11-26 al 30 como filas: B12 (manos en movimiento en estéreo), B13
  (el cuerpo posado una vez por par), B14 (el equipo al correr), V19 (la luz de antorchas en los dos ojos), P16
  (tercera persona girada una vez), C36 (A en una pared), R08 (arcos de disparo múltiple), H13 (consejos de carga de
  VR), O25 (versión propia), O26 (el AppImage sin driver Vulkan); actualizadas H11 (la rueda de stamina), G13 (sin
  disco en la boca) y A07 (animación de ataque apagada). 203 filas.
- **STATUS** reescrito: dónde está el código (28.4 publicado, `main` adelante, `merge-beta1` aparte), lo hecho, y dos
  listas, **falta corregir** y **falta implementar** (por tamaño). **CHECKLIST**: qué probar en el próximo build.
- **Encontrado al revisar:** la actualización dentro de la app sigue bajando los releases de Savage Wind (`REPO` en
  update_appimage.c y windows_update.c, [issue #2](https://github.com/guideahon/BOTW-VR-RECOMP/issues/2)): primero en
  la lista a corregir; el checklist les dice a los testers que no la usen.

## 2026-11-29 (Savage Wind 0.7.0-beta.1 mergeado)

- **Savage Wind Beta 1 mergeado** (rama `merge-beta1`, sobre el trabajo sin commitear del día guardado como
  `wip-sessions-2026-11-29`): el trabajo de rendimiento (PGO reentrenado, código del juego en `-O2`, copias de constant
  buffers más rápidas), mods y SWMM+, logros, la nueva Configuración y menú F1, generación de frames DLSS, ray tracing
  y los arreglos. 36 archivos tuvieron conflictos; cómo se resolvió cada cosa y qué queda prendido o apagado en VR está
  en [UPSTREAMS.es.md](UPSTREAMS.es.md).
- **Apagado en el visor:** generación de frames, ray tracing y sus presets, el tope de 30 fps de F5; las Opciones del
  juego mantienen su propia pantalla (la página VR). Un aviso "Mods en VR" en la página de Mods.
- **Pruebas:** build x86_64 y código del juego regenerado (con el generador de Beta 1); 40 de los 49 grupos de tests
  unitarios pasan, y los 9 restantes fallan igual antes del merge (acá les faltan otras librerías o archivos);
  `test_bind_capture` corregido para la tecla de consola de Beta 1 (debajo de Esc; el test de upstream seguía diciendo
  F12). Tabla de opciones de lanzamiento regenerada. El runtime compila para aarch64 (fuentes C, compilador cruzado
  zig; la UI en C++ necesita un sysroot). Suite de regresión: ver abajo. Encontrado en el camino: las recompensas de
  logros de una partida completa (unos 17 cofres delante de Link) salían en cada corrida de test, porque cada una copia
  la partida de nuevo, y bajaban multiview de 167 a 122 fps del visor (`SAVAGEWIND_NO_ACH_REWARDS=1` ahora en los
  arneses de test: 166 fps con los logros activos). Un jugador las recibe una sola vez por partida.
- **`body-walk-stereo` era un test inestable, no una regresión:** en 6 corridas alternadas de cada lado, main también
  falló (una captura en 12,7 %, límite 12). Los ojos difieren en el pasto alto delante de Link, que se dobla a su
  alrededor medio paso aparte; su cuerpo coincide. Ahora la mediana de las capturas caminando tiene que quedar bajo
  12 % y cada captura bajo 18 % (Link posado en cada ojo, el bug que vigila: todas las capturas 19-34 %, mediana 22 %,
  se sigue detectando), Link tiene que haber caminado y la hora queda fija al mediodía (dos corridas de 14 caminaron hacia la sombra
  de la tarde y pasaban sin medir nada): pasan 8 de 8.
  `stamina-wheel` usaba solo la caja de la última captura: una carrera que terminaba en una ladera al sol sumaba el
  pasto al verde (falló una suite); ahora, la caja mediana de las capturas que encontraron la rueda. Suite completa
  después de ambos: 25 de 25. Las filas de ray
  tracing dicen que está apagado en VR en vez de "tu gráfica no lo soporta", y la estimación de VRAM del menú F1
  cuenta los dos ojos.
- **Falta:** una prueba de juego en el Quest 3; los builds de Windows y Steam Frame (solo en CI).

## 2026-11-29 (equipo que parpadea al correr, el disco de la boca, consejos de carga de RV)

- **Al correr, "aparecen y desaparecen las armas o el cuerpo de Link":** su cuerpo se gira hacia donde mira la cabeza, y
  cada modelo que lleva encima (armadura, las armas en la espalda) recibe el mismo giro si su raíz está a menos de
  0,25 m de uno de sus huesos (vr_skel.c `body_turn_other`). La raíz de un arma está a 0,1-0,33 m de su hueso más
  cercano (el escudo a 0,26, el arco a 0,33 con un mandoble en la espalda), y de vez en cuando se coloca desde sus
  huesos de un cuadro antes (la raíz de la armadura a 4,6 cm de la suya con los ~200 fps de fake_xr: lo que corre en un
  cuadro, hasta 0,2 m al ritmo de un visor). Contra esa única línea el escudo y el arco entraban y salían del giro cuadro
  a cuadro, saltando entre la dirección de su cuerpo y la del juego. Ahora la distancia es a un hueso donde está, donde
  estaba un cuadro antes o donde estará uno después; un modelo está sobre él a menos de 0,25 m como antes, o a menos de
  0,4 m tras 15 cuadros seguidos así de cerca (su propio equipo siempre lo está; el arma de un enemigo que lo ataca no, y
  girada alrededor de él saltaría), y una vez sobre él sigue mientras esté a menos de 0,6 m
  (`SAVAGEWIND_VR_BODY_OTHER_GATE=0`: la línea vieja; el campo `body_other_left` del comando `vr`). Descartado en el
  camino: el par de Stereo (la pose del cuadro izquierdo en los dos ojos se mantiene, también al esprintar), el culling
  del juego (lo que descartaba nunca estaba a la vista del ojo), el salto de job pushes de los actores.
  `tools/vr/test_vr_body_run.py` (esprint y carrera en diagonal, con `Weapon_Lsword_037` y `Weapon_Shield_022`
  equipados por `save_equip.py`, que ahora equipa cualquier arma o escudo): 856-1221 cuadros esprintando y 1223-1289 corriendo
  sin girar con la línea vieja (dos corridas), 0 ahora; caso de la suite `body-run-gear`. Con la espada y el escudo propios de la partida al 100% la línea
  vieja aguantaba al ritmo de fake_xr: lo que vio el tester necesita el del visor.
- **El círculo celeste en la boca** (la guía de los lugares del cuerpo, que aparece cuando una mano se acerca a uno) ya
  no está; el silbido (las dos manos en la boca y los dos gatillos, o los dos grips) sigue. `tools/vr/test_vr_slot_guide.py`:
  ningún disco de la guía llega a fake_xr en la boca (antes: 535 quads), el silbido (cruceta abajo) sigue llegando y el
  disco del hombro sigue apareciendo (el campo `slot_guide_mask` del comando `vr`); caso de la suite `no-mouth-disc`.
- **Consejos de carga de RV:** en RV los consejos de carga del juego (Tips/*.msbt salvo los de game over, en el
  Pack/Bootup_<idioma>.pack del idioma de texto) son los de BOTW VR: 16 consejos sobre los controles y gestos del visor
  (los de la Guía de controles), por turnos en lugar de los 165 del juego, en el idioma de texto del juego (13 idiomas,
  `runtime/ui/vr_tips.mm`; `vr_tips_patch` de fs.c rehace el archivo de mensajes al arrancar, 70 ms, y agranda su
  entrada en la ResourceSizeTable). `SAVAGEWIND_VR_TIPS=0`: los del juego. `tools/vr/test_vr_tips.py` relee el pack
  parcheado y toma la pantalla de la primera carga (miradas en español, japonés, tailandés y alemán); caso de la suite
  `vr-loading-tips`.

## 2026-11-28 (la rueda de stamina tapada por los íconos de los Elegidos)

- **La rueda de stamina en primera persona** iba al lugar de BetterVR (layout -482, +170), bajo los corazones; con una
  partida que ya liberó las Bestias Divinas ahí está la columna de habilidades de los Elegidos, y la rueda tapaba la
  Gracia de Mipha y su "×1" (captura de un tester, en Mono; pasa en todos los modos). Ahora va en -400, a la derecha de
  la columna. Caso nuevo de la suite: `stamina-wheel` (`tools/vr/test_vr_stamina.py`: Link corre y la rueda debe quedar
  arriba a la izquierda y a la derecha de los íconos; en -482 falla). `regress.py` corre el juego sin sonido
  (`SDL_AUDIO_DRIVER=dummy`): con el visor conectado la salida por defecto es la de WiVRn y el juego se quedaba esperando
  al arrancar.

## 2026-11-28 (el test del catálogo de AppImage)

- **"Could not find a single window on screen":** la máquina del test del catálogo de AppImage no tiene driver Vulkan,
  así que el programa se detiene al crear la ventana y muestra su cuadro de error; pero el cuadro X11 de SDL, con el
  locale UTF-8 del runner, nombra su ventana en texto "UTF-8", que el xdotool del catálogo (2016) no sabe leer: no
  contaba ninguna ventana. Reproducido en un runner de GitHub (`.github/workflows/catalog-test.yml`: `WM_NAME(UTF-8)`)
  y en un contenedor como él; un cuadro de error todo ASCII ahora se muestra con el locale C (su nombre en texto plano)
  y dice que no se encontró un driver Vulkan. `tools/linux/test_catalog_window.sh`: el AppImage de 26.2 falla, el nuevo
  muestra su ventana en 1 s.
- **28.1, todavía "ni una ventana":** su xdotool ya encontraba el cuadro, pero el catálogo después cuenta solo las
  ventanas que `xwininfo -tree` lista con clase, y el cuadro de mensaje X11 de SDL no pone WM_CLASS. Si todavía no hay
  ninguna ventana nuestra, ahora hay una simple (una superficie de ventana: sin Vulkan, sin GPU) debajo del cuadro, con
  la clase de SDL. Los dos tests del catálogo cuentan así también: 28.1 los falla (como en el catálogo), 28.2 los pasa;
  con Vulkan (lavapipe) la pantalla de inicio abre como antes.
- **28.2, "la captura muestra un mensaje de error":** el catálogo también lee su captura de pantalla, y la nuestra
  era el cuadro de error. El AppImage x86_64 ahora lleva el Vulkan por software de Mesa (lavapipe, el de Ubuntu 22.04,
  con LLVM y las bibliotecas que necesita: usr/lib/lavapipe, +46 MB); sin driver Vulkan el programa vuelve a arrancar
  una vez sobre él (device.c `software_vulkan_retry`: no se puede crear la ventana o la instancia, o ningún driver lista
  una GPU), y la pantalla de inicio abre con un aviso arriba de que el juego en sí necesita un driver
  (`SAVAGEWIND_NO_SOFTWARE_VULKAN=1`: el cuadro de error como antes). En el runner del catálogo: la pantalla de inicio
  en 1 s sobre llvmpipe; la RTX 3090 de esta PC se sigue eligiendo como antes. Acreditado en docs/third-party.md, la
  licencia de cada paquete en usr/lib/lavapipe/licenses/.
- **Información de actualización (28.4):** los AppImage llevan la de AppImageUpdate (`gh-releases-zsync`,
  `latest-all`: la release más nueva, pre-releases incluidas, como lo son todas hasta ahora) y cada release tiene el
  `.zsync` junto a su AppImage, así AppImageUpdate y similares descargan solo lo que cambió. El actualizador propio del
  programa no cambia.
- **El chequeo i18n del CI** fallaba desde 26.2: la línea de producto de los logs (`rt_product`) se leía como tres
  textos de menú; marcada `i18n-skip`.
- **Nombres:** los archivos de la release son `BOTW-VR-Recomp-<versión>-...` sin "Linux" (`-x86_64.AppImage`,
  `-SteamFrame-aarch64.AppImage`, `-Windows.zip`), y el archivo .desktop del AppImage dice BOTW VR Recomp: el nombre
  del proyecto, como el repositorio y el README, que el catálogo compara.

## 2026-11-27 (las otras flechas de los arcos múltiples; atacar con "cuatro brazos")

- **Las flechas extra de un arco de centaleón iban adonde miraba la cabeza** (la principal, por el arco): tienen su
  propio paso de disparo, main+0x92ce7c (los mismos FirstSpeed / TargetPos / IsShootByPlayer que la principal, con la
  dispersión en el objetivo). Un sitio nuevo después de su dirección (`arrow_aim_side`, main+0x92cfbc) les da el mismo
  giro que a la principal (de la puntería del juego a la de las manos), y la dispersión de 3° queda alrededor del arco.
  Arco de centaleón salvaje (Weapon_Bow_032), manos a -54°, cabeza a 0: antes -0,4 a -4°; ahora las cinco entre -49 y
  -53. `tools/vr/save_equip.py` arma un save con ese arco equipado; `test_vr_bow.py --others 2` revisa cada flecha; caso
  de regresión `bow-multishot`.
- **Al atacar, "como si Link tuviera 4 brazos":** el tajo además apretaba el ataque del juego, cuya animación movía el
  cuerpo y los hombros de Link debajo de los brazos que siguen a los controles. Opciones > VR > Los tajos hacen el ataque
  de Link ahora viene apagado, como BetterVR (el tajo pega con el sensor del arma; clave nueva `vr_swing_anim`, para no
  leer al revés un valor guardado). Las mangas y guantes se midieron sobre los brazos durante los ataques (1088
  mediciones, 0 desfasadas: no eran la causa). `test_vr_attack_arms.py` (`--swing-attack 1`: el control negativo); caso
  de regresión `attack-no-anim`.

- **Al caminar "titila todo el cuerpo" (Stereo):** cada ojo es un cuadro del juego medio paso aparte y los dos se dibujan
  desde el lugar del izquierdo, pero el cuadro derecho volvía a animar a Link: el torso, el cinturón y las piernas estaban
  en otro lugar en cada ojo, mientras los brazos (los controles, guardados una vez por par) coincidían. Ahora el cuadro
  izquierdo guarda los huesos de Link y de los modelos que lleva (armadura, armas) y el derecho del mismo par dibuja esos
  (vr_skel.c `pair_pose`; `SAVAGEWIND_VR_PAIR_POSE=0` lo apaga; `pair_poses_kept` en el comando `vr`).
  `test_vr_body_walk.py` (ojos a 0 m, mirando abajo, caminando): la parte de abajo distinta 19-34% -> 2-9% (el pasto y la
  luz; 1,6% quieto); caso de regresión `body-walk-stereo`.
- **La luz de una antorcha de un lado en un ojo y del otro en el otro (Stereo):** no era un parpadeo: cada ojo mantenía
  su propia luz captura tras captura (izquierdo contra izquierdo 0,5%, izquierdo contra derecho 4,7%, quieto en Kakariko
  de noche), y con campos simétricos (`SAVAGEWIND_VR_ASYMMETRIC=0`) los dos ojos eran una sola imagen (0,03%). Las luces
  locales (vertex shader 72cb759a00, un dibujo por luz) arman el rayo de vista de cada píxel con el campo en cb3 +0xd0
  (tan x, -tan y, centro x, centro y); el juego deja el centro en 0 y el campo de cada ojo está descentrado, así que la
  luz caía en otro lugar de la pantalla, para un lado en cada ojo. exec.c `cbuf_info` le da a ese bloque (reconocido por
  contenido) el centro del ojo, en menos sus tangentes (el signo medido contra la imagen simétrica). Kakariko de noche
  2,2-7,6% -> 0,5-1,2% entre los ojos, Lurelin 0,6-33% -> 0,4-2,3% (lo que queda, en los bordes, junto a la llama de una
  antorcha). `SAVAGEWIND_VR_RAY_FIX=0`: como lo hace el juego; `rays_fixed` en el comando `vr`; caso de regresión
  `fire-light-stereo`. Tampoco era el generador de números aleatorios (darle al cuadro derecho los del izquierdo,
  sead::Random::getU32 main+0xeb6e7c: probado, sin cambio, sacado).
- **"Con Rendimiento encendido el árbol de la prueba de trepar no está": no faltaba nada, fallaba la prueba.** Las fotos
  del lugar (fake_xr, cuatro lados, Rendimiento encendido y apagado, y con los árboles lejanos del terreno alejados con
  `SAVAGEWIND_TREE_NEAR=8`) muestran el mismo árbol y las mismas rocas, y lo que Link agarra ahí es una pared de roca,
  no el árbol. Diez caminatas con el mismo yaw de cabeza en una corrida: trepa 2 de 10 con Rendimiento encendido y 2 de
  10 apagado, en el mismo lugar (~-963 1884); su rumbo se corre decenas de grados de un `goto` al siguiente (aun fijando
  el yaw de la cámara con `goto swr:1 ... yaw=`), cada corrida distinto (el tiempo; lo más probable, los fps, que
  Rendimiento cambia: no medido). Los ocho yaws fijos de la prueba erraban la pared en corridas enteras, más seguido con
  Rendimiento encendido. Las bisecciones de la distancia de dibujado (`SAVAGEWIND_TRAVERSE_SCALE` 0,67, 0,75, 0,9, 1 y
  1,2 pasaron; `SAVAGEWIND_NEAR_MIN` 160-450 a veces sí y a veces no, 450 una vez cada cosa; el caso base pasó 1 de 2)
  solo movían esa probabilidad. Las distancias de recorrido que pasan por `rt_traverse_scale` ahí empiezan en 40 m (24 m
  en Potato), lejos de los 10 m de la prueba. `test_vr_climb.py` ahora empieza a 6 m de la parte alta de la pared
  (-958.5 233 1885.0) y la dirige: cada 0,4 s gira el yaw lo que sus últimos pasos se desviaron de la línea a la pared
  (desde el árbol esa línea cruzaba una roca de ~2 m a la que se subía antes de la muestra "trepando"; así, 6 de 6
  trepaban igual). Al primer intento siempre: Rendimiento encendido 4 de 4 (3 por `regress.py`), apagado 1 de 1; los
  ojos colgado y trepando, todos dentro de lo pedido (0,08 m sobre la cabeza, 0,09-0,15 m de ella). `climb-eye` vuelve a
  correr con Rendimiento encendido; la distancia de dibujado no cambia (no hay fps que medir).

## 2026-11-26 (el tester de 26.2: manos cruzadas al moverlas, rotación en tercera persona; los dos reproducidos y arreglados)

- **Manos cruzadas al moverlas (Estéreo, primera persona):** la cabeza se ubicaba una vez por par (2026-11-24), los
  controles en cada cuadro del juego. En un visor el cuadro del ojo derecho los ubica más tarde, y la predicción del
  runtime para el mismo instante de pantalla ya avanzó con tracking nuevo: las manos en movimiento se dibujaban en otro
  lugar en cada ojo. fake_xr daba la misma pose para el mismo instante, y las pruebas de manos medían un campo
  (tangentes hasta 0,6) en el que las manos, 25 cm debajo de los ojos, no estaban: las dos cosas lo escondían. Ahora el
  cuadro izquierdo del par ubica los controles y el derecho dibuja con esos (vr_camera.c `vr_pair_hand`; `pair_hands_kept`
  en el comando `vr`). `test_vr_hands_moving.py` (nuevo; `FAKE_XR_HAND_DRIFT` en fake_xr hace que una ubicación más
  tardía vea una pose más tardía, como un runtime): antes, las manos a 3-12 muestras entre ojos (hasta ~3,4°); después, 0.
  `test_vr_stereo_sync.py --walk` ahora pone las manos donde mide.
- **Rotación en tercera persona:** con la cabeza girada, el juego devuelve nuestra propia cámara con el punto "at" a
  otra distancia; no reconocida como nuestra, recibía de nuevo el giro de la cabeza: la vista alternaba entre la
  dirección del juego más el giro y más el doble, de cuadro a cuadro y de ojo a ojo, y el ojo derecho tomaba la doble
  del ancla del par. Las pruebas tenían la cabeza al frente (el doble de 0 es 0). La nuestra se reconoce ahora por el
  ojo y la dirección, contra las ocho últimas escritas: la vista fuera de "juego + cabeza" en el 22,3% de las
  actualizaciones antes, 0 después.
- **Escalada (P10):** el ojo quedaba 0,38 m sobre la cabeza de Link y 0,32 m atrás mientras colgaba del árbol del
  Plateau (`eye_above_head` / `eye_from_head_flat`, nuevos en el comando `vr`): se corría desde sus pies a altura de
  parado. Ahora desde el hueso de su cabeza, a 0,12 m de la pared: 0,08 m arriba, 0,10-0,14 m atrás (`test_vr_climb.py`).
- **A derecho en una pared (esquema Quest):** soltaba (la B del juego, esquema de BetterVR), así que "A Coger" en una
  manzana tiraba a Link del árbol; en el esquema Quest A sigue siendo A trepando, B suelta (`test_vr_gestures`, 180).
- **La suite de regresión** (`tools/vr/regress.py`, TESTING.es.md): cada prueba que encontró un error, antes de cada release.

## 2026-11-26 (Opciones > VR > Rendimiento; unos minutos por modo; el reporte del tester de 25.9 revisado)

`tools/vr/bench/quick.py`: un arranque por modo (~2 min, fake_xr, los ojos a 0 m): fps del visor, los dos ojos en dos
direcciones, girando y justo después de cerrar un menú. Cada cosa que cambian los "mods de rendimiento" (los packs de
Cemu; Savage Wind ya tiene los fps dinámicos de FPS++, framepace.c), sola en Stereo (base 104-106 fps, ruido +-3%):

| Opción | fps | Ganancia | Imagen |
|---|---|---|---|
| Distancia de dibujado Potato | 116 | +11% | igual de cerca; menos actores a lo lejos |
| SMAA en lugar de TAA | 111 | +6% | algo más de serrucho |
| Sin hierba | 112 | +7% (nada sobre las dos de arriba) | sin hierba: descartada |
| Sombras Potato | 103 | 0% | descartada |

**Opciones > VR > Rendimiento** (encendido por defecto, `vr_performance`, `SAVAGEWIND_VR_PERFORMANCE=0` lo apaga): en
el visor la distancia es Potato y TAA pasa a SMAA (draw_distance.c `level`, output_scale.c `rt_antialias`); lo de
Video no se toca. Con la configuración por defecto: Stereo 106,5 -> 133,6 fps del visor, Multiview 136 -> 169, Mono
185 -> 243; todos los chequeos pasan en cada uno (ojos iguales, girando, el menú).

El reporte del tester de 25.9: tercera persona, la vista contra la cámara del juego girando, en 25.9: ojo izquierdo
0,4° (máx. 1,6), derecho 1,6 (máx. 3,1); ahora izquierdo 0,0, derecho 0,8 (máx. 1,6) - el derecho dibujado con el
ancla del par, a propósito (los dos ojos desde un lugar: 0 px entre ellos girando y caminando, `test_vr_stereo_sync.py
--view third [--walk]`). Ojos después de cerrar el inventario (`test_vr_menu_flicker.py`): sin diferencia en Stereo
ni en 25.9 ni ahora; un parpadeo que necesite cuadros perdidos queda fuera de fake_xr: hacen falta el log del tester y
su modo de renderizado. Sync (el prototipo oculto) sigue dibujando los ojos distintos (9-14%, hasta 100% tras un menú).

**Savage Wind Configuration antes del juego, también en Windows:** el zip VR no trae `sw-manifest.txt` (no tiene SW Update), y en Windows un arranque normal abría la configuración solo en una release con ese archivo: la build VR de Windows entraba directo al visor mientras los AppImage mostraban la configuración primero. En una build VR ahora aparece primero en todas las plataformas (main.c); el `play-vr.bat` de la build de fuentes y el `Play BOTW VR.bat` del instalador ya no pasan `--play`. Linux comprobado con `test_vr_live_launcher.py` (PASS); Windows sin correr acá. La entrada de Steam "Savage Wind" (`--game`) sigue entrando directo; "Savage Wind Configuration" la abre.

**Versión propia de BOTW VR:** `runtime/vr/botwvr_version.h` (`alpha-2026.11.26.2`, la pantalla de inicio: "Versión alpha 2026.11.26.2"); antes era la de Savage Wind, 0.6.0-alpha.6. Los archivos del release son `BOTW-VR-<versión>-...`; el workflow de release compara el tag con ella. La versión de Savage Wind aparece al lado en los logs.

## 2026-11-26 (los dos ojos comparados en cada modo de renderizado, cuatro lugares)

`test_vr_eye_match.py` (fake_xr, los ojos a 0 m: las dos imágenes deben ser una; la parte que difiere en más de 24
niveles) en Kakariko (humo de chimeneas, antorchas), la Torre de Hebra (nieve, vista lejana), la Ciudadela Gerudo
(arena brillante, antorchas) y Lurelin (mar, antorchas), cuatro direcciones en cada uno:

| Modo | Kakariko | Torre de Hebra | Ciudadela Gerudo | Lurelin |
|---|---|---|---|---|
| Estéreo (por defecto) | 2,3-3,8% | 0,3-1,2% | 0,0-3,9% | 1,9-2,7%, **22% a 90 grados** |
| Multiview | 0,00-0,16% | 0,00% | 0,00% | 0,00-0,02% |
| Sync (prototipo, `SAVAGEWIND_VR_SYNC=1`) | hasta 97% | hasta 24% | hasta 69% | hasta 94% |

- **Multiview pasa en todos lados**, también de noche con lluvia en Kakariko (0,00-0,02%), y las manos caminando de
  costado son iguales en los dos ojos (diferencia 0,0). Ahora es el modo en que los dos ojos ven un mismo mundo.
- **Las diferencias de Estéreo son la luz de las antorchas**: cada ojo es un cuadro distinto del juego y la luz del
  fuego parpadea y se mueve entre cuadros, así que un ojo ve una roca o una pared iluminada en naranja y el otro no (la
  estatua del santuario de Lurelin, las paredes de la Ciudadela Gerudo). Es propio de un cuadro del juego por ojo; en el
  visor, una luz que titila distinto en cada ojo cerca del fuego. Multiview no lo tiene.
- **Sync (el prototipo, no está en el menú)** pierde gran parte del terreno en el ojo derecho: también en un build de
  antes de los cambios de esta semana (`bin/sync3`). Darle a su pasada derecha el bloque de constantes entero (como el
  arreglo del terreno de multiview) mejoró dos de cuatro direcciones en Lurelin; el resto queda: multiview lo reemplaza.
- No es un bug: las **líneas rojas sobre el terreno lejano** vistas desde la Torre de Hebra y la Meseta son los rayos de
  las Bestias Divinas al Castillo de Hyrule (la partida de prueba está al 100%).
- **Rendimiento** (`tools/vr/bench/bench.py`, fake_xr sin límite, Meseta de los Albores, RTX 3090, Ryzen 9 9950X3D, 3
  corridas cada uno): Estéreo **95,9** fps en el visor (p95 del par 11,2 ms); Multiview **130,7** (p95 del par 8,2 ms),
  **+36%**; Multiview sin el campo unión (`SAVAGEWIND_VR_SYNC_UNION_FOV=0`) 136,0: el borde completo del ojo derecho
  cuesta ~4%. GPU al 59-65%: el límite es la CPU (el hilo del juego) en los dos.
- **Multiview aplica Video > Color y Nitidez** (por ojo: la capa de cada ojo graduada / afilada y escrita de vuelta,
  como hace el TAA por ojo; `exec.c mv_scene_post`). Automático ya no vuelve a Estéreo por ellos; sólo el Escalado (que
  cambia el tamaño de la escena) sigue haciéndolo. Kakariko con saturación 150, contraste 120, temperatura 30 y
  nitidez 60: ojos 0,05-0,21% distintos, la imagen graduada como en Estéreo. (Un primer intento mandaba 8 bytes de los
  64 del grading - el `sizeof` de un puntero - y los ojos salían grises.)
- `SAVAGEWIND_TEST_SETTINGS="clave = valor;..."` (tests): más líneas de configuración para las corridas de
  `test_vr_game.py`.

- `test_vr_eye_match.py --mode sync` (nuevo); el test ya no apaga multiview (por un rato ponía `SAVAGEWIND_VR_SYNC=0`
  en todos los modos).

## 2026-11-25 (multiview en un Quest 3: el ojo derecho que recibía la imagen del izquierdo; el HUD estirado)

- **El reporte del jugador** (Quest 3 por Virtual Desktop, el acceso directo Testing, Multiview): el ojo izquierdo
  "todo lleno de movimiento", los ojos distintos, la interfaz alargada. Medido en el visor real con el nuevo
  `SAVAGEWIND_VR_DUMP_EYES=<s>` (cada tantos segundos, las imágenes que recibe cada ojo en 4 presents seguidos, como
  `vrdump_<ráfaga>_<k>_eye<e>.png` en la carpeta de trabajo) y contadores por cuadro en su línea del log (bloques de
  cámara parcheados para el ojo derecho, sin parchear, reusados). Tres fallas, una detrás de otra:
  1. **La cola de presents desfasada**: los dos presents de un cuadro (izquierdo, derecho) se tomaban de la cola como
     dos entradas independientes; una entrada descartada corría todos los cuadros siguientes una entrada (el orden
     visto: L L R L) y los ojos intercambiaban poses. Ahora el ojo derecho se toma sólo como segundo present de su
     propio par (`vr_present_take_right`), los huérfanos se descartan y una cola llena descarta pares enteros.
  2. **Varias poses de cabeza en un mismo cuadro**: el juego arma sus cámaras más de una vez por cuadro y cada una se
     ubicaba de nuevo; la cámara del ojo derecho, hecha con una de ellas, no coincidía con las constantes del cuadro.
     Ahora todas las cámaras de un cuadro usan la primera ubicación del cuadro (vr_camera.c).
  3. **Un tercio de los cuadros dibujados con una cámara que ningún registro tenía** (pares con el ojo derecho igual al
     izquierdo: 0,0% de diferencia, y 0 de ~485 bloques de cámara parcheados en esos cuadros; fake_xr nunca lo muestra,
     ni con `FAKE_XR_HEAD_SPIN`). Los registros ahora son uno por cámara que arma el juego (64 guardados, se buscan los
     últimos 8 cuadros), y un bloque de cámara que no coincide con ninguno toma el ojo derecho de **su propia vista**
     (tres filas de una rotación seguidas de la vista-proyección): la separación entre ojos V_R V_L^-1 es la misma para
     cualquier cámara. Comprobado en fake_xr forzando ese camino en todos los bloques
     (`SAVAGEWIND_VR_SYNC_ADOPT_TEST=1`): la misma imagen que el camino por coincidencia. `SAVAGEWIND_VR_SYNC_DIAG=1`
     anota un cuadro sin su cámara con su bloque y los registros.
  Antes: L vs R por par 0,0% en ~1/3 de los pares. Tras 1+2: sigue ~1/3. Tras 3: falta confirmarlo en el visor (se
  durmió durante la prueba).
- **El HUD estirado en vertical en multiview: encontrado y arreglado.** Los dibujos del HUD leían el cbuf 3 por el
  camino por ojo (las dos copias del bloque de multiview), que salía antes de que corriera `hud_patch` - el diseño
  16:9 sobre la imagen más alta del ojo -. El bloque por ojo ahora se arma con los bytes de hud_patch. fake_xr: la capa
  del HUD en multiview ahora es igual que en Estéreo (corazones, objetos, minimapa, reloj en su lugar).
- El HUD del ojo derecho en el camino sin HUD compara la capa del propio ojo derecho (vk_image_view ya elige la capa
  del ojo en una imagen por ojo).
- **Multiview / estéreo sincrónico: el borde exterior del ojo derecho completo.** Un cuadro del juego dibuja los dos
  ojos y el juego descarta objetos con su cámara, la del ojo izquierdo: el borde derecho del ojo derecho, fuera del
  campo del izquierdo, tenía huecos (árboles cortados, cielo a través de la roca). Ahora los dos ojos usan el campo de
  ambos juntos (el borde izquierdo del ojo izquierdo, el derecho del derecho), enviado tal como se dibujó: el juego
  descarta para los dos (`SAVAGEWIND_VR_SYNC_UNION_FOV=0`: cada ojo el suyo). Quest 3: imagen ~16% más ancha con los
  mismos píxeles. `test_vr_eye_match.py --mode multiview` (Kakariko, humo de chimeneas, ojos a 0 m): 0,00-0,18%
  distinto, PASS; `test_vr_stereo_sync.py --mode multiview` PASS.
- **Tercera persona en Estéreo (el tester de 25.7: "el giro de cámara está roto como antes")**: el cuadro izquierdo
  de un par mantenía el rumbo del cuadro anterior (para las manos, en primera persona) pero tomaba el lugar nuevo de la
  cámara del juego; en tercera persona la cámara del juego orbita a Link, así que la vista miraba desviada un cuadro de
  la órbita respecto de su propio lugar (fake_xr: 1-2 grados por par, más al ritmo de juego de un visor). El rumbo se
  mantiene sólo en primera persona; el cuadro izquierdo ahora coincide exacto con la cámara del juego (0,00 grados).
  Nuevos `test_vr_stereo_sync.py --view third` (PASS) y `--walk` (caminando de costado con las manos al frente, las
  manos comparadas entre ojos: dx 0 en Estéreo, primera y tercera persona).
- No reproducido en fake_xr, consultado al tester: "manos y Link en tercera persona fuera de escala" (la vista está en
  la cámara del juego, Link en proporción; los marcadores de los controles están en la habitación, a propósito) y "las
  manos no acompañan al moverse" (caminando de costado las manos están en el mismo lugar en los dos ojos; girando, 0
  cuadros de diferencia).

- Nuevo `tools/vr/bench/eye_flicker.py` (cambio por ojo entre cuadros seguidos, el corrimiento del parche lejano) y
  `common.launch(ini=...)` / `--ini` (líneas de configuración para una corrida del banco).

## 2026-11-25 (la ventana del monitor oculta en VR; la configuración abierta en Windows; la partida 100%)

- **La ventana del juego en el monitor se oculta mientras corre la sesión del visor** (Opciones > VR > Ocultar la
  ventana en el monitor, encendido por defecto; vuelve si el visor se desconecta). En juego no se actualiza y el
  jugador no quería ver una imagen vieja en el escritorio. Probado con la ventana visible: se oculta al empezar la
  sesión y el visor sigue a 90 fps.
- **Savage Wind Configuration abierta mientras se juega** (lo que el jugador llama "el launcher de Linux") también
  funciona en Windows: PLAY deja la configuración abierta (`--config`) y el juego corre en su propio proceso (`--play`),
  probado con fake_xr. Es `launcher_stays_open`, encendido por defecto.

## 2026-11-25 (multiview: el terreno vuelve)

- Probando con el acceso "BOTW VR Testing" (Multiview), el jugador vio los objetos "más abajo de donde deberían" en los
  dos ojos. En fake_xr: **en multiview faltaba buena parte del terreno** y se veía lo de abajo (el agua, la base de los
  árboles; los objetos parecían flotar o hundirse). Causa: el cbuf 3 se duplicaba por ojo cortado a 512 filas, y las
  lecturas con índice dinámico (los parches del terreno) pasaban de ahí a la copia del otro ojo. Ahora el bloque va
  entero como lo tiene el juego y después sólo las 64 filas de cámara del ojo derecho (`MV_CAM_ROWS`): las lecturas fijas
  de esas filas eligen ojo, todo lo demás lee los datos reales. Multiview sigue 1,42 veces Estéreo en fake_xr.
- Queda en multiview: brillo distinto entre ojos arriba (cielo, niebla lejana), el HUD estirado y la nieve en otro lugar
  en cada ojo (reportada; sin reproducir todavía).
- El lanzador guarda el log de las builds de desarrollo (`savagewind.log`; Testing: `savagewind-testing.log`).

## 2026-11-25 (Funciones experimentales: lo nuevo no degrada el juego por defecto)

- **Opciones > VR > Funciones experimentales** (apagado por defecto; `SAVAGEWIND_VR_EXPERIMENTAL=1`): lo experimental
  sólo corre con esto encendido. Hoy es Renderizado: Multiview; con esto apagado, Multiview elegido juega en Estéreo, la
  fila dice "(requiere Funciones experimentales)" y el log lo explica. Medido en fake_xr: Multiview sin el interruptor
  91 fps (Estéreo), con el interruptor 141 (Multiview). Las pruebas de multiview lo encienden. 13 idiomas.
- La regla queda escrita en [TESTING.es.md](TESTING.es.md): un cambio que puede empeorar el juego entra apagado, y cada
  release dice qué probar y qué ignorar (lo que el tester pidió y respondimos en Reddit).

## 2026-11-25 (el reporte del tester sobre 25,4; reiniciar al cambiar Renderizado; qué probar en cada build)

- amzukk1 sobre 25,4: con cualquier opción de Renderizado los ojos se desconectan al girar, y las manos y Link se ven mal.
  En fake_xr, Estéreo de 25,4 y del build actual es igual a 25,2 (`test_vr_stereo_sync.py --compare`: el mismo giro
  suave, 140 de 140 pares con el ancla del ojo izquierdo, las mismas diferencias entre ojos), y el código de Estéreo no
  cambió fuera de métricas. Lo más probable: Renderizado se aplica sólo al reiniciar, y quien venía de Multiview (el modo
  por defecto de 25,3) y lo cambió jugando siguió en Multiview. La fila ahora dice "(al reiniciar)" mientras lo elegido
  no es lo que corre; el log dice `[vr] rendering: ...`. Pendiente: confirmarlo con su log.
- Las notas de cada release y la guía de pruebas ([CHECKLIST.es.md](CHECKLIST.es.md)) dicen qué probar y qué ignorar
  en ese build (pedido del tester).

## 2026-11-25 (destellos del sol en VR, de verdad apagados; multiview: el HUD estirado)

- **Prueba nueva `test_vr_eye_match.py`**: los ojos a 0 m (FAKE_XR_IPD=0), así que las dos imágenes tienen que ser
  iguales; marca en rojo lo que difiere. En Kakariko al mediodía mostró **discos de destello del sol en los dos modos,
  en otro lugar en cada ojo** (y apagados): el juego también mide el sol en la GPU (fs `6b2c95ce38cf7523` en un destino
  de 1x1, desde la profundidad), así que contestar 0 a sus occlusion queries no lo ocultaba entero. Su resplandor
  (`9fa83457c0203b51`), los nueve discos (`a4484bb9bf4aa4e1`) y la raya (`8bda266a8639cee3`) ahora no se dibujan con
  el destello apagado (VR por defecto, y Video > Destellos apagado en plano). Con eso, en Estéreo lo que difiere a 180°
  baja de 6,5% a 2,9% (lo que queda: bordes de TAA y el fuego, que titila entre los dos cuadros del par).
- **Multiview**: la capa del HUD sale estirada en vertical (corazones arriba de todo, objetos alargados, el minimapa
  cortado, un nombre de lugar duplicado), y la zona del cielo cerca del sol sale más clara en el ojo derecho. Es lo que
  el jugador vio ("cartelería estirada en Y"); en Estéreo, el modo por defecto, el HUD está bien (la interfaz en su
  banda de 16:9). Multiview sigue siendo opcional y experimental.
- macOS: `vk_mv_on` también sin VR (el enlazado fallaba); un build completo sin VR enlaza.
- El acceso directo del escritorio muestra la pantalla de inicio (JUGAR / AJUSTES / ARCHIVOS DEL JUEGO), como el zip
  de Windows y la AppImage; las ramas y el repo de Linux no tienen nada que no esté en main.

## 2026-11-25 (Automático vuelve a Estéreo: multiview todavía difiere entre ojos en el visor)

- **Reporte del visor** (Quest 3, Windows, el build con Multiview por defecto): humo que se ve en un ojo y no en el otro,
  parte del suelo en un solo ojo, el marcador sobre un enemigo corrido entre ojos, y las ventanas de objetos (el cartel
  de un objeto nuevo) estiradas en vertical. Lo primero coincide con lo que multiview todavía no hace: las pasadas que
  mezclan objetivos por ojo y simples se dibujan sólo para el ojo izquierdo (el log `[vk-mv] single target in a
  per-eye pass` lo muestra a cada cuadro), y efectos con objetivos que el juego vuelve a crear no llegan a quedar por
  ojo. **Automático usa Estéreo** hasta que multiview pase un chequeo de igualdad entre ojos en escenas con humo,
  partículas y marcadores (`VR_AUTO_MULTIVIEW` en vr_camera.c); Multiview queda como opción explícita, marcada
  experimental en la UI (13 idiomas). Lo estirado en vertical queda por reproducir (¿también en Estéreo?).
- **macOS** no compilaba: código de multiview (`mv_on`, `vr_sync_camera`) fuera de la guarda `SW_VR`; cualquier build
  sin VR fallaba igual. Arreglado con versiones vacías para esos builds (compila con `make runtime-objs` sin VR).
- El acceso directo del escritorio salteaba la pantalla de inicio (`--play`, copiado del lanzador anterior): ahora la
  muestra, como el zip de Windows y la AppImage de Linux.

## 2026-11-25 (Opciones > VR > Renderizado: Multiview por defecto; Mono; el giro de multiview arreglado)

- **Opciones > VR > Renderizado** (también en la pestaña VR de Savage Wind Configuration; `SAVAGEWIND_VR_RENDER`; se
  aplica al reiniciar): **Automático** (por defecto), Estéreo, Multiview, Mono. Automático elige Multiview si el driver
  lo tiene y no están activos Escalado, Nitidez ni Color de Video (multiview todavía no los aplica); si no, Estéreo.
  Mono nunca se elige solo. El log dice cuál corrió (`[vr] rendering: ...`). Las variables viejas
  (`SAVAGEWIND_VR_STEREO`, `_SYNC`, `_MV`) siguen mandando. Traducido a los 13 idiomas.
- **El giro con el stick en multiview iba a saltos de 0,35 rad (~20°)**: la regla de estéreo "el cuadro izquierdo
  conserva el rumbo con que se colocó el esqueleto, el derecho toma el nuevo" corría en cada cuadro de multiview, donde
  no hay cuadro derecho: la vista quedaba quieta hasta pasar 0,35 rad y saltaba (log de cámara: pasos de 20,4-21,8°;
  en estéreo 1,3-1,5°). Eran también los 18 de ~210 cuadros con la vista contra el ancla de las manos. Ahora: pasos
  de 1,9° como máximo, 0 de 219 cuadros fuera de ancla. `test_vr_stereo_sync.py` comprueba el giro suave.
- **Reporte de amzukk1 sobre 25,2**: los destellos, resueltos; los brazos "no se actualizan bien al moverse". Si jugó
  con las variables de multiview, el giro a saltos de arriba lo explica; si no, queda medir en el visor `vr lead`
  (nuevo: cuánto después del tiempo para el que se ubicaron la vista y las manos se muestra la imagen; fake_xr da 0 ms,
  así que sólo un visor real dice si las manos quedan atrás al moverlas).
- Build final, 3 corridas intercaladas (misma partida y ajustes): **por defecto (Multiview) 144,3 fps en el visor contra
  94,5 en Estéreo**, p95/p99 del par 7,6/8,1 ms contra 11,6/12,2 ms, sin congelamientos. Suite VR completa en el modo
  por defecto: pasa, salvo `window`, `eye_res` y `headtrack` de test_vr_game, que fallan igual con el build anterior
  (78d98a5) y en Estéreo. Automático usa Estéreo si se pide la profundidad de los ojos (`SAVAGEWIND_VR_DEPTH=1`), que
  multiview todavía no adjunta; el comando `camera` lee la cámara del juego en multiview (la de TAA quedaba quieta).
- macOS: el workflow de la imagen de disco acepta un tag vr-* para adjuntarla al release; en Mac no hay runtime
  OpenXR, así que esa imagen juega en plano.

## 2026-11-25 (auditoría de rendimiento: los cuatro modos medidos; ganchos de prueba para lo pendiente)

- Windows, Ryzen 9 9950X3D (~5,3 GHz efectivos), RTX 3090 driver 616.92, fake_xr a 500 Hz, ojos de 1718x1800, build de
  desarrollo de 78d98a5, Meseta de los Albores, partida de scratch, 5 rondas intercaladas:

  | Modo | fps visor (mín-máx) | × | ms por par (p95 / p99) | GPU |
  |---|---|---|---|---|
  | Estéreo normal | 98,5 (97,3-101,5) | 1,00 | 10,15 (10,4 / 11,0) | 69% |
  | Multiview (`SAVAGEWIND_VR_SYNC=1 SAVAGEWIND_VR_MV=1`) | 147,5 (146,0-148,9) | 1,50 | 6,78 (7,3 / 8,0) | 69% |
  | Mono (`SAVAGEWIND_VR_STEREO=0`) | 178,6 (177,0-185,5) | 1,81 | 5,60 (5,8 / 6,1) | 64% |
  | Estéreo sincrónico solo (`SAVAGEWIND_VR_SYNC=1`) | 79,6 (75,5-81,7) | 0,81 | 12,56 | 41% |

  (p95/p99 del par: una corrida con `vr frametimes`.) El hilo traductor ocupado en todos los modos (`nvn-queue` espera
  1-2%): sigue limitado por la CPU. Multiview suma a mono `vr_sync_camera_rows` 6,5%, `sync_draw_dep` 2,2% y
  `vr_sync_patch` 1,4%. No medido: builds PGO, un visor real, una CPU más lenta.
- **Los números que se comparan entre modos**: el `frame` de `state` cuenta presents, no actualizaciones del juego
  (multiview presenta dos veces por par), así que el p95 de antes era bimodal ahí. Nuevo: `vr frametimes [s]` (los
  tiempos entre cuadros del visor: un par cada uno) y en bench.py el p95/p99 del par, las actualizaciones de cámara por
  par (6 en estéreo normal, 3 con multiview o mono: una actualización del juego por par, medida), el modo, la CPU y el
  driver en cada resultado.
- **Fallback**: pedir multiview con un driver sin multiview dejaba prendido el prototipo de estéreo sincrónico; ahora
  VR vuelve al estéreo normal (`SAVAGEWIND_VK_NO_MULTIVIEW=1` corre como con ese driver: estéreo normal, 100 fps).
- **Mono** (`test_vr_mono.py --control`): los dos ojos con los mismos bytes, las dos vistas enviadas desde el centro de
  la cabeza (0,0 mm; estéreo normal ±31,5 mm), un campo simétrico (±0,942 rad: ~20% menos píxeles por grado que un
  ojo), una actualización del juego por par. La comodidad y su uso para personas con visión monocular requieren una
  persona con el visor.
- **Multiview todavía falla** `test_vr_stereo_sync.py --mode multiview`: girando con el stick, 18 de ~210 cuadros tienen
  la vista girada contra el ancla de las manos (estéreo normal: 0 de 288); tres corridas iguales. `test_vr_taa.py
  --mode multiview` pasa.
- **Destellos del sol** (reporte de un jugador sobre el build 2026-11-25.1: se ven aunque estén apagados, planos):
  `test_vr_sun_flare.py` muestra en VR por defecto (destellos apagados) un velo lechoso sobre la imagen y una raya roja
  diagonal fina que también está con `SAVAGEWIND_VR_LENS_FLARE=1`; todavía no se sabe qué los dibuja (lo siguiente: los
  shaders de esas pasadas con `SAVAGEWIND_LOG_NEW_FS`). Es una pista, no una reproducción del reporte.

## 2026-11-25 (reporte externo sobre el build «25, 1»)

- [amzukk1, r/PCVR](https://www.reddit.com/r/PCVR/comments/1y1iyqy/comment/19t68hb27qhmr/) reporta que en el build
  «25, 1» ya no ve los problemas de sombras ni de separación de ojos. Todavía ve destellos del sol aunque los
  desactiva; aparecen planos, sin profundidad. La escala de las manos es correcta estando quieto, pero al moverlas el
  render de las manos se desincroniza de la vista principal.
- Es un reporte de una persona, todavía sin reproducir acá. Próxima comprobación: confirmar el arreglo de sombras y
  separación; verificar el toggle y la profundidad de los destellos; comparar poses quietas y en movimiento para
  encontrar dónde se desincroniza la imagen de las manos. Relacionado con el seguimiento de brazos de B01, sin asumir
  que sea la misma causa.

## 2026-11-25 (multiview: TAA por ojo; 145 fps contra 100 con TAA)

- TAA corre para cada ojo en la composición de la escena: la cámara de cada ojo (vistas y proyecciones de este cuadro y
  el anterior, de vr_sync.c: los bloques de cámara de mvec.c salen de los dibujos con vectores por objeto, que las
  pasadas multiview no hacen y por eso decía "no camera vectors"), la historia de cada ojo, y la salida copiada sobre la
  capa de ese ojo en la escena, que después lee la composición multiview. Por ahora sólo el movimiento de la cámara.
- Configuración por defecto (TAA, HUD aparte), 3 corridas intercaladas: **144,9 fps en el visor contra 100,2 en estéreo
  normal (+45%)**. Todos los cuadros con el TAA de los dos ojos; manos a 0,56 m y el parche lejano a 4 px; girando con
  el stick, las manos a 0,54-0,56 m y sin estelas a la vista.
- Falta: vectores por objeto en las pasadas multiview, los efectos del runtime (CAS, gradación, FSR) por ojo, las
  pasadas del cubemap de 64x64, y un visor real.

## 2026-11-25 (multiview: el HUD aparte por ojo; 150 fps con la configuración por defecto)

- El HUD aparte ya funciona en multiview: la copia sin HUD se hace de cada capa y se conserva para el present del ojo
  derecho. La composición de la escena no se detectaba porque la escena tiene dos capas (`scene_composite` pedía una);
  ahora la acepta sólo para esa copia, y los efectos del runtime (CAS, gradación, FSR) siguen salteándola para que los
  ojos no difieran. Multiview pone SMAA en lugar de TAA por su cuenta (TAA todavía no es por capa).
- Con la configuración por defecto (HUD aparte): **150,5 fps en el visor contra 98,3 en estéreo normal con TAA y 104,3
  con SMAA**; las manos a 0,56 m, el parche lejano a 4 px; los dos ojos sin HUD y la capa del HUD con 2,2% opaco, como
  en estéreo normal.
- Falta: TAA por capa, las pasadas del cubemap de 64x64 que todavía mezclan, y probarlo en un visor.

## 2026-11-25 (multiview funcionando: 150 fps en el visor contra 104)

Con `SAVAGEWIND_VR_SYNC=1 SAVAGEWIND_VR_MV=1` (y por ahora `SAVAGEWIND_VR_TAA=0 SAVAGEWIND_VR_HUD=0`) los dos ojos se
dibujan en una pasada desde un cuadro del juego. fake_xr, ojos de 1718x1800, RTX 3090, builds de desarrollo, 3 corridas
intercaladas: **150 fps en el visor contra 104 en estéreo normal (+45%)**, GPU 64%. Las manos a 0,56 m y el parche
lejano a 4 px en los dos modos; el brillo de cada ojo como en estéreo normal. Cómo funciona y las pruebas:
[PERFORMANCE.es.md](PERFORMANCE.es.md).
- **Los ojos salían iguales** (corrimiento 0, correlación 1,00): la variante multiview declaraba los slots por ojo como
  `sampler2DArray`, pero la información del shader seguía diciendo 2D, así que el renderer enlazaba una vista 2D de la
  capa 0 y las dos vistas leían el ojo izquierdo. Encontrado con `SAVAGEWIND_VR_MV_DEBUG`: correr la cámara de la copia
  derecha no cambiaba nada, ponerla en cero dejaba el ojo derecho negro.
- **El ojo derecho salía negro**: texturas de media resolución se dibujaban en pasadas junto a un array 2D (800x450) que
  no se convertía, y esas pasadas mezcladas dibujan sólo el ojo izquierdo. Ahora los arrays también son por ojo (capas
  intercaladas, 2L + e) y los objetivos simples de una pasada mezclada pasan a ser por ojo en el cuadro siguiente.
- **Lo que costaba**: 75 -> 83 fps achicando la copia por ojo del cbuf 3 (64 KB por dibujo con los shaders de índice
  dinámico: ahora hasta 8 KB y reusada por bloque), y 83 -> 150 sacando un `getenv` de depuración que se llamaba en cada
  dibujo (40% del hilo traductor: el getenv de Windows es lento).
- Falta: el HUD aparte y el TAA por capa, las pasadas del cubemap de 64x64 que todavía mezclan, y probarlo en un visor.

## 2026-11-25 (multiview: el techo medido, la variante multiview de los shaders)

- **El techo:** en mono (`SAVAGEWIND_VR_STEREO=0`, una traducción por cuadro del visor) 173 fps en el visor contra 102
  en estéreo, la GPU al 68%. Es lo que vale traducir una vez por par; con multiview la GPU vuelve a dibujar las dos
  vistas (~145 pares por segundo con la GPU de hoy, más con las sombras y los vértices una vez).
- **Shaders:** variante multiview (`ShaderKey.multiview`): el cbuf 3 declarado el doble de largo (ojo izquierdo y
  después derecho) y cada lectura `gl_ViewIndex` x sus filas más adelante. Se eligió así y no con un ternario porque la
  salida del traductor pasa por una reescritura que reconoce los patrones `cbN[i][j]`. `SAVAGEWIND_VK_MV_TEST=1`
  traduce y compila la variante de cada shader que usa el juego: 0 fallas en ~400. Detalle y lo que sigue en
  [PERFORMANCE.es.md](PERFORMANCE.es.md).

## 2026-11-25 (por qué rendimos menos que BetterVR; las herramientas de medición en el repo)

- **Por qué:** en estéreo cada cuadro del visor son dos cuadros enteros del juego, y cada dibujo se traduce a Vulkan dos
  veces en un solo hilo (~4,9 ms de CPU por cuadro del juego, ~3460 dibujos): el techo es ~100 pares por segundo con la
  GPU al 70%. BetterVR 1.0.1 hace un cuadro por cuadro del visor y dibuja cada cosa una vez en dos capas con multiview de
  Vulkan (`gl_ViewIndex` elige la cámara de cada ojo; su Cemu: `HostModule::UseMultiviewStereo`, LatteView.cpp), dibuja
  una vez lo que no depende del ojo, y tiene render foveado. Los fps de BetterVR no se midieron en esta máquina (necesita
  Cemu y el juego de Wii U).
- **El plan:** multiview en nuestro backend (las pasadas de la escena en objetivos de dos capas; los shaders traducidos
  leen la cámara por vista; las demás pasadas una vez). Estimado: ~1,4 veces los fps de hoy, limitado por la GPU. Todo
  en [PERFORMANCE.es.md](PERFORMANCE.es.md).
- **Herramientas en el repo** (`tools/vr/bench/`: `bench.py`, `stereo_depth.py`, `profile.py`; antes sólo en una carpeta
  local) y las reglas de medición (partida propia por corrida, PGO ~10%, variantes llamadas `savagewind.exe`, corridas
  intercaladas, cabeza fuera de los ejes, comparar ojos y no sólo cuadros) en [PERFORMANCE.es.md](PERFORMANCE.es.md).

## 2026-11-25 (estéreo sincrónico: las sombras del ojo derecho)

- El pase de sombras (los tres shaders que leen el mapa de 896x896; `SAVAGEWIND_VR_SYNC_DUMP=896` vuelca sus constantes
  y su GLSL) reconstruye la posición en espacio de vista desde la profundidad, elige la cascada por profundidad (fila
  58 del bloque de contexto) y lee su matriz en la fila 42 + 4 x cascada: tres 4x4 desde el espacio de vista (S V^-1).
  Las filas 21-34 son la cámara del cuadro anterior (vista, vista-proyección, proyección, inversa).
- En la pasada derecha, en un bloque de contexto completo: las cascadas pasan al espacio de vista del ojo derecho
  (M D^-1, D = V_R V_L^-1) y la cámara del cuadro anterior a la del ojo derecho.
- **Resultado** (fake_xr, Plateau, cabeza girada 37°): con SMAA el ojo derecho queda como en estéreo normal, salvo un
  árbol lejano negro; las sombras están bien. Más o menos una captura de cada seis sale con el ojo derecho más oscuro
  (también el cielo): pendiente. Con `SAVAGEWIND_VR_SYNC_MONO=0` vuelven las rayas negras en el pasto: las pasadas
  mono ayudan.

## 2026-11-25 (estéreo sincrónico: pasadas mono)

- **Pasadas mono** (`SAVAGEWIND_VR_SYNC_MONO=0`: todo redibujado): la pasada izquierda marca los objetivos dibujados
  por dibujos cuyo shader lee las filas del constant buffer con la cámara (el traductor ya sabe qué vec4 lee cada
  shader), o que leen una textura marcada antes en el cuadro; las copias pasan la marca. La derecha sólo corre los
  dibujos, borrados y copias hacia objetivos marcados; el compute queda del izquierdo. Regla extra: una textura que
  un dibujo marcado leyó y que después se vuelve a escribir en el cuadro también se marca. El mapa de sombras (896x896)
  se dibuja cascada por cascada, leída cada una en el medio; sin esto la derecha encontraba sólo la última y el ojo
  derecho quedaba todo en sombra (negro salvo el cielo). Con la regla la derecha redibuja ~98% de los dibujos (las
  cascadas incluidas); sin ella ~69%.
- **Resultado** (fake_xr, Plateau): el ojo izquierdo igual que en estéreo normal (brillo medio 162 / 162 / 160:
  estéreo, sync sin pasada derecha, sync), las manos a 0,56 m en los dos modos y el fondo a 4 px, como el estéreo
  normal. Falta en el derecho: las sombras del sol mal en una zona grande con borde recto (el límite de una cascada: la
  matriz del pase de sombras desde el espacio de vista, S * V^-1, es la del ojo izquierdo - el updateShadows.cpp de
  BetterVR), y un árbol lejano negro. Las marcas buscan la cámara de los últimos 16 cuadros: después de una pausa el
  juego va varios cuadros adelante del traductor, y con 4 el ojo derecho salía negro a veces.
- **Velocidad:** visor 85-87 fps contra 102 en estéreo normal. La derecha redibuja casi todo, y se suman las copias de
  las listas (~6% del hilo traductor), la búsqueda de la cámara (~5%) y las marcas (~1,4%). Simular una vez por par no
  ayuda mientras el límite sea el hilo traductor.
- **Lo que sigue:** las matrices de sombra desde el espacio de vista en la pasada derecha; una copia por escritura de
  las texturas que se reescriben (para no redibujar las cascadas, ~30% de los dibujos); los árboles lejanos y el resto
  de la lista de BetterVR.

## 2026-11-25 (estéreo sincrónico: los dos ojos del mismo cuadro del juego, primer prototipo)

Empezado lo de BetterVR 1.0.1 (un cuadro del juego, cada dibujo dos veces). Plan, pasos y detalles en
[SYNC_STEREO.md](SYNC_STEREO.md) (en inglés).
- **Censo** (`SAVAGEWIND_VR_SYNC_CENSUS=1`): dónde está la cámara en los constant buffers. En el cbuf 3 de los shaders
  de la escena: vista +0x00, vista-proyección +0x30, proyección +0x70, inversa +0xb0 (los slots 0-3 de BetterVR); otro
  bloque en cbuf 4/5 (inversa +0x2b0, vista +0x2e0); la posición del ojo en algunos. Sin matrices modelo-vista por
  objeto. La vista hecha desde ojo/punto/arriba como sead::LookAtCamera coincide con la del juego (1e-4).
- **Prototipo** (`SAVAGEWIND_VR_SYNC=1`, apagado por defecto): cada cuadro del juego es el ojo izquierdo con el paso
  entero; en el present, ya copiado el izquierdo al visor, el traductor ejecuta otra vez las listas del cuadro con la
  vista, vista-proyección, proyección, inversa y posición del ojo derecho en los constant buffers, y lo presenta como
  ojo derecho. Las listas se copian al ejecutarlas: sin copia se cayó (el juego regrababa esa memoria durante la
  pasada derecha).
- **Resultado** (fake_xr, Plateau, cabeza girada 37°): el ojo derecho sale del mismo cuadro y corrido como un ojo (la
  iglesia, el árbol, el brazo de Link). Pero la luz está mal en los dos ojos: en el derecho un árbol negro y rayas
  negras en el pasto; el izquierdo perdió las sombras del pasto y se ve lavado. La segunda pasada redibuja pasadas
  que guardan estado entre cuadros o que no dependen del ojo (cascadas de sombra, exposición, historiales), y el
  cuadro izquierdo siguiente lee lo que dejó la derecha. Visor 103 -> 87 fps (el hilo traductor hace todo dos veces,
  más las copias y la búsqueda; GPU 70 -> 57%). El modo normal no cambia (mismas medidas con el build anterior).
- **Lo que sigue:** pasadas mono (en la pasada izquierda marcar qué dibujos leen la cámara o texturas que dependen
  de ella; la derecha repite solo esos), una copia por ojo de lo que guarda estado entre cuadros, y las matrices de
  sombra en espacio de vista, luces, cielo, reflejos y partículas (la lista de BetterVR).

## 2026-11-25 (los dos ojos en el mismo momento del juego: probado, no se puede todavía)

Pedido: que los dos ojos muestren el mismo estado del juego en vez de medio paso aparte. Hoy cada ojo es un cuadro
entero del juego (simulación y dibujo) y el derecho va medio paso después: a 90 pares por segundo, 5,6 ms de juego;
Link corriendo (~5 m/s) se corre ~2,8 cm entre un ojo y el otro. La cámara ya mira desde el mismo lugar en los dos
(el ancla del par, 2026-11-24, y las manos hoy); lo que queda corrido es lo que se mueve en el mundo.
- **El cuadro derecho sin tiempo de juego** (`SAVAGEWIND_VR_PAIR_SECOND=0.000001`, girando con el stick, contra 0,5):
  el mundo lejano se corrió +27 px entre la primera y la segunda captura en vez de -45 (el giro, al revés o trabado), y
  a los ~20 s el juego se cayó dentro de su propio código (lectura en 0xffffffffffffffff, swgame.dll; cuadros guest
  70001c166c 700016d0fc 700012d9f4 ...). Con 0,5, en la misma prueba, nada raro. Lo mismo que el 2026-11-20 con 5% y
  0,001 (cadenas pateadas, Link sin girar): el juego divide por el paso y cuenta cuadros, así que un cuadro sin tiempo
  no equivale a no simular. Descartado.
- **El cuadro derecho sólo dibujando** (saltar la simulación): habría que saltar la parte de cálculo del loop del juego
  (sead GameFrameworkNx) en los cuadros derechos. La función del loop en el código generado (0x7001012830, donde se
  pide el intervalo, 0x700101287c) no llama al cálculo de forma directa ni por dispatch; sin el proyecto Ghidra
  (`tools/ghidra/gq.py`, no está en esta máquina) no se encontró dónde se separan cálculo y dibujo. Además la cámara se
  actualiza en el cálculo (rt_lookat, en doUpdateMatrix): sin cálculo el ojo derecho no tendría su propia vista, y
  habría que rehacer sus matrices (vista, proyección y las cascadas de sombra, que dependen de la cámara) antes del
  dibujo. No probado.
- **Como BetterVR 1.0.1** (`ref/BetterVR`): un solo cuadro del juego, y el emulador (Cemu modificado) repite cada draw
  para los dos ojos cargando las constantes de cámara de cada ojo: ~2200 líneas de hooks del juego
  (`resources/BreathOfTheWild_BetterVR/src`: las subidas de cámara por llamador, sombras, luces, reflejos, partículas,
  entorno) más los cambios al emulador. Acá sería: en el hilo de traducción, cada pase de la escena dos veces con los
  buffers de cámara del ojo derecho, y las direcciones de 1.9.0 en lugar de las de Wii U. Además ahorraría la mitad de
  la simulación (CPU). Es el camino correcto pero son semanas de trabajo; no empezado.
- Queda como está: un cuadro por ojo, medio paso aparte.

## 2026-11-25 (reporte de un tester: las sombras del ojo derecho, las manos cruzadas al girar)

Un tester con vr-2026.11.24.6: el ojo derecho sin las sombras de los árboles y con zonas oscuras planas en su lugar, los
ojos que no fusionan, y las manos y el cuerpo de Link "cruzados".
- **Las sombras una vez por par (O13), apagadas por defecto.** Reproducido en fake_xr en la torre de Hebra: el ojo
  derecho con la cúpula oscura y la sombra de la baranda en otro lugar; con `SAVAGEWIND_VR_SHADOWS_ONCE=0`, los dos ojos
  iguales. El juego ajusta las cascadas a la cámara de cada cuadro, así que el ojo derecho leía los mapas del izquierdo
  con sus propias matrices (los mapas son la misma textura en cada cuadro: no es un doble buffer). Las mediciones de
  antes miraban el parpadeo de un ojo entre cuadros, nunca un ojo contra el otro. Cuesta ~4-6% de fps en el visor
  (build de desarrollo: 110,2 -> 103,2). `SAVAGEWIND_VR_SHADOWS_ONCE=1`: encendido.
- **Las manos al girar (B11).** Midiendo la disparidad de la mano entre los ojos (correlación de parches, el campo de
  cada ojo de fake_xr): quieto, 91 px = 0,54 m (la mano está a ~0,53 m); girando con el stick, 66-72 px = ~0,7 m, y en el
  ojo derecho la mano se corría 28 px (~2 grados) respecto de quieto, en el izquierdo 1 px. El cuadro derecho se dibuja
  con el ancla del izquierdo (el arreglo del 2026-11-24 para el mundo), pero el juego a veces calcula el esqueleto de
  Link después de la cámara del cuadro, cuando `c.anchor` ya es el fresco del cuadro derecho. Ahora
  `vr_tracking_to_world`, en el cuadro derecho de un par, usa el ancla del par (y la posición de Link de esa cámara para
  el arrastre): girando, 90-96 px = 0,51-0,54 m, el infinito en 0 px. Con `SAVAGEWIND_VR_PAIR_ANCHOR=0` las manos
  quedaban bien pero el mundo no (la montaña lejana con 14 px, como a 3,5 m).
- Probado y descartado como causa de las manos: el arrastre del ancla (`SAVAGEWIND_VR_FRESH_ANCHOR=0`) y el cuerpo
  girado a la vista (`SAVAGEWIND_VR_BODY_FOLLOW=0`): igual de mal.
- `test_vr_game.py` arms y cinema pasan; headtrack ("projection layer") y stereo (sin desplazamiento vertical / dx 0)
  fallan igual con la base sin estos cambios. Caminando, Link corre con los brazos de la animación: las manos no se ven
  y no se pudo medir.

## 2026-11-25 (rendimiento en VR, Windows: el HUD una vez por par, menos preguntas por draw)

Medido como la entrada de abajo (fake_xr sin límite, ojos de 1718x1800, RTX 3090, la partida al 100% en la Meseta), con
builds de desarrollo (`make VR=1`, sin el PGO del release: ~10% más lentos que el zip), 4 corridas intercaladas por caso:
**103,8 -> 108,0 fps en el visor (+4%)**, p95 5,65 -> 5,34 ms.
- **El HUD solo en el cuadro del ojo derecho (O16).** En estéreo con el HUD aparte, el ojo izquierdo recibe la copia
  sin HUD de su cuadro (`fg_copy_hudless`) y la capa del HUD sale del cuadro derecho, así que lo que el juego dibuja en
  el cuadro izquierdo sobre la imagen compuesta después de esa copia (el HUD, ~85 draws) no llegaba a ningún lado: ahora
  esos draws vuelven enseguida. 103,8 -> 105,6 (las 4 corridas por encima de las 4 sin el cambio). La capa del HUD
  igual (2,2% de píxeles opacos con y sin), el ojo izquierdo sin HUD como antes. `SAVAGEWIND_VR_HUD_ONCE=0`: como
  antes.
- **Si el HUD va aparte, preguntado una vez por cuadro.** `fg_draw` lo preguntaba dos veces por draw
  (`vr_hud_wanted` -> `vr_world_view`: eventos, diálogos, pausa, mira, menú; ~7000 veces por cuadro); ahora se pregunta
  en el present de antes, en el mismo hilo (un cuadro que entra al juego recibe el HUD en su imagen). Y el draw del
  desenfoque (DOF) compara primero su shader. 105,3 -> 108,0.
- `test_vr_game.py` cinema, hud, menus, stereo, scope y exit pasan; firstperson falla en "agachado" con la partida al
  100% también sin estos cambios (el ojo no baja: 1,55 -> 1,55 m).
- Perfil del hilo que traduce (`prof` + muestras): ~3460 draws por cuadro; sets 1,36 ms, preparación 1,28 ms, texturas
  0,71 ms, vértices 0,52 ms por cuadro. Probado y descartado: saltear en un ojo el pase 64x64 (una cara del cubemap de
  reflejos, que el juego rota por cuadro: otra cara quedaría con la imagen vieja); juntar las publicaciones de la cola de
  mvec (`mvec_resolve` espera por ellas).

## 2026-11-25 (Windows: medición del rendimiento de VR)

Los zips de Windows de vr-2026.11.24.3 y vr-2026.11.24.6 contra fake_xr (`FAKE_XR_HZ=500`, sin límite;
`SAVAGEWIND_VR_STEREO=1`; ojos de 1718x1800; RTX 3090, driver 616.92; la partida al 100% en la Meseta de los Albores;
~12 s en el mundo y 15 s medidos). Fps del visor = delta de `frames` del comando `vr`; fps del juego = delta de `frame`
de `state`; p95 de `frames 10`; GPU = uso medio de la 3090 del visor (nvidia-smi); congelamientos = líneas
`acquire blocked` / `present took` / `a wait for a submission took` de más de 100 ms. Mediana de 3 corridas (5 para .6 y
sus variables, intercaladas: la primera tanda de .6 salió con ruido, 98-109 fps con la GPU al 56-70%).

| Caso | Fps del visor | Fps del juego | p95 | GPU % | Congelamientos |
|---|---|---|---|---|---|
| .3, ventana oculta | 88,4 | 176,8 | 6,57 ms | 79 | 0 |
| .6, ventana oculta | **113,8** | 227,5 | 5,16 ms | 77 | 0 |
| .6 + `SAVAGEWIND_VR_SHADOWS_ONCE=0` | 109,5 | 219,0 | 5,19 ms | 75 | 0 |
| .6 + `SAVAGEWIND_VK_BARRIER_FRAG=0` | 112,6 | 225,2 | 5,18 ms | 77 | 0 |
| .6 + `SAVAGEWIND_VR_MIRROR=1` | 113,6 | 227,3 | 5,15 ms | 75 | 0 |
| .3, ventana visible | 95,7 | 191,4 | 6,12 ms | 78 | 0 |
| .6, ventana visible | 112,6 | 225,4 | 5,19 ms | 76 | 0 |

- **.3 -> .6: 88 -> 114 fps en el visor (+29%) con la ventana oculta, 96 -> 113 (+18%) con la ventana visible.** Casi
  lo mismo que en Linux, aunque Windows ya tenía la geometría en memoria de video.
- Con .3 la ventana oculta iba más lenta que la visible (88 contra 96): presentar una ventana oculta costaba más.
- Cada variable contra ninguna: **la sombra una vez por par** (O13) vale ~4% (109,5 contra 113,8; las 5 corridas por
  debajo de la base). **Las barreras solo de fragmentos** (O12) ~1% (dentro del ruido). **El espejo** (O11): igual
  con o sin él; en Windows `vkQueuePresentKHR` no retenía los envíos.
- Ningún congelamiento de más de 100 ms en ninguna corrida.
- El log de .6 dice `[vk] presents on a thread of their own (second queue)`: RTX 3090 (Ampere), la del bus PCI 3,
  elegida por ser la del visor (la PC tiene dos 3090 y una GPU integrada de AMD).
- **Calidad (O13):** `shot <tag> 2` en la torre de Hebra (`-3613.75,447,-981.16`, cabeza quieta), 3 pares, % de píxeles
  que cambian más de 8 niveles entre cuadros seguidos: por defecto ojo izquierdo 0,55 / 3,71 / 3,53%, derecho
  0,87 / 0,97 / 1,06%; con `SAVAGEWIND_VR_SHADOWS_ONCE=0` izquierdo 0,62 / 3,38 / 0,44%, derecho 0,50 / 0,80 / 0,75%.
  El salto del ojo izquierdo a ~3,5% pasa en los dos casos, y las diferencias son bordes (el jitter del TAA tras la
  pausa de ~7 s de cada captura), no sombras: sin parpadeo de la sombra una vez por par. Distinto de Linux
  (0,07-0,16%): en Windows cada captura frena el juego varios segundos.
- Cómo: `tools/vr/test_vr_game.py` launch/ready con un lanzador propio (para mostrar la ventana), el exe de cada zip con
  el gamelib ya compilado (mismo GAMELIB_ID `06c1b9eab56ac856` en los dos), una copia de la partida por corrida.

## 2026-11-24 (rendimiento en VR: la ventana espejo, el HUD, las barreras entre pases)

Medido en fake_xr con la configuración del jugador (ojos de 1718x1800, RTX 3090, la partida al 100% en la Meseta de
los Albores, visor sin límite), mediana de 3 corridas: **85 -> ~111 fps en el visor** (171 -> ~222 cuadros del juego
por segundo, uno por ojo), y sin congelamientos de 2 s. Dónde se iba un cuadro: la GPU ocupada 94-96% (5,7 ms por ojo), el
hilo que traduce al 100%; con ojos de 1080 líneas solo 14% más rápido, así que casi todo el costo es por cuadro, no
por píxel.
- **La ventana espejo frenaba el visor.** En X11 `vkQueuePresentKHR` de la ventana a veces tardaba 2 s (más seguido al
  mover la ventana, o cuando no se ve), y los envíos del juego, los del visor incluidos, esperaban detrás: congelamientos
  de 2 s en la mitad de las corridas. Jugando, el visor toma la imagen del propio juego, así que la ventana ya no se
  adquiere ni se presenta (`vr_headless_frame`); sigue en la pantalla virtual (menús, carga), donde el visor la necesita.
  `SAVAGEWIND_VR_MIRROR=1` la muestra jugando (como mucho al ritmo del monitor, sin los cuadros del ojo izquierdo). Se
  probó presentarla desde una segunda cola y un hilo propio (VR los usa ahora, salvo NVIDIA anterior a Turing): el
  driver igual retenía los envíos. Con la ventana visible: 83,2 -> 86,7 fps con el espejo limitado, sin congelamientos
  sin él.
- **El HUD solo** (`vr_hud.frag`) se hace únicamente con el cuadro del ojo derecho, que arma el cuadro del visor: 86,7
  -> 88,8.
- **Barreras entre pases:** cada pase empezaba detrás de una barrera de todos los comandos, así que ningún pase se
  solapaba con el anterior (~200 pases por cuadro, casi todos chicos). En VR ahora solo retienen el trabajo de
  fragmentos, como en Mali: un pase cuyos draws leen texturas o memoria en la etapa de vértices, y cualquier pase después
  de copias, dispatches o escrituras a memoria, sigue esperando todo (`SAVAGEWIND_VK_BARRIER_FRAG=0`: como antes). 88,8
  -> 96; capturas de la Meseta y de Hebra iguales.
- **La geometría del heap del juego en memoria de video en Linux.** El backend de Vulkan mantiene una copia de las
  páginas de geometría del heap en memoria de video y actualiza las que la CPU escribió (su "heap copy"), pero solo
  Windows decía qué páginas se escribieron (MEM_WRITE_WATCH), así que en Linux cada lectura de vértices e índices iba a
  la memoria del sistema por PCIe. Linux 6.7+ ahora las sigue como el GetWriteWatch de Wine: la ventana del invitado
  registrada en un userfaultfd con protección de escritura asíncrona, y PAGEMAP_SCAN lista las páginas escritas y las
  vuelve a proteger (`runtime/platform/linux.c`; `SAVAGEWIND_NO_WRITE_WATCH=1` o un kernel anterior: como antes). La
  copia se enciende sola en GPUs dedicadas: **95,6 -> 107 fps en el visor** (GPU ocupada 96% -> ~80%); en plano a
  1280x720 los mismos 225 fps. Capturas de la Meseta y de Hebra iguales; `test_vr_game.py` cinema, hud, stereo, menus,
  firstperson, scope, weapon y exit pasan.
- **Las sombras del sol del ojo derecho tomadas del cuadro izquierdo, ahora por defecto.** Estaba apagado porque
  parpadeaba. La causa: el ojo del cuadro se pedía a `vr_frame_eye` (el cuadro que el juego está preparando), mientras
  los pases se traducen un cuadro atrás, así que se omitían las sombras del ojo izquierdo, en todos los cuadros
  (comprobado: 42 de 42 cuadros mal en los pases de sombra, 0 con el nuevo `vr_translating_eye`, el cuadro más viejo
  marcado para presentar y todavía no tomado; si aún no está marcado, el ojo que sigue al último presentado). El
  historial de TAA por ojo usaba el mismo ojo equivocado (de forma constante, así que sin daño; ahora 2949 de 2949
  bien). Parpadeo medido con `shot <tag> <n>` (un comando nuevo de fake_xr para cuadros seguidos) en Hebra: 0,07-0,16% de
  píxeles que cambian entre cuadros con o sin. Los draws a un pase que no se empezó ahora vuelven enseguida. 108 ->
  ~111-114 fps. `SAVAGEWIND_VR_SHADOWS_ONCE=0`: los dibujan los dos cuadros.
- Probado y descartado: sin barreras para las lecturas del G-buffer del terreno (+2%).
- `test_vr_game.py stereo` ahora arranca mirando al sol (la vista inicial cambió con el arreglo de las cámaras de la
  UI): su comparación de imágenes a veces no encuentra desplazamiento (dx 0) aunque los ojos difieren (capturas
  revisadas); hud y menus pasan. El dispatch caro (16x1x1, 0,3 ms) es un shader largo y lineal con pocos
  hilos: del propio juego.
- Ninguno tiene todavía un test propio; `test_vr_game.py` cinema, hud, stereo, menus, scope y exit pasan.

## 2026-11-24 (las ventanas de objetos y el inventario en VR; el giro del stick en un menú rápido)

- **I04, las ventanas de objetos chicas y corridas** (la caja del objeto del cofre arriba a la izquierda y lejos, la
  descripción del arma en el inventario chiquita dentro de un casillero, los corazones y los nombres de página apretados
  a la derecha): dos causas. El hook de cámara de VR (`vr_camera_lookat`) tomaba las cámaras de los layouts de la UI
  (ui2d: el ojo sobre el eje z mirando al origen, la de PauseMenuInfo en 0, 0, 989; otras en 0, 0, 10 jugando) por la del
  mundo y les ponía la cabeza: el panel raíz de PauseMenuInfo estaba en 1040, -252, -1810 en lugar de 0, 0, -989 (leído
  de la memoria del juego, en plano contra VR). Ahora se dejan como están, y ya no cambian la vista del juego entre las
  actualizaciones de la cámara del mundo. Además, una proyección de la UI hecha jugando con la forma alta de la imagen
  del ojo se dibujaba en un menú 16:9: en VR las proyecciones de la UI quedan 16:9 (`rt_persp`) y hud_patch las ajusta a
  la imagen. Probado en fake_xr: el inventario igual que en plano; `test_vr_game.py` hud y menus pasan. Validado en el
  visor.
- **C35, un menú rápido giraba la vista al cerrarse:** el stick derecho elige en él y la cámara del juego giraba con el
  empuje; el menú está en la pantalla virtual, donde el hook de cámara sale antes, así que todo el giro llegaba en la
  primera actualización después de cerrarlo. Ahora se recuerda que el menú estuvo abierto, y los giros de la cámara no
  pasan a la vista mientras está abierto y 0,5 s después (`[vr] quick menu: the camera's turn of N deg kept from the
  view`). Validado en el visor.
- `test_vr_game.py` firstperson: caminar hacia atrás con la cabeza girada ahora va hacia donde mira la vista real; en
  el lugar de la partida de prueba eso es un borde, y el control de agacharse que sigue falla (Link cayendo, no
  agachado). Agachándose en llano: el ojo 1,55 -> 0,87 m.
- **U07, las bombas lanzadas con el gatillo derecho caían a los pies** (las redondas siempre, las cuadradas a menudo):
  la bomba de la runa en la mano no pasa por la acción de levantar, así que el flag de cargar que mira el lanzamiento
  del gatillo (+ 0xc40 bit 17) quedaba apagado y el gatillo mandaba A, el "Soltar" del juego. Encontrado comparando el
  objeto del jugador con una bomba afuera (fake_xr): + 0xd44 dice "Bomb" mientras sostiene una ("None" si no; con ella
  el bit 13 de + 0xc48). `vr_player_carrying` la cuenta: al soltar el gatillo se lanza (R), redonda y cuadrada, las dos
  salieron de las manos y no quedó nada a sus pies. Vuelve a sin probar en el visor.
- **Después salían para un costado (visor):** el lanzamiento propio del juego va hacia donde mira el cuerpo de Link, y
  en primera persona su cuerpo está girado hacia la vista solo al dibujarlo. Sin un movimiento de la mano (menos de 0,8
  m/s) la parte horizontal del lanzamiento ahora se gira hacia donde mira la vista, con su velocidad y su altura
  (`[vr] throw: the game's, turned to the view`). En fake_xr, con la cabeza girada 90°: las dos bombas giradas -88° hacia
  la vista. Con un movimiento de la mano sigue mandando la velocidad de la mano (I02).

## 2026-11-24 (pruebas en el visor: los controles en la pantalla de inicio, los ojos separados al girar la cabeza)

- **La pantalla de inicio en el visor no tomaba los controles:** los controles VR sólo llegaban al juego. Ahora la
  configuración los lee ella misma (`vr_menu_pad`: su propia sincronización, sin el mapeo ni los gestos del juego, que
  leen el juego y la hacían caer) y los pasa como un gamepad: A activa, B vuelve, cualquier stick mueve, los gatillos
  cambian de pestaña. El backend SDL de ImGui borra la marca de gamepad cada frame si no hay uno de SDL; la
  configuración la vuelve a poner. Probado con fake_xr: A en JUGAR arranca el juego, con la configuración abierta o no.
- **Girando rápido la cabeza, los ojos separados (WiVRn):** cada ojo volvía a ubicar la cabeza un frame después, y el
  tiempo de display pedido podía diferir en un refresco; un runtime que reproyecta el par con una sola pose mostraba los
  ojos girados entre sí. Ahora los dos ojos del par salen del único `xrLocateViews` del frame izquierdo (con su anchor;
  `SAVAGEWIND_VR_PAIR_ANCHOR=0` vuelve atrás las dos cosas). fake_xr tiene `FAKE_XR_HEAD_SPIN=<grados/s>`;
  `test_vr_stereo_sync.py` a 180 grados/s con los ojos a 0 m: antes 8 muestras (unos 2,3 grados) de corrimiento, ahora 0.
- **Girando suave con el stick, ojos cruzados en lo cercano:** los brazos de Link y lo que tiene en la mano se ubican
  antes que la cámara del frame, con el anchor de la cámara anterior; un frame izquierdo con orientación nueva los
  dibujaba corridos un frame de giro respecto de su vista, sólo en ese ojo. Ahora el frame izquierdo del par usa la
  orientación con la que se ubicó el esqueleto; el derecho toma la nueva para el par siguiente. El comando `vr` cuenta
  `anchor_mismatch`: 0 de 249 frames girando, 240 de 250 con `SAVAGEWIND_VR_PAIR_ANCHOR=0`.
- **Ataques cargados (esquema Quest):** mantener el gatillo derecho abría el menú de armas a los 0,6 s, así que no había
  ataque cargado. Con el arma ya en la mano, el gatillo mantiene Y mientras se lo mantenga; con el escudo en la mano, el
  gatillo izquierdo es una guardia sostenida. Los menús por gatillo quedan para las manos vacías; los grips en los
  hombros los abren siempre (como BetterVR). `test_vr_gestures` 168 chequeos.
- **Después, los gatillos de BetterVR por defecto:** los gatillos mantenidos nunca abren un menú, tampoco con las manos
  vacías (el derecho saca el arma y carga); los menús rápidos son sólo los grips en los hombros.
  `SAVAGEWIND_VR_TRIGGER_MENUS=1` vuelve a activar los menús por gatillo con la mano vacía. La guía de controles y
  C09 / C11 lo dicen, en todos los idiomas. 171 chequeos.
- **Los menús rápidos por los hombros (reporte en el visor):** el grip mantenido en el hombro izquierdo sin arma afuera
  mandaba sólo la d-pad derecha, que el juego toma como el menú de armas (el de arcos necesita el arco tensado: ZR con
  ella); ahora sigue el flujo del menú del grip del arco. El filtro anti-sacudida ya no se come el ZR de un menú
  rápido. Con giro por pasos o sólo cabeza, el eje X del stick derecho se usaba para girar y no se podía elegir en un
  menú rápido; mientras haya uno abierto, el stick va al juego. 173 chequeos.
- **Los FPS en VR:** el overlay contaba frames del juego, un ojo cada uno, y mostraba el doble de lo que muestra el
  visor. En VR cuenta los frames del visor (uno por par estéreo; fake_xr: overlay 100,3 fps, visor 100,0 frames/s), y la
  resolución dinámica apunta a la frecuencia del visor, no a la del monitor. A ya no hace parry mientras la mano
  izquierda levantada cubre (esquema Quest).

## 2026-11-24 (la configuración abierta mientras se juega)

- **Ajustes > Mantener abierto al jugar** (activado por defecto; no en macOS ni en el Modo Juego de Steam): JUGAR suelta
  la sesión VR de la pantalla de inicio, el programa se reinicia como Savage Wind Configuration sola
  (`SAVAGEWIND_LIVE=1`, sin VR; en Linux el mismo proceso, así la AppImage sigue montada) y arranca el juego en un
  proceso propio. Cerrar la configuración deja el juego andando (en Linux espera a que termine, oculta).
- **Ajustes en vivo:** el juego lee `savagewind.ini` cada medio segundo (por su contenido) y aplica cada ajuste de la
  tabla de `set` que cambió, como lo hace `set` (`control_settings.c` control_settings_live): la página VR, render scale,
  upscaler, overlay... No el tamaño de ventana ni pantalla completa, ni lo que necesita reiniciar. La configuración
  también relee el archivo cuando lo escribe el menú del juego. Su página VR muestra las filas del visor mientras el
  juego corre en VR.
- **Una pestaña VR en los Ajustes de Savage Wind Configuration** (entre Video y Audio): las filas de la página VR, para
  ajustarlas antes de jugar o, con la configuración abierta, mientras se juega. Lo que se cambia ahí se guarda al
  instante (hasta cinco veces por segundo) para que el juego lo tome.
- Los sockets de control y de apps acompañantes ya no se heredan (una pantalla de inicio reiniciada retenía el puerto
  del juego).
- **Probado:** `tools/vr/test_vr_live_launcher.py` (fake_xr): JUGAR, la configuración reiniciada como `--config`, el
  juego en su proceso con el visor (343 frames de mundo en 2 s), un cambio en el archivo aplicado en vivo (separación de
  ojos 85, resolución 1080), la configuración sigue abierta al cerrar el juego. Windows compila pero no se probó acá.

## 2026-11-24 (reporte de Steam Frame: un ojo desfasado, ojos cruzados)

- **El reporte:** el ojo derecho seguido se desfasaba del izquierdo, y las cosas cercanas daban efecto de ojos cruzados.
- **La causa:** cada ojo se dibuja en su propio frame del juego, medio paso aparte, y cada frame rehacía el anchor
  (espacio de tracking -> mundo del juego) con la cámara de ese frame: el giro del stick, el giro propio de la cámara,
  el paso de Link y la posición del ojo delante de su cabeza cambiaban entre un ojo y otro, mientras que al visor sólo
  se le informa la pose trackeada de cada ojo. Un giro se veía como un ojo girado respecto del otro; un paso, como una
  profundidad falsa.
- **El arreglo** (`vr_camera.c`): el frame derecho dibuja con el anchor de su frame izquierdo, así los dos ojos miran
  desde el mismo lugar; las manos y el roomscale siguen usando el anchor actual. El compositor ahora recibe la pose
  trackeada de cada ojo, no la movida por la opción Separación de ojos. `SAVAGEWIND_VR_PAIR_ANCHOR=0`: como antes, para
  comparar. Lo que se mueve en el mundo (Link incluido) sigue mostrando su medio paso.
- **Probado** con un test nuevo, `tools/vr/test_vr_stereo_sync.py` (ojos a 0 m, así las dos imágenes deben coincidir):
  con el stick derecho apretado, antes 2-3 muestras (0,6-0,9°) de corrimiento lateral entre ojos, ahora 0; quieto, 0
  en ambos casos. `test_vr_eye_res.py` (1080 / 2160 / 1440 en vivo) y `test_vr_fixed_window.py` (ventana 1280x720)
  pasan; los escenarios stereo, firstperson, hud, snap, motion, walkdir y arms pasan (el conteo de pares estéreo falló
  una vez durante las pausas de captura y pasó al repetirlo). Falta verlo en un visor.

## 2026-11-23 (reporte sobre el rigging de los brazos)

- El jugador reporta que las muñecas siguen los controles, pero los brazos de Link quedan en posiciones poco naturales
  al mover o girar las manos (B01: implementación parcial, falla en el visor). En `vr_skel.c::solve_arm`, la orientación
  de la mano influye en el codo (`SAVAGEWIND_VR_ELBOW_FOLLOW`, por defecto 3) y el objetivo de la muñeca tiene un
  desplazamiento de 5 cm hacia atrás del control. Conviene comparar por separado movimiento y giro en el simulador y en
  el visor antes de cambiar cualquiera de los dos; es un punto probable para investigar, no una causa confirmada.

## 2026-11-23 (rendimiento en vivo en la página VR; escaleras)

- **Resolución de ojos en vivo (V08):** el juego dibuja al tamaño de los ojos sea cual sea la ventana (el arreglo de
  la Steam Frame), así que alcanza con cambiar el tamaño: un cambio en Opciones > VR > Resolución de los ojos (o `set
  vr_eye_resolution`) se aplica desde el cuadro siguiente y las swapchains del visor lo siguen
  (`tools/vr/test_vr_eye_res.py`: 1080, 2160 y de vuelta a 1440 jugando, sin que los ojos se corten). El rango de las
  opciones VR para `set` ahora es 0-4096 (cortaba en 400).
- **Rendimiento en la página VR (V18):** el overlay de FPS, Escala de render, Upscaler, su modo (con Dinámico: más
  chico cuando los cuadros van lentos) y Anti-aliasing, las mismas filas de las páginas de Video, junto a la
  resolución de los ojos.
- **Escaleras (C34):** en una (el bit 4 solo de los flags de movimiento) el stick de caminar se gira de la dirección
  de la vista a la de Link, como hook_FixLadder de BetterVR: adelante sube mire donde mire el jugador. El signo se
  probó en llano (`tools/vr/test_vr_ladder.py`, `SAVAGEWIND_VR_LADDER_TEST=1`: adelante camina según Link, cos 1,00,
  no según la vista; sin la variable, hacia la vista, cos 1,00); falta en una escalera real (no hay cerca de la
  partida de prueba).
- **G14** probablemente no haga falta: BetterVR toma la dirección de la guardia de hacia dónde mira Link, y acá Link
  gira hacia la vista al cubrirse. A comprobar en el visor.

## 2026-11-23 (B10: el rig de los brazos)

- **El reporte del jugador:** en el visor las muñecas seguían a las manos pero los brazos tomaban poses antinaturales.
  Una vista de Link desde afuera mientras los brazos se resuelven en primera persona
  (`SAVAGEWIND_VR_DEBUG_CAM="<atrás> <derecha> <arriba>"`) y un test de poses (`tools/vr/test_vr_arm_rig.py`: diez
  poses y la muñeca derecha girada de -150 a 150 grados) midieron el rig anterior: la guía del codo seguía todo el giro
  del control; el codo quedaba siempre bajo el hombro; los hombros nunca se movían; el giro del antebrazo se tomaba
  cuadro a cuadro sin continuidad ni límite.
- **El rig nuevo** (`SAVAGEWIND_VR_ARM_RIG=0`: el anterior, para comparar): la guía del codo como la de BetterVR
  (abajo, afuera y un poco atrás con el cuerpo) más hacia dónde apunta el control - solo su dirección, nunca su giro -
  suavizada en 0,1 s; el codo puede subir sobre el hombro con las manos arriba; las clavículas giran con una mano en
  alto o estirada desde la altura del pecho (hasta 20 grados, nunca con los brazos colgando); el giro del antebrazo es
  continuo de cuadro a cuadro (una pausa lo conserva), se suaviza hasta 110 grados por lado y vuelve al ángulo
  principal pasados 210.
- En el simulador: todas las poses resueltas (0,000 m), el codo dentro de 5 cm en todo el giro de muñeca, pasos del
  giro de antebrazo menores a 40 grados (sin saltos), clavículas a 20 grados y codos sobre los hombros con las manos
  arriba, sin la túnica en la vista. Falta verlo en el visor.

## 2026-11-23 (el alcance de los brazos; marcadores del HUD y la rueda de stamina en el HUD flotante)

- **P11, nadar:** jugado en el Dominio Zora (`tools/vr/play_water.py`, flags 0x410): la imagen del ojo muestra la
  superficie del agua desde justo arriba, siguiendo la cabeza de Link.
- **Para después:** C34 (escaleras: los flags de movimiento 0x10 / 0x12 marcan una escalera, pero el giro del stick
  ahí no se puede verificar sin poner a Link en una escalera en el simulador) y G14 (la guardia apuntada con la mano:
  todavía no se encontró la dirección de guardia del juego).
- **Brazos:** el ojo en primera persona 4 cm más adelante (22 cm) dejó las manos 4 cm más lejos de los hombros de
  Link, más allá de los 12 cm que el IK puede estirar un brazo (`test_vr_game.py` arms: 2,3 cm cortos). Ahora estira
  hasta 16 cm: 0,000 m.
- **H10, marcadores sobre el HUD flotante:** se parchea el mundo-a-pantalla de la interfaz (1.9.0 main+0xe1dde0,
  encontrado desde Projection::cameraPosToScreenPos de sead en main+0xeb44f8, su único llamador en juego) donde carga
  el resultado (sitio `ui_project`, main+0xe1de34). Nombres y marcadores se dibujan para todo el campo del ojo (45 a
  50 grados por lado) pero el panel del HUD cubre unos 30: quedaban corridos hacia el centro (un enemigo a 30 grados
  aparecía a 17). Ahora van donde la línea del ojo cruza el panel, como hook_PlaceScreenMarker de BetterVR (con el HUD
  siguiendo la mirada; `SAVAGEWIND_VR_UI_PROJECT=0` lo apaga). Es un sitio nuevo: el código del juego se vuelve a
  armar en el primer arranque.
- **H11, la rueda de stamina:** su llamador (main+0xe1ad80) pide un punto 1,8 m sobre los pies de Link, dentro de su
  cabeza en primera persona; ahí queda bajo los corazones (layout -482, +170, como BetterVR). Probado contra fake_xr
  por los contadores (`vr`: ui_stamina, ui_projected); la rueda todavía no se vio en una captura (la partida de prueba
  tiene la stamina llena).

## 2026-11-22 (Steam Frame: el mundo pixelado y los ojos que no se fusionan)

- Un tester con Steam Frame standalone (la AppImage aarch64): el mundo se veía pixelado con cualquier resolución de
  ojos o escala de render (los menús nítidos) y los ojos no se fusionaban (fatiga visual). La causa: ahí el sistema
  deja la ventana del juego de su propio tamaño, el juego dibujaba el mundo a ese tamaño y el frustum de la cámara
  tomaba la forma de la ventana en vez de la de la imagen de los ojos. Ahora el juego dibuja al tamaño de los ojos sea
  cual sea la ventana (device.c; la ventana muestra esa imagen escalada para entrar), el frustum toma la forma de la
  imagen de los ojos (xr_vulkan.c) y, con el HUD en la imagen, los ojos reciben una copia de la imagen del juego, no
  la ventana (exec.c).
- Probado contra fake_xr con la ventana fija en 1280x720 (`tools/vr/test_vr_fixed_window.py`): el juego dibuja a
  1374x1440, las swapchains de los ojos son de 1374x1440 y el desplazamiento entre ojos es el mismo que con la ventana
  con forma de visor (dx -3); antes, 1280x720 y el desplazamiento al doble (dx -6). Falta verlo en el Frame.
- La suite después de integrar la rama de la release: pasan 19 de 20 (agacharse, los menús de pausa y `swing_hits`
  fallaron una vez y pasaron al repetirlos). Queda: en `test_vr_game.py` arms, cada muñeca a 2,1-2,3 cm de su control
  contra un límite de 2 cm, igual sin este cambio (antes de la integración pasaba).
- El trabajo sin commitear (Snapdragon GSR, el overlay manteniendo el botón menú, ojos a 1440 líneas) revisado, la
  opción de resolución de ojos arreglada (elegir 1080 guardaba el 1440 por defecto), traducido a los otros 12
  idiomas y commiteado.

## 2026-11-22 (Beta 1 fixes de Savage Wind, BetterVR 1.0.2, el PC Maker; release vr-2026.11.22)

- **Upstream:** integrados los "Beta 1 fixes" de Savage Wind (2ae4b39: bindings de lock-on y menús, el mapa en
  ultrawide, los compute shaders leyendo copias de sus constant buffers, la fila "Magnesis: acercar", reintento de un
  compilado que se cae).
- **BetterVR 1.0.2:** montado y con la mano vacía, el gatillo derecho calma al caballo (L) en vez de sacar el arma
  (I08; `test_vr_gestures` 162 chequeos). Sus otros dos cambios no hacen falta acá: el parpadeo de los objetivos de
  las runas es un parche FPS++ de Cemu, y el pelo y el casco al mirar arriba no pueden aparecer con la cabeza oculta
  por sus huesos. Las banderas de material que encontró (bit 4 de las opciones de vista, el Z pre-pass) son la pista
  para B08, la sombra de la cabeza.
- **El PC Maker** (rama de otro agente, 098e8ba) integrado, con dos arreglos: con SAVAGEWIND_HIDDEN ningún diálogo de
  error deja colgada una prueba (ni el del runtime ni el del lanzador del AppImage), y el lanzador le pasa TERM / INT
  / HUP al juego y conserva la entrada de la terminal (probado con un runtime de prueba).
- **Las opciones de VR en todos los idiomas:** los 119 textos de Opciones > VR y su guía de controles traducidos a los
  otros 12 idiomas del menú; `tools/i18n_check.py` vuelve a pasar (el workflow Tests fallaba en main desde el
  2026-11-21).
- **Release:** `vr-release.yml` también arma el zip de Windows (make dist VR=1 en un runner de Windows) y ejecuta el
  AppImage x86_64 montado con FUSE antes de adjuntarlo. Sus primeros builds encontraron tres bugs de empaquetado,
  todos arreglados: la libjsoncpp del loader de OpenXR nunca se empaquetaba (vr-2026.11.21 necesita la del sistema),
  el AppImage de Steam Frame traía un loader x86-64, y el lanzador nuevo pisaba el fd 3 de keepalive del runtime del
  AppImage (se desmontaba debajo del juego). El AppImage x86_64 publicado pasa los 16 escenarios de VR (82 chequeos).
- **Pruebas (Linux, RTX 3090, fake_xr):** todas las unitarias (VR, Maker, bindings); `test_vr_game.py` 16 escenarios
  sobre la build nueva (dos chequeos que fallaron mientras otro juego usaba la misma GPU pasan solos). El AppImage
  publicado vr-2026.11.21 pasa los mismos 16 escenarios (83 chequeos) con su propia carpeta de datos.

## 2026-11-21 (la tabla como lista de control; docs en inglés y español; el build de Linux)

- [FEATURES.es.md](FEATURES.es.md) / [FEATURES.md](FEATURES.md) se generan desde [features.py](features.py): cada
  feature tiene tres controles, implementada, validada por las pruebas automáticas de la IA y validada por una persona
  con el visor. La columna humana sale solo de lo que reporta el jugador.
- Las docs están en inglés por defecto con la versión en español al lado (`*.es.md`); se pusieron al día las que
  estaban desactualizadas (README, instalación, el plan, la lista de lo que falta de BetterVR, la checklist, ahora una
  guía corta de cómo probar y reportar).
- Linux: `tools/linux/package.sh` arma el AppImage con VR (`make appimage VR=1`): trae el loader de OpenXR y arranca en
  VR. `.github/workflows/vr-release.yml` lo compila en GitHub y lo sube a un release: publicado en vr-2026.11.21
  (`Savage_Wind-VR-0.6.0-alpha.6-x86_64.AppImage`, con `libopenxr_loader.so.1` adentro). No probado en un Linux con
  visor.

## 2026-11-21 (lo que faltaba de BetterVR, primera tanda)

- **Lanzar con la mano:** la acción de lanzar lo levantado de 1.9.0 (su calc_ main+0xc76f54, del vtable 0x1cd4e20
  hallado por los parámetros ThrowSpeedF / ThrowSpeedY / SquatThrowSpeedF) llama a main+0xc76d60 en el cuadro de
  lanzamiento de su animación, que arma la velocidad en sp + 4. El parche `_grab_throw` (0xc76e20) la pasa a
  `vr_grab_throw`: con el gatillo derecho soltado durante un tirón de la mano, va la velocidad de la mano (la más
  rápida de los últimos 0,1 s, en el mundo, hasta 1,2 veces la del juego). "Cargando algo" es el bit 17 de player +
  0xc40, que pone la acción de levantar (main+0xc7721c, animación GrabUp) y saca el lanzamiento. Generado y compilado
  (233 sitios); no probado en juego: el save de prueba no tiene bombas ni nada para levantar cerca (test_vr_throw.py
  queda para un save que lo tenga).
- **Lo levantado en la mano:** en primera persona, el modelo sobre la cabeza va a la mano derecha (achicado a la
  mitad, la lista de BetterVR) o entre las dos manos. Mismo límite de prueba.
- **Cuerda del arco:** los huesos String_L_2 / String_R_2 del arco (hallados: 5 y 9 en Weapon_Bow_001) van a la mano
  que tensa. test_vr_bow pasa; en la captura del ojo la cuerda va del extremo del arco hacia la mano.
- **Sin sacudida de cabeza:** Y o ZR sin arma / arco encima (los modelos que vr_skel ve en las manos y la espalda)
  no llegan al juego. test_vr_bow y gestures pasan (no bloquea cuando hay).
- **Opciones:** Preset de confort (Suave, Equilibrado, Inmersivo), Zona muerta de los sticks (test_vr_input_map: 61),
  Corregir la rotación de los controles (el arreglo de BetterVR para el runtime Oculus), Guía de los lugares del
  cuerpo (con "siempre", fake_xr recibe 5 discos más por cuadro), Trayectoria del arco con modos, página Guía de
  controles. Perfiles de Steam Frame, Pico y Vive Cosmos.
- **Escalando:** el ojo iba adelante de la cabeza de Link, o sea dentro de la roca. Ahora va 0,3 m detrás de su
  cabeza (hacia donde mira su cuerpo). En el simulador, caminando contra la roca grande del Plateau hasta trepar
  (banderas 0x90): `climb_eye` 0,96 y la captura muestra la pared desde afuera.
- test_vr_game gestures: el chequeo esperaba el texto de antes del esquema Quest; arreglado.

## 2026-11-21 (silbido con los gatillos; opciones que no hacen nada en VR)

- **Silbido:** las dos manos a menos de 28 cm de la boca y los dos gatillos apretados (con los grips a 20 cm no te
  salía). Con las dos manos ahí, los gatillos no hacen otra cosa (ni cubrir, ni atacar, ni parry). `test_vr_gestures`
  (144).
- **Opciones:** en VR el visor fija la forma de la ventana, la frecuencia y el campo visual, y la ventana no es lo que
  ves: las filas de Video que no hacen nada ahí (pantalla completa, modo, monitor, tamaño de ventana, rellenar
  pantallas anchas, HUD en los bordes, campo visual, fps, VSync) ya no aparecen con VR. Nueva fila VR > Resolución de
  los ojos (1080, 1440, 1800, 2160; desde el próximo inicio; antes solo `SAVAGEWIND_VR_HEIGHT`): en fake_xr con 1440
  la ventana queda en 1374x1440. `test_vr_options` pasa. Lo que sí cambia la imagen en VR: el preset de gráficos y
  Video avanzado (escala de render, distancia de dibujado, sombras, anti-aliasing...).
- Revisado: arranca con VR y pasa la pantalla de inicio (el arreglo del cierre al iniciar, ahora con VR de verdad).

## 2026-11-20 (parry con el gatillo, menús de arco y flechas, la flecha sobre el arco, eventos lentos)

- **Eventos lentos (la causa):** en tu log, Demo040_0 (aparece el cofre) y Demo000_0 (abrirlo) iban a 38-46 fps
  dibujando lo mismo que el juego normal. El perfilador (prof, swprof) en el despertar de la nueva partida en fake_xr:
  el hilo que traduce los dibujos pasaba 18,8 ms por cuadro en "draw/pre", casi todo dentro de `event_at_30`
  (framepace.c), que VR pregunta en cada dibujo durante un evento (vr_world_view) y que leía una variable de entorno
  con getenv cada vez. Ahora la lee una vez. El despertar: de 88 a 260-318 fps (fake_xr, sin tope). Esto estaba desde
  antes de esta semana: cualquier evento en VR iba lento.
- **Gatillo izquierdo:** cubre y, al apretarlo, hace parry (A 0,06 s después de levantar el escudo). A mientras
  cubrís ya no hace nada (era el parry del juego). B ahora es un toque: mantenido ya no corre (correr: L3).
- **Grip derecho mantenido:** el menú de arcos (el arco tensado, ZR, y 0,3 s después la cruceta a la derecha); antes
  abría el de armas. Con el arco afuera, el grip izquierdo mantenido abre el de flechas (cruceta a la izquierda). Al
  soltar, B con ZR todavía apretado cancela el tiro: no sale flecha.
- **La flecha sobre el arco:** mientras tensás, el modelo de la flecha se gira sobre la línea de la mano de la cuerda
  a la del arco (por donde sale). En fake_xr: sin esto quedaba a 66° de esa línea; con esto, 0°. El tiro sigue
  saliendo por esa línea (test_vr_bow pasa).
- **Ventana del objeto nuevo arriba a la izquierda y deformada:** no se pudo reproducir; hace falta una captura.
- `test_vr_gestures`: 142.

## 2026-11-20 (controles propios para el Quest; la ventana del objeto nuevo; opciones en el juego)

- **Esquema Quest (nuevo predeterminado):** A acepta (A), B cancela / guarda / corre (B), stick derecho arriba salta
  (X), gatillo derecho usa lo de la mano derecha (ataque, arco, runa) y mantenido 0,6 s abre el menú de armas,
  gatillo izquierdo cubre / fija (ZL) y mantenido 0,7 s abre el de escudos, grip derecho lejos del cuerpo saca el
  arco y mantenido abre el de arcos, grip izquierdo agarra, Y la runa, X el mapa, el botón de menú la pausa. Los
  lugares del cuerpo siguen igual. Los íconos de los avisos siguen este esquema (saltar: el stick derecho arriba del
  juego). `SAVAGEWIND_VR_CONTROLS=bettervr` vuelve al de BetterVR. `test_vr_gestures` (133) y `test_vr_bow` pasan.
  Contra: mantener el gatillo izquierdo más de 0,7 s ya no cubre (abre el menú); para cubrir largo, la mano levantada
  con el escudo.
- **Ventana del objeto nuevo:** no se pudo reproducir (la partida de prueba no tiene un objeto nuevo a mano). En tu
  log, al recibir el objeto el juego pasó a la pantalla virtual y el mouse se tomó y soltó varias veces (una pantalla
  de menú). Ahora el log dice por qué un evento va a la pantalla virtual (`[vr] event ... on the virtual screen:`).
  De paso: el despertar de la nueva partida (Demo102_0) iba a la pantalla virtual porque la detección del visor de la
  Pizarra se disparaba con sus shaders; en un evento ya no cuenta. Ese evento en 3D es pesado (11 ms por cuadro desde
  la cabeza de Link, 44 pares por segundo en fake_xr), es la escena.
- **Opciones de calidad en el juego:** ya están: Menú → Sistema → Opciones (Video, Video avanzado, VR).

## 2026-11-20 (en el Quest: correr con L3, eventos a 30 fps, el arco, íconos del Quest)

- **L3 mantenido corre** (B mientras se mantiene, después de 0,25 s; un toque sigue siendo agacharse). El visor de la
  Pizarra pasó a R3 mantenido (antes R3 mantenido abría el mapa, que ya está en X mantenido).
- **Eventos a 45-48 fps:** en tu log, Demo017_0 (y Demo002_0) bajaron de 180 a 48-97 fps. Esos eventos se muestran en la
  pantalla virtual (el juego pone su estado de pausa), y ahí cada cuadro del juego esperaba un cuadro del visor y el
  final del anterior: con la latencia quedaba en la mitad. Ahora, en modo estéreo, la pantalla virtual va como el
  juego: dos cuadros del juego por cuadro del visor (el primero no se manda). Simulador, el despertar de la nueva
  partida (Demo102_0): de 95-100 fps a 175, y el tramo de 45 a 87-110.
- **Arco:** no se pudo reproducir (test_vr_bow pasa). Punto frágil arreglado: si en un cuadro el juego no mostraba el
  arco en la mano izquierda, el gesto lo daba por guardado y el gatillo derecho mandaba atacar (sacaba la espada en
  vez de tensar). Ahora el arco sacado con el gesto sigue siendo el arco mientras no se vea otra cosa en las manos.
  Cada gatillo derecho deja en el log qué hizo y qué mostraba el juego en las manos.
- **Íconos del Quest:** con los controles de VR (Botones en Automático) los avisos del juego se dibujan como los
  botones del Quest que hacen cada cosa (A, B, X, Y, LT, RT, L3, R3, menú); en menús y diálogos, las letras tal cual.
  Dibujados por Savage Wind (nada de Meta). Revisado con el volcado de la hoja de glifos en el simulador.

## 2026-11-20 (en el Quest: Magnesis no sube ni baja y es muy sensible; el parry no sale nunca)

- **Magnesis:** con la muñeca (como BetterVR) iba a los costados con nada y casi no subía ni bajaba. Probé después la
  dirección del brazo desde el pecho: con la mano cerca del cuerpo los ángulos salían igual de desparejos (subir 25 cm
  la mano subía 0,5 m el objeto). Ahora cuenta lo que la mano se movió desde que agarraste (suavizado 0,1 s, medido
  desde los pies de Link para que caminar no lo mueva): 0,6 m de mano a un costado lo giran un radián alrededor de
  Link, y hacia arriba lo suben tanto como está de lejos. Simulador (espada a 7 m, con 0,5 m): mano 25 cm arriba,
  +3,5 m; 30 cm a cada lado, ±35°, y volvió al centro; la muñeca sola, nada; el stick, de 2,5 a 20 m.
  `SAVAGEWIND_VR_TRACE_MAGNESIS=1` escribe en el log lo que se movió la mano y lo que se le dio al juego.
- **Parry:** 18 cm en 0,15 s a 1,6 m/s no salía nunca. Ahora 10 cm en 0,2 s a 1 m/s, hacia adelante o alejándose de
  la cabeza.

## 2026-11-20 (en el Quest: parry muy sensible; Magnesis movido con las manos)

- **Parry:** bastaba que la velocidad de la mano izquierda subiera 35 m/s² entre dos cuadros mientras cubrías, y el
  temblor del seguimiento o un movimiento chico lo lograban. Ahora hace falta empujar el escudo hacia adelante
  (horizontal, hacia donde mirás) 18 cm en 0,15 s, a 1,6 m/s o más, con 0,6 s entre parries.
  `test_vr_gestures`: el temblor, un empuje lento y un barrido de costado no hacen parry; un empujón sí.
- **Magnesis con las manos (como BetterVR):** mientras Magnesis sostiene algo, el objeto cuelga de la mano derecha en
  un palo imaginario: sigue sus movimientos y gira e inclina con hacia dónde apunta. El stick derecho solo lo acerca o
  lo aleja; no gira la vista. Se escribe en la acción de Magnesis del juego (distancia, altura, dirección), hallada
  con fnprof y `mem path` (re-notes). La cámara del juego gira sola para seguir al objeto; eso giraba la vista y, con
  ella, la mano en el mundo, y el objeto se escapaba de costado. Ahora, mientras tanto, cualquier giro de la cámara del
  juego se compensa en la vista. `SAVAGEWIND_VR_MAGNESIS_HAND=0` deja los controles del juego. Simulador (la espada
  a 7 m): inclinar la mano 20° la subió 2,15 m, girarla 25° a cada lado la llevó ±24° y al volver al centro volvió;
  stick arriba 1 s, a 20 m; abajo 1,5 s, a 3 m; stick a la derecha, sin giro; B la soltó.

## 2026-11-20 (en el Quest: ZL gira 180°, Magnesis no agarra, cadenas que se sacuden)

- **ZL gira la vista 180°:** ZL sin objetivo pone la cámara del juego detrás de Link, y Link puede estar mirando para
  cualquier lado (por ejemplo después de caminar hacia atrás). Ahora, en primera persona, un giro propio de la cámara
  del juego más rápido que 90°/s, con el stick derecho quieto, no gira la vista: se compensa en el giro de la vista.
  El juego camina a Link según la vista dibujada, así que el stick sigue yendo hacia donde mirás.
  `SAVAGEWIND_VR_KEEP_VIEW=0` lo apaga; el campo de `vr` `kept_turns` cuenta las compensaciones. Simulador: después
  de caminar hacia atrás, un toque de ZL giraba la vista 179,9° y ahora 3,5-6°.
- **Magnesis:** el juego además traza un rayo propio por el centro de la imagen y usa la mano de Link (la de la
  Pizarra Sheikah). Con el campo descentrado de cada ojo, el centro de la imagen no es donde mirás, y con la mano de
  Link movida al control, apuntando a otro lado, no agarraba nada. Probado en `fake_xr` estéreo: solo la mano o solo la
  cabeza no agarraban; con campo simétrico y los brazos sin mover, la cabeza sola levantó la maza 16 m. Ahora:
  - mientras hay una runa apuntada, cada ojo usa un campo simétrico: el centro de la imagen (la mira del juego) es
    hacia donde mira la cabeza;
  - mientras hay una runa apuntada, los brazos de Link quedan con la animación del juego;
  - las runas se apuntan siempre con la mira (la cabeza); se sacaron el rayo amarillo y la opción "Apuntar las runas
    con la mano".
  `test_vr_rune_aim` reescrito: la selección queda en el centro (0,5 0,5), no sigue a la mano y no se dibuja rayo
  (pasa en estéreo).
- **Cadenas y objetos que se mueven solos:** el par estéreo daba 95% del tiempo de juego al cuadro izquierdo y 5% al
  derecho. Los solvers de física corrigen el error de una restricción como error / paso, así que un paso 19 veces más
  corto que el siguiente patea las cadenas y las pilas de objetos. Ahora el par se reparte parejo (50/50): el juego
  corre como en plano a doble cuadro, igual que los ojos alternados de BetterVR. Cada ojo muestra su propio momento,
  medio paso aparte. `SAVAGEWIND_VR_PAIR_SECOND=<0..0,5>` prueba otra proporción. Simulador: caminar en todas las
  direcciones va bien y quieto no se desliza (0,00 m). Las cadenas en sí no se probaron (no hay cadenas en la partición
  de prueba).

`make VR=1 test-vr` y `test_vr_swing_hits` pasan.

## 2026-11-20 (en el Quest: sombras que parpadean en el ojo izquierdo, ataques y agachadas solos)

Reportado: el ojo izquierdo tiene sombras que aparecen y desaparecen (el derecho bien); Link ataca con movimientos leves
de la mano; se agacha solo con el jugador parado.

- **Sombras:** el atajo que deja al ojo derecho reusar los mapas de sombra del izquierdo (`SAVAGEWIND_VR_SHADOWS_ONCE`)
  hacía parpadear el **izquierdo**. Medido en `fake_xr` en estéreo con la cabeza quieta (60 capturas por ojo, píxeles
  que saltan más de 40 de un cuadro al siguiente): ojo izquierdo 2,8% con el atajo contra 0,4% sin él; el derecho ~1,9%
  en los dos casos. Las pasadas de sombra del juego parecen construir sobre los mapas que dejó el cuadro anterior, y las
  del ojo derecho salteadas ya no lo hacen. Ahora apagado por defecto (`=1` lo prende). `test_vr_shadows` ya no exige
  que el atajo suba los cuadros por segundo (hoy daba -13%).
- **Ataques:** el análisis de tajos y estocadas (el de BetterVR) toma un giro rápido de muñeca por un tajo (7 rad/s, la
  mano casi sin moverse). Para apretar el ataque del juego y prender el sensor del arma ahora además pide que la mano
  recorra de verdad (pico de 2 m/s en un tajo, 1,5 m/s en una estocada; un giro de muñeca no llega a 1) y un arma cuerpo
  a cuerpo en la mano de Link (sin arma, el botón de ataque la desenvaina). Lo descartado se cuenta en `swings_ignored`
  (campo de `vr`). `test_vr_swing_hits`: su tajo era solo un giro sobre el lugar; ahora la mano también recorre 0,5 m.
- **Agacharse:** Link no se agachaba: era la vista. La cámara sigue la altura de la cabeza de Link (para bajar al
  agacharse, nadar o montar), y la animación de ataque baja su cabeza 33 cm por medio segundo: cada ataque falso bajaba
  la vista como si se agachara. Ahora la vista sigue a la cabeza solo con las banderas de movimiento de agachado, nadando
  o a caballo.

Probado con el simulador de manos (estéreo): giros de muñeca y movimientos chicos sin arma o con arma → ignorados, sin
ataque; tajos reales (la mano 0,5-0,8 m en 0,2 s) → atacan; la altura del ojo queda en 1,55 m al atacar (antes bajaba a
1,22) y baja a 0,87 m al agacharse con el clic del stick izquierdo. `make VR=1 test-vr` pasa; `test_vr_game --scenario
motion` y `test_vr_swing_hits` pasan.

## 2026-11-20 (en el Quest: Link no giraba con la vista, el stick atrás avanzaba)

Reporte: al girar (la cabeza o el stick derecho) la vista gira pero Link sigue caminando para el mismo lado; a veces el
stick avanza siempre, aunque se empuje atrás; cajas y rocas se mueven solas.

Reproducido con el simulador de manos **en estéreo** (el modo del visor): con el stick atrás, con la cabeza girada 90°
a cualquier lado o después de girar con el stick derecho, Link corría siempre hacia el mismo lado (~32°, hacia donde
miraba al empezar) y, quieto, se deslizaba unos centímetros. En mono todo andaba (los tests de `test_vr_game.py` corren
en mono: no lo veían). Descartado: el giro del cuerpo hacia la vista (`SAVAGEWIND_VR_BODY_FOLLOW=0`, igual).

Causa: en estéreo cada par de cuadros (uno por ojo) avanza el tiempo del juego una vez: el izquierdo tomaba todo y el
derecho **0,001** de un cuadro de consola. El jugador y la física del juego no aguantan ese paso: Link no giraba hacia
el stick y lo que se apoya derivaba (con un paso así, cualquier cosa que se mueva en ese cuadro tiene velocidades
enormes: es lo más probable detrás de las cajas y rocas que se mueven solas). Arreglo (runtime/vr/vr_pair.h): el
cuadro derecho toma el 5% del tiempo del par y el izquierdo el 95% (probado: con 2% ya anda). Los dos ojos ven casi el
mismo momento (0,5 ms de diferencia a 90 Hz).

Probado en estéreo: atrás camina atrás (180°), la cabeza girada 90° a la izquierda o la derecha camina hacia donde
mira (0,1°), después del stick derecho también, y quieto no se mueve (0,00 m). `test_vr_pair` actualizado.

Sin confirmar: las cajas y rocas que se mueven solas (no hay una cerca del punto de prueba) y los "brazos estirados"
que se ven.

## 2026-11-20 (botones del Quest en los menús)

Reporte: el mapeo de botones confunde. Revisado contra los bindings de BetterVR para Touch (Quest;
`src/utils/controller_bindings.h`). En juego coincide: stick izquierdo mover (clic agacharse / catalejo), derecho girar
(clic inventario / mapa), B saltar, A interactuar / correr, Y izquierdo runa, gatillos usar lo de cada mano, grips
agarrar o los lugares del cuerpo. El error: BetterVR tiene **otro mapeo en los menús** y acá los gestos seguían
activos dentro del inventario, el mapa y los diálogos: B mandaba saltar (X) en vez de volver, el gatillo derecho
atacaba (Y: ordenar), A actuaba recién al soltarla y los grips mandaban A. Además los íconos de los botones salían de
teclado ("Más rápido [espacio]") porque los controles del visor no contaban como control.

Arreglo: en los menús (estado de pausa 2, el mapa, la pantalla de título, un diálogo) los botones van por su letra
como en BetterVR: A elige, B vuelve (y acelera el texto), X sostiene, Y ordena, gatillos L / R (pestañas), clic del
stick derecho cierra el inventario (+) o el mapa (-), sin gestos (`vr_pad_menu_buttons`, runtime/vr/vr_input_map.h).
Un botón apretado al abrir o cerrar un menú no cuenta hasta soltarlo. Usar los controles del visor pone los íconos de
control (letras de Nintendo). Probado con el simulador: clic derecho abre el inventario, gatillo derecho pasa a la
página siguiente, B cierra; clic mantenido abre el mapa y al soltarlo sigue abierto, B lo cierra; ya en juego B salta.
Test unitario `test_vr_input_map` (59 comprobaciones).

En juego, los íconos siguen siendo las letras del juego: su X (saltar) es la B derecha, su B (correr / guardar) la A
derecha mantenida, su Y (atacar) el gatillo derecho. BetterVR tiene lo mismo.

## 2026-11-20 (en el Quest: Link caminaba solo y la vista se separaba)

Reporte jugando en el visor: la vista quedaba dentro de una roca o separada del cuerpo, y Link caminaba solo sin tocar el
stick. Causa: la escala de habitación. Con la cabeza a más de 10 cm del ojo de Link empuja el stick hacia la cabeza y,
mientras tanto, deja el ojo quieto en el mundo moviendo el centro de la habitación con cada paso de Link, en cualquier
dirección. Si Link no podía llegar (una roca adelante) o algo lo movía para otro lado (la corriente, una pendiente), la
distancia no se cerraba nunca: el stick seguía empujando y la vista quedaba lejos de él.

Arreglo (runtime/vr/vr_camera.c): el centro sólo acompaña la parte del paso de Link que va hacia la cabeza, sin pasarse;
y si en 0,7 s no se acerca 2 cm, o la cabeza queda a más de 60 cm, la vista vuelve sobre Link y deja de caminar (log
`[vr] roomscale: Link could not reach the head`). Probado: `test_vr_roomscale.py` pasa (0,52 m caminados por un paso de
50 cm); contra una pared de la meseta, con la cabeza 40 cm adentro, Link no avanza, la vista vuelve a 0,18 m de él (el
ojo adelante de la cabeza) y el stick deja de empujar.

## 2026-11-20 (silbido, menú rápido, arrojar el arma: jugado)

`tools/vr/play_misc.py <partida>` (jugar, no test): en la meseta, con el simulador de manos.

| Qué | Cómo | Resultado |
|---|---|---|
| Silbido | las dos manos ahuecadas en la boca (8 cm adelante y 10 cm abajo de los ojos), los dos grips | el control manda d-pad abajo (`controller_buttons` 0x8000) mientras se mantiene; no hay caballo registrado en la partida, así que no viene ninguno |
| Menú rápido | la mano derecha sobre el hombro derecho, grip mantenido 1,2 s, stick derecho a la derecha, soltar | se abre (estado de pausa 4, la pantalla 0x52 dibuja) en la pantalla virtual con las armas; al soltar se cierra y queda equipada la elegida (porra boko) |
| Arrojar | con el arma afuera, la mano sobre el hombro, gatillo derecho mantenido (Link levanta el arma), un tajo hacia adelante y soltar | el arma sale volando hacia adelante (se ve en el aire), la mano queda vacía y el gesto pasa a "nada en la mano" |

El log de modelos (`SAVAGEWIND_VR_LOG_MODELS`) deja de nombrar el arma arrojada: para medir dónde cae hay que seguir el
actor nuevo, no el modelo del arma en la mano.

## 2026-11-20 (Magnesis, nadar, planeador: jugado)

Todo con el simulador de manos contra fake_xr, en estéreo. Herramientas nuevas (jugar, no tests de pasa/falla):
`tools/vr/play_magnesis.py <partida>` y `tools/vr/play_water.py <partida>`.

| Qué | Dónde | Resultado |
|---|---|---|
| Magnesis con la mano | la meseta: la maza soltada con el gesto de la cadera derecha | elegida en el menú de runas (Y izquierdo mantenido + stick derecho a la izquierda: el imán en el HUD), usada con Y, la mano apuntada a la maza (su posición leída del log de modelos), agarrada con el gatillo derecho y levantada con el grip mantenido y la mano arriba: subió de y 249,9 a 271,0 (21 m en 2 s: la subida es de velocidad, mientras la mano está arriba) |
| Nadar | Zora's Domain (`SAVAGEWIND_TEST_WARP=3315.61,255.64,-501.00`), buscando agua alrededor | **bit de nadar confirmado**: flags `0x410` (1 << 4 \| 1 << 10); 6 m nadados con el stick; el ojo a 0,25 m sobre la posición de Link: la vista a ras del agua, las manos debajo (imagen del visor) |
| Planeador | desde 40 m sobre Zora's Domain, salto y salto otra vez en el aire | la partida lo tiene: flags `0x8002` (en el aire + **planeador, 1 << 15, confirmado**); al aterrizar vuelve a 0x18000001 |
| Mirar abajo | la meseta, cuello simulado | a 40° se ven manos, pies y la correa; a 70° el pecho (lo normal de un cuerpo en VR) |

Observado, sin cambiar: planeando, los brazos de Link siguen a los controles (no sostienen la manija del planeador).

Palmeo al caballo: siete corridas más de `play_horse.py` sin montar (antes 2 de 3). Link llega a subirse (flags
`0x80000000`, el caballo corcovea) pero lo tira aunque se lo calme con L; con la resistencia de la partida (una rueda)
no alcanza para domarlo, y las dos veces que montó fueron caballos que no corcovearon. El palmeo sigue cubierto solo por
el test unitario; `play_horse.py` ahora palmea apenas monta y cuenta las trazas `[vr] riding: L (pet the horse)`.

`handsim.py`: reintenta el reemplazo del archivo en vivo cuando fake_xr lo tiene abierto (Windows lo rechazaba).
Traza nueva con `SAVAGEWIND_VR_TRACE_GESTURES=1`: `[vr] riding: L (pet the horse)` en cada palmeo a caballo.

## 2026-11-20 (a caballo; revisión del trabajo de otra IA)

### Revisión de lo hecho con otra IA (Codex)

| Cambio | Revisión |
|---|---|
| Commit `4b08705`: `vr` informa por mano `*_hand_active` / `*_hand_valid` / `*_hand_tracked` (sección siguiente) | correcto: pide el estado de la acción de pose y localiza el espacio bajo el lock de entrada; los tests `arms` y `lost` lo cubren. Es lo que hace falta para el diagnóstico de los controles reales del Quest |
| `test_vr_game.py`: `vr` con 60 s de espera | correcto: una lectura de GPU para las capturas de fake_xr puede frenar el presentador más de los 10 s por defecto |
| `test_vr_bow.py`: `--capture-every` (30 por defecto) y 60 s de espera | correcto: con capturas continuas el arco no llegaba al disparo |
| Jugado por Codex (fake_xr): caminar 5,64 m, dirección relativa a la vista con la cabeza girada 90°, agacharse 1,55 → 0,88 m; arco: la flecha siguió la línea de las manos (−19,5° contra −20,1° esperados), puntos de trayectoria solo tensado; runas por la mano (tres alturas, cielo / suelo) y por la cabeza; runa desde la cadera izquierda + gatillo derecho como A | coincide con lo medido acá |
| Scripts de exploración del caballo (`build/vr/codex_horse_*.py`, locales) | encontraron caballos en el establo Dueling Peaks pero no llegaron a montar: los del corral no se montan |

### A caballo (jugado, fake_xr, estéreo)

Herramienta nueva `tools/vr/play_horse.py <partida>`: aparece junto al establo Dueling Peaks, busca el caballo libre
más cercano (posición en vivo por `SAVAGEWIND_VR_LOG_MODELS=Horse_Link`), aparece agachado detrás de él según hacia
dónde se movía, presiona A y lo calma con L si corcovea, hasta que los flags digan "a caballo"; después cabalga.

| Qué | Resultado |
|---|---|
| Montar un caballo salvaje | logrado (a los ~13-28 intentos: huyen). Los del corral del establo no se montan |
| Bit "a caballo" | **confirmado en Switch**: flags `0x100000` (1 << 20), como el enum de BetterVR |
| Caminar con el stick | 7,4-12,7 m en 3 s |
| Espuela (A derecho, BetterVR) | más rápido: 11 m en 2 s |
| Freno (grip izquierdo = B) | 0,02-0,04 m/s en menos de un segundo |
| Altura del ojo montado | en la cabeza real de Link: ~2,9 m sobre el suelo (posición del jugador a 2,35 m, la cabeza 0,57 m más arriba); el giro del cuerpo no se aplica a caballo |
| Imagen del visor montado | pasto, árboles y las manos; el cuello del caballo no entra porque la cabeza simulada mira hacia donde mira la cámara, no hacia donde va el caballo |

Observado, sin cambiar: el grip izquierdo mantenido frena y, con el caballo ya quieto, el juego desmonta (en BOTW B
detenido = bajarse; BetterVR mapea igual). El palmeo para calmar (L) no se llegó a ver en el juego: Link se había
bajado antes (sigue cubierto por el test unitario). Un caballo salvaje recién montado tira a Link a los pocos
segundos si no se lo calma.

## 2026-11-20 (diagnóstico de controles)

- El comando `vr` ahora separa, para cada mano, acción de pose activa, pose válida y pose rastreada
  (`left_hand_*`, `right_hand_*`). Una sesión FOCUSED podía decir `controllers: true` aunque los controles de Quest no
  dieran posición. La simulación de manos no altera estos campos: muestran el estado de los controles reales.
- Probado: `make VR=1 -j8` y escenario `arms` de `test_vr_game.py` con `fake_xr`: ambas manos activas, válidas y
  rastreadas; 46 cuadros con los dos brazos resueltos, error máximo de muñeca 0,000 m. El escenario `lost` confirmó
  los seis campos en `false` tras perder la sesión y que el juego sigue en plano; `make VR=1 test-vr` pasó (1901
  comprobaciones). Falta verificar esos campos con los controles reales de Quest en la mano.

## 2026-11-19 / 20

### Probado en el visor real (Meta Quest 3 por Virtual Desktop, RTX 3090)

| Qué | Resultado |
|---|---|
| Crash "device lost" (GPU) a los pocos segundos de empezar | **Arreglado y confirmado**: ~3 min en dos sesiones sin pérdida del dispositivo (antes, segundos). Causa: Virtual Desktop envía sus propios timers de GPU en la cola de Vulkan de la sesión dentro de `xrBeginFrame`, sin sincronizar con nuestro hilo de grabación. Ahora todas las llamadas OpenXR que pueden enviar trabajo van bajo el lock de la cola (`XRQ`, runtime/vr/xr_vulkan.c) |
| Sesión | FOCUSED, 90 fps estables |
| Estéreo | 90 pares por segundo (el juego a ~180 fps internos) |
| Catalejo | pasa a la pantalla virtual y vuelve al 3D |
| Brazos con manos simuladas sobre el visor real | ambas muñecas en su objetivo (0 cm) |
| Controles reales | **sin verificar**: en esas pruebas Virtual Desktop no dio la posición de ningún control (¿dormidos o no sostenidos?) |

Con el visor apoyado (sensor de proximidad descubierto) la sesión queda en SYNCHRONIZED y no se muestra: es del
visor, no del juego.

### Herramientas nuevas

- **Simulador de manos** `tools/vr/handsim.py`: arranca el juego en VR y mueve cabeza y manos (posición y giro)
  mientras corre, por el archivo en vivo de fake_xr (`FAKE_XR_LIVE`). Poses predefinidas (incluida la pose real del
  Quest en reposo), `hand` / `handq` / `rel`, `move` (movimiento suave, con velocidad real), `tap`, `draw` (sacar el
  arma), `sweep` (girar una mano por pasos con captura), `shot` / `xshot` (ventana / lo que recibe el visor), `arms`
  (error de muñecas, flexión, giro del antebrazo, giro del cuerpo), `focus` / `unfocus`, `game <comando>`.
  ```
  python tools/vr/handsim.py --save <partida de prueba> "pose ahead" "wait 1" "shot ahead" arms
  ```
- **Modo híbrido sobre el visor real**: `--runtime-json <json de Virtual Desktop>`: el visor pone cabeza e imagen y las
  manos simuladas entran al juego por `SAVAGEWIND_VR_SIM_HANDS` (solo para los brazos; gestos y combate leen los
  controles reales).
- **Sonda** `build/vr/xrprobe.exe` (local): con `XR_RUNTIME_JSON` del runtime imprime `system 0` si hay visor,
  `system -35` si no.
- **Logs de desarrollo**: `SAVAGEWIND_LOG_NEW_FS` (cada shader la primera vez que dibuja), `SAVAGEWIND_WATCH_FS`
  (cuándo dibujan ciertos shaders), `SAVAGEWIND_LOG_SCREENS` ahora marca con `*` las pantallas que dibujan; el `vr`
  de control reporta `move_flags`.

### Cambios (todos con tests)

| Cambio | Por qué / cómo se encontró |
|---|---|
| Lock de cola OpenXR en todas las llamadas que envían | el crash de Virtual Desktop |
| Giro del antebrazo y codo que sigue a la mano | con el simulador: girar la mano 90° doblaba la muñeca; ahora el giro va al antebrazo; el codo se queda abajo (sin "alas de pollo") |
| El cuerpo de Link gira hacia donde mirás (como BetterVR) | corriendo de costado los brazos quedaban hasta 20 cm cortos; ahora 0. No al trepar, nadar, planear, montar o caer |
| Ancla "fresca" de cámara para brazos, arco y armas | como BetterVR: el esqueleto se calcula antes que la cámara del cuadro |
| El ojo sigue la cabeza de Link (agacharse, nadar, montar) | agachado la vista quedaba a altura de parado (1,55 → 0,9 m); el balanceo al caminar se filtra |
| El ojo adelante de la cabeza hacia donde mirás | mirando 180° atrás se veía la espalda de Link |
| Catalejo en la pantalla virtual con el zoom del juego | en VR se perdía el zoom y se veía borroso; detectado por 3 shaders de la lente (otros 2 también dibujan al apuntar Stasis, se descartaron) |
| Sin profundidad de campo ni destellos del sol en el visor | como BetterVR 1.0.1 |
| Escudo con la mano izquierda solo con escudo + arma de una mano, desde altura de pecho | antes fijaba objetivo (ZL) con la mano vacía |
| Trepando/planeando: A suelta al instante. A caballo: A, grip derecho acelera, izquierdo frena | como BetterVR 1.0.1 |
| A caballo: palmear el cuello con la mano vacía lo calma (L) | idea propia; solo test unitario (no hay caballo cerca de la partida de prueba) |
| Sacar un arma no cuenta como ataque (0,7 s) | jugando con el simulador: desenvainar del hombro se leía como estocada |
| Eventos antes de que Link esté en el mundo, en 3D | la suite completa detectó que la escena inicial del juego nuevo iba a pantalla plana |
| El giro del cuerpo solo a modelos pegados a un hueso de Link | revisión propia: un arma enemiga cerca podría haber girado con él |

### Ingeniería inversa

- **Flags de movimiento del jugador**: objeto jugador (`PlayerInfo + 0x60`) `+0xcec` en 1.9.0, mismos bits que el
  `PlayerMoveBitFlags` de BetterVR en Wii U (agachado `1<<2`, en el aire `1<<1`, trepando `1<<4|1<<7`, nadando
  `1<<10`, planeador `1<<15`, ragdoll `1<<19`, caballo `1<<20`). Encontrado comparando el objeto parado, agachado,
  saltando y trepando. Verificados: agachado, salto, trepar; el resto se toma del enum.
- **Catalejo**: no tiene pantalla de UI propia; se detecta por los shaders de su lente.

### Jugado con el simulador (estéreo, fake_xr)

Caminar (19 m), girar, saltar; arco desde el hombro izquierdo, tensado y disparado apuntando con las manos (arco de
trayectoria visible); Stasis apuntado con la mano a izquierda y derecha; espada: dos tajos y dos estocadas detectados
(potencia hasta 1,0); inventario y menú rápido de runas en la pantalla virtual; selección de Magnesis; trepar y soltar
con A; quitarse y ponerse el visor (foco).

### Tests

Suite completa (`build/vr/run_suite.sh`: test_vr_game + 19 tests) en verde tras arreglar `events`. Nuevos: escenario
`scope`, chequeo de agacharse en `firstperson`, Stasis no va a pantalla plana, archivo en vivo de fake_xr en
`test_fake_xr_session`, gestos de trepar / caballo / palmeo en `test_vr_gestures`, regla del escudo en
`test_vr_melee`.

### Pendiente

- Probar los **controles reales** del Quest (una pasada de 1 minuto con los controles en la mano).
- No probado en el juego por falta de objetos en la partida de prueba: escudo (el arma es a dos manos), Magnesis sobre
  metal, caballo, nadar, planeador.
- Mirando muy abajo (70°) asoma el interior del cuello de la túnica; con el movimiento real del cuello es menor.
- La cámara rune (foto) no se pudo probar: la partida no la tiene.
