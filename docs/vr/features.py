#!/usr/bin/env python3
"""The VR feature table: the one place each feature's state is kept. Run it to write docs/vr/FEATURES.md (English)
and docs/vr/FEATURES.es.md (Spanish) from ROWS below:

    python3 docs/vr/features.py

Each row: (id, origin, implemented, AI validated, human validated, English name, English how to test,
Spanish name, Spanish how to test).
  origin       BVR (from BetterVR), Mod (this mod's own), SW (Savage Wind, the PC recomp), or a mix
  implemented  Y done, P partly, N not yet, - not needed / not applicable
  AI validated Y checked by an automated test (fake_xr, the hand simulator, a unit test, a profile), P partly,
               N not checked yet, - not applicable. Never a headset.
  human        '' not tested yet, 'ok', 'fail: <what>' or 'partial: <what>' as the player reported it in a headset,
               '-' not applicable
Human results come only from the player (they test in the headset and report by ID); the AI never fills that column.
"""
import os

ROWS = [
    # ---- V. Headset and picture
    ('V01', 'BVR', 'Y', 'Y', 'ok', 'OpenXR session: the game starts in the headset (Virtual Desktop / SteamVR / Link)', 'Start the VR shortcut: the game shows in the headset',
     'Sesión OpenXR: arranca en el visor (Virtual Desktop / SteamVR / Link)', 'Abrir con el acceso de VR: el juego aparece en el visor'),
    ('V02', 'Mod', 'Y', 'Y', '', 'No headset or runtime: it goes on flat and says why', 'Start with Virtual Desktop not connected: it plays on the monitor and the log says why',
     'Sin visor o sin runtime sigue en plano y lo dice', 'Abrir sin Virtual Desktop conectado: juega en el monitor, el log dice por qué'),
    ('V03', 'BVR', 'Y', 'Y', '', 'Virtual screen for menus, loading and the title', 'Title screen: a floating screen ahead',
     'Pantalla virtual para menús, carga y título', 'Pantalla de título: una pantalla flotante adelante'),
    ('V04', 'BVR', 'Y', 'Y', '', 'Real stereo (a picture per eye, no alternating)', 'In play, close one eye then the other: right depth, eyes not swapped',
     'Estéreo real (una imagen por ojo, sin alternar)', 'En juego, cerrar un ojo y otro: profundidad correcta, ojos no invertidos'),
    ('V05', 'BVR', 'Y', 'Y', '', '6DOF: turning, tilting, moving the head', 'Look around, crouch, lean: the view follows with no lag',
     '6DOF: girar, inclinar, moverse con la cabeza', 'Mirar alrededor, agacharse, asomarse: la vista acompaña sin retraso'),
    ('V06', 'Mod', 'Y', 'Y', '', "Each eye's own field of view (asymmetric)", 'The picture sharp to its edges, not stretched looking sideways',
     'Campo visual propio de cada ojo (asimétrico)', 'Bordes de la imagen nítidos, sin estirarse al mirar de reojo'),
    ('V07', 'Mod', 'Y', 'Y', '', 'The world at normal speed in stereo', 'Grass, water and people move at normal speed',
     'El mundo a velocidad normal en estéreo', 'Pasto, agua y gente a velocidad normal (ni lenta ni rápida)'),
    ('V08', 'Mod', 'Y', 'Y', '', 'Eye resolution (1080 to 2160; 1440 by default), applied live', 'Options > VR > Eye resolution in play: sharper or faster at once, no restart',
     'Resolución de los ojos (1080 a 2160; 1440 por defecto), en vivo', 'Opciones > VR > Resolución de los ojos jugando: más nítido o más rápido al instante, sin reiniciar'),
    ('V09', 'SW', 'Y', 'Y', '', 'Render scale (Video > Advanced) sharpens the picture (the scene at 1.5x with 150%: test_vr_video.py)', 'Set it to 150%: sharper, fewer fps',
     'Escala de render (Video avanzado) afina la imagen (la escena a 1,5x con 150%: test_vr_video.py)', 'Subirla a 150%: más nítido, menos fps'),
    ('V10', 'Mod', 'Y', 'Y', '', 'TAA in stereo (a history per eye)', 'Anti-aliasing TAA: no ghost of one eye in the other, smooth edges',
     'TAA en estéreo (historia por ojo)', 'Anti-aliasing TAA: sin fantasmas de un ojo en el otro, bordes suaves'),
    ('V11', 'BVR', 'Y', 'Y', '', 'No depth of field or lens flare in VR (the flare\'s glare, ghost discs and streak skipped: test_vr_eye_match.py at Kakariko at noon)', 'Look at the sun and far away: no flares (no coloured discs), no blur, both eyes alike',
     'Sin profundidad de campo ni lens flare en VR (el resplandor, los discos fantasma y la raya del destello no se dibujan: test_vr_eye_match.py en Kakariko al mediodía)', 'Mirar al sol y lejos: sin destellos (sin discos de colores) ni desenfoque, los dos ojos iguales'),
    ('V12', 'Mod', 'Y', 'Y', '', 'The monitor window shows the left eye only', 'Look at the monitor: it does not flicker between eyes',
     'La ventana del monitor muestra solo el ojo izquierdo', 'Mirar el monitor: no parpadea entre ojos'),
    ('V13', 'Mod', 'Y', 'Y', '', "The sun's shadows steady in both eyes", 'Tree shadows do not flicker',
     'Sombras del sol estables en los dos ojos', 'Las sombras de los árboles no parpadean'),
    ('V14', 'Mod', 'Y', 'Y', '', 'Video rows that do nothing in VR hidden', 'Options > Video: no fullscreen, monitor, field of view, frame rate, VSync',
     'Filas de Video que no hacen nada en VR, ocultas', 'Opciones > Video: no están pantalla completa, monitor, campo visual, fps, VSync'),
    ('V15', 'BVR', 'P', 'Y', '', 'Depth for reprojection (SAVAGEWIND_VR_DEPTH=1): each eye\'s depth with its projection view, in Stereo and (since 2026-12-12) Multiview - the right eye its own, the left one\'s seen from it (test_vr_depth.py, fake_xr saving each eye\'s depth)', 'Off by default: with Virtual Desktop the GPU device was lost; to try with another runtime (SteamVR, Meta Link): SAVAGEWIND_VR_DEPTH=1, turn the head fast, the world less wobbly at the edges',
     'Profundidad para reproyección (SAVAGEWIND_VR_DEPTH=1): la profundidad de cada ojo con su vista, en Estéreo y (desde 2026-12-12) Multiview - el ojo derecho con la suya, la del izquierdo vista desde él (test_vr_depth.py, fake_xr guarda la profundidad de cada ojo)', 'Apagada: con Virtual Desktop se perdía el dispositivo; para probar con otro runtime (SteamVR, Meta Link): SAVAGEWIND_VR_DEPTH=1, girar la cabeza rápido, el mundo menos ondulado en los bordes'),
    ('V16', 'Mod', 'Y', 'Y', '', 'The session lost (headset off, Virtual Desktop closed): goes on flat', 'Close Virtual Desktop while playing: the game goes on on the monitor',
     'Si se pierde la sesión sigue en plano', 'Cerrar Virtual Desktop jugando: el juego sigue en el monitor'),
    ('V17', 'Mod', 'Y', 'Y', '', 'Snapdragon GSR upscaler (single pass, no history; test_vr_video.py)', 'Video > Advanced > Upscaler: Snapdragon GSR, a smaller Render scale: sharp edges, no ghosting',
     'Upscaler Snapdragon GSR (una pasada, sin historia; test_vr_video.py)', 'Video avanzado > Upscaler: Snapdragon GSR y una escala de render menor: bordes nítidos, sin fantasmas'),
    ('V18', 'Mod', 'Y', 'P', '', 'Performance rows on the VR page (FPS overlay, render scale, upscaler, its mode or Dynamic, anti-aliasing)', 'Options > VR: change them in play with the FPS overlay on and watch the frame rate move',
     'Filas de rendimiento en la página VR (overlay de FPS, escala de render, upscaler, su modo o Dinámico, anti-aliasing)', 'Opciones > VR: cambiarlas jugando con el overlay de FPS y ver cómo se mueven los fps'),
    ('V19', 'Mod', 'Y', 'Y', '', "Torch and fire light where it belongs, the same in both eyes and with the head tilted (the eyes' off-centre field given to the lighting; SAVAGEWIND_VR_LIGHT_OFFSET=0: as the game has it)", 'Kakariko at night: the lanterns light the same side in each eye',
     'La luz de antorchas y fuego en su lugar, igual en los dos ojos y con la cabeza inclinada (el campo descentrado de los ojos dado a la iluminación; SAVAGEWIND_VR_LIGHT_OFFSET=0: como el juego)', 'Kakariko de noche: los faroles iluminan el mismo lado en cada ojo'),
    ('V20', 'SW', 'Y', 'Y', '', "Volumetric fog, Finer ambient occlusion, Debanding and Outlines in each eye, in Multiview too (test_vr_scene_post.py)", 'Video > Advanced and Accessibility > Outlines: turn each on in play; the same in both eyes, no flicker, and watch the frame rate',
     'Niebla volumétrica, Oclusión ambiental más fina, Debanding y Contornos en cada ojo, también en Multiview (test_vr_scene_post.py)', 'Video avanzado y Accesibilidad > Contornos: prender cada uno jugando; igual en los dos ojos, sin parpadeo, y mirar los fps'),
    # ---- P. View and camera
    ('P01', 'BVR', 'Y', 'Y', '', "First person: the eye in Link's head", 'Options > VR > View: First person',
     'Primera persona: el ojo en la cabeza de Link', 'Opciones > VR > Vista: Primera persona'),
    ('P02', 'BVR', 'Y', 'Y', '', "Link's head hidden (face, hair, hat)", 'Look down and around: no inside of his head',
     'Cabeza de Link oculta (cara, pelo, gorro)', 'Mirar abajo y alrededor: no se ve el interior de la cabeza'),
    ('P03', 'BVR', 'Y', 'Y', '', "Third person (the game's camera)", 'View: Third person; the head moves the look',
     'Tercera persona (la cámara del juego)', 'Vista: Tercera persona; la cabeza mueve la mirada'),
    ('P04', 'BVR', 'Y', 'Y', '', "Third-person camera distance", 'Options > VR > Third-person distance',
     'Distancia de la cámara en tercera persona', 'Opciones > VR > Distancia en tercera persona'),
    ('P05', 'BVR', 'Y', 'Y', '', 'Recentring the view', 'Command vr recenter, or back from a menu: the view faces Link\'s way',
     'Recentrar la vista', 'Comando vr recenter o volver de un menú: la vista mira hacia donde mira Link'),
    ('P06', 'Mod', 'Y', 'Y', '', 'Crouched, swimming or riding, the eye goes down with his head', 'Crouch (L3): the view goes down; swim; ride',
     'Agachado, nadando o a caballo el ojo baja con la cabeza', 'Agacharse (L3): la vista baja; nadar; montar'),
    ('P07', 'BVR', 'Y', 'Y', '', "Link's body turns to where you look", 'Look to a side standing: the body follows, the arms still reach your hands',
     'El cuerpo de Link gira hacia donde mirás', 'Mirar a un costado parado: el cuerpo acompaña, los brazos llegan a las manos'),
    ('P08', 'Mod', 'Y', 'Y', '', "The game camera's fast turns do not turn the view (lock on)", 'Lock on with the left trigger: the view does not jerk',
     'Las vueltas rápidas de la cámara del juego no giran la vista (fijar)', 'Fijar con el gatillo izquierdo: la vista no pega un tirón'),
    ('P09', 'BVR', '-', '-', '', 'No tumbling view on strong hits (BetterVR: prevent ragdoll)', 'A strong hit: the view moves but never tumbles (here the eye is always upright)',
     'Sin volteretas de la vista con golpes fuertes', 'Un golpe fuerte: la vista se mueve pero no da vueltas (acá el ojo siempre está derecho)'),
    ('P10', 'BVR', 'Y', 'Y', '', 'Climbing: the eye off the wall', 'Climb a wall: you never see inside the rock',
     'Escalando: el ojo afuera de la pared', 'Escalar una pared: nunca se ve el interior de la roca'),
    ('P11', 'BVR', 'Y', 'Y', '', 'Swimming: the eye above the water', "Swim: the eye just above the surface, following Link's head",
     'Nadando: el ojo arriba del agua', 'Nadar: el ojo justo sobre la superficie, siguiendo la cabeza de Link'),
    ('P12', 'BVR', 'Y', 'Y', '', 'The scope (Sheikah Slate) and the Camera rune on the virtual screen, with their zoom, opening where you look; the right stick aims them', 'Look to a side, right stick click held: the scope shows what you were looking at; the right stick aims it up and sideways; B: the world, the same way as before',
     'La mira (tableta sheikah) y la runa Cámara en la pantalla virtual, con zoom, abiertas hacia donde mirás; el stick derecho las apunta', 'Mirar a un costado, clic del stick derecho mantenido: la mira muestra lo que mirabas; el stick derecho la apunta arriba y a los lados; B: el mundo, hacia el mismo lado que antes'),
    ('P17', 'BVR', 'Y', 'Y', '', "The Camera rune's zoom on the triggers and its picture of oneself on Y; the inventory, and the map (the Camera: its album), open from the scope and the Camera", 'The Camera rune up: right trigger nearer, left trigger further, Y Link himself, and Y again ahead; X the album; right stick click the inventory',
     'El zoom de la runa Cámara en los gatillos y su autorretrato en Y; el inventario y el mapa (la Cámara: su álbum) se abren desde la mira y la Cámara', 'Con la runa Cámara abierta: gatillo derecho acerca, izquierdo aleja, Y el autorretrato y otra vez Y el paisaje; X el álbum; clic del stick derecho el inventario'),
    ('P13', 'BVR', 'Y', 'Y', '', 'Shrine doors and LinkTag actors in stereo', 'Enter a shrine: the door opens normally',
     'Puertas de santuario y actores LinkTag en estéreo', 'Entrar a un santuario: la puerta se abre normal'),
    ('P14', 'Mod', 'Y', 'Y', '', 'Third-person camera through walls (Options > VR > Camera through walls, off by default): when the game pulls its camera in toward Link for a wall, a tree or the ground behind him, it keeps its free distance (test_vr_through_walls.py: 2.1 m pulled in by a rock, 6.8 m with it on)', 'Third person, back up against a wall or a cliff: the camera stays where it was instead of jumping to his back',
     'Cámara de tercera persona a través de paredes (Opciones > VR > Cámara a través de paredes, apagada por defecto): cuando el juego acerca su cámara a Link por una pared, un árbol o el suelo detrás, mantiene su distancia libre (test_vr_through_walls.py: 2,1 m acercada por una roca, 6,8 m con la opción)', 'Tercera persona, de espaldas contra una pared o un acantilado: la cámara se queda donde estaba en vez de saltar a su espalda'),
    ('P15', 'BVR', 'P', 'P', '', 'The camera riding a sand seal (the eye follows Link\'s head as on foot; the grip does not grab there - A would jump, as BetterVR; test_vr_gestures: unit only, a seal is never in the same place to test in the game)', 'Grab a sand seal\'s harness in the Gerudo Desert: the view stays in Link\'s head, the grips do not make him jump',
     'La cámara montando una foca de arena (el ojo sigue la cabeza de Link como a pie; el grip no agarra ahí - A lo haría saltar, como BetterVR; test_vr_gestures: solo unitario, una foca nunca está en el mismo lugar para probarla en el juego)', 'Agarrá el arnés de una foca de arena en el desierto Gerudo: la vista queda en la cabeza de Link, los grips no lo hacen saltar'),
    ('P16', 'Mod', 'Y', 'Y', '', 'Third person with the head turned: the view turned once, not twice (our camera told apart from the game\'s by eye and direction)', 'Third person, look to a side and turn with the right stick: both eyes join, the view does not swing',
     'Tercera persona con la cabeza girada: la vista girada una vez, no dos (nuestra cámara reconocida por ojo y dirección)', 'Tercera persona, mirar a un costado y girar con el stick derecho: los dos ojos se juntan, la vista no se bambolea'),
    # ---- B. Body and hands
    ('B01', 'BVR', 'Y', 'Y', '', "Link's arms follow the controllers (two-bone IK)", "Move your hands: Link's are where yours are (the arm poses: B10)",
     'Los brazos de Link siguen los controles (IK de dos huesos)', 'Mover las manos: las de Link están donde las tuyas (las poses de los brazos: B10)'),
    ('B02', 'BVR', 'Y', 'Y', '', 'Clothes and armor follow the arms', 'Wear other armor: sleeves and gloves follow',
     'La ropa y la armadura siguen los brazos', 'Ponerse otra armadura: mangas y guantes acompañan'),
    ('B03', 'Mod', 'Y', 'Y', '', 'Natural wrist and forearm turn', 'Palm up and down: the forearm turns, the wrist does not fold',
     'Giro natural de muñeca y antebrazo', 'Palma arriba y abajo: el antebrazo gira, la muñeca no se dobla rara'),
    ('B04', 'Mod', 'Y', 'Y', '', 'Elbows down, no "chicken wings"', 'Hands ahead at chest height: elbows down',
     'Codos abajo, sin "alas de pollo"', 'Manos adelante a la altura del pecho: codos hacia abajo'),
    ('B05', 'Mod', 'Y', 'Y', '', 'Controller markers in menus and third person', 'In a menu: a pale blue disc at each hand. Options > VR > Show the controllers',
     'Marcadores de los controles en menús y tercera persona', 'En un menú: un disco celeste en cada mano. Opciones > VR > Mostrar los controles'),
    ('B06', 'Mod', 'Y', 'Y', '', 'What Link holds is read from the game', 'Equip a sword, bow, shield: the gestures know what you hold',
     'Lo que Link tiene en la mano se lee del juego', 'Equipar espada, arco, escudo: los gestos saben qué tenés'),
    ('B07', 'BVR', 'Y', 'Y', '', 'Torches, Bokoblin arms and branches as weapons (test_vr_improvised.py: a torch and a tree branch in the hand, a cut turns their attack sensor on)', 'Pick up a torch or a Bokoblin arm: it is used as a sword',
     'Antorchas, brazos de bokoblin y ramas como armas', 'Agarrar una antorcha o un brazo de bokoblin: se usa como espada'),
    ('B08', 'BVR', 'Y', 'Y', '', "Link's head hidden from the eyes in first person but not from the sun: its shadow keeps the head (the head's materials out of the camera's passes through their view options, as BetterVR's HeadVisibility; test_vr_head_shadow.py, Stereo and Multiview; fixed 2026-12-15: the shadow had lost its head)", 'Stand in the sun in first person and look at your shadow: it has a head; look down: no hair or face under the eye',
     'La cabeza de Link oculta para los ojos en primera persona pero no para el sol: su sombra conserva la cabeza (los materiales de la cabeza fuera de las pasadas de la cámara con sus opciones de vista, como el HeadVisibility de BetterVR; test_vr_head_shadow.py, Stereo y Multiview; arreglado el 2026-12-15: la sombra había perdido la cabeza)', 'Parate al sol en primera persona y mirá tu sombra: tiene cabeza; mirá hacia abajo: ni pelo ni cara bajo el ojo'),
    ('B09', 'BVR', '-', 'Y', '', "Link and his weapon do not fade with the camera near", 'Not needed: in first-person captures the hands and weapons are solid',
     'Link y su arma no se vuelven transparentes con la cámara cerca', 'No hace falta: en las capturas de primera persona manos y armas se ven sólidas'),
    ('B10', 'Mod', 'Y', 'Y', '', 'Natural arm poses while moving and turning the hands (elbow, shoulder, forearm roll)', 'Move the hands around, raise them overhead, turn the palms up and down: the elbows and shoulders look natural, nothing snaps (SAVAGEWIND_VR_ARM_RIG=0: the first rig, to compare)',
     'Poses naturales de los brazos al mover y girar las manos (codo, hombro, giro del antebrazo)', 'Mover las manos, subirlas sobre la cabeza, girar las palmas arriba y abajo: codos y hombros naturales, nada salta (SAVAGEWIND_VR_ARM_RIG=0: el rig anterior, para comparar)'),
    ('B11', 'Mod', 'Y', 'Y', '', "Link's hands and arms at the right depth in both eyes while turning (the right frame's skeleton placed with the pair's anchor)", 'Hold the hands ahead and turn with the stick: the hands stay single, not crossed or doubled',
     'Las manos y brazos de Link a la profundidad correcta en los dos ojos al girar (el esqueleto del cuadro derecho con el ancla del par)', 'Con las manos adelante, girar con el stick: las manos se ven de a una, ni cruzadas ni dobles'),
    ('B12', 'Mod', 'Y', 'Y', '', 'Stereo: moving hands at the same place in both eyes (the controllers located once a pair; test_vr_hands_moving.py)', 'Move the hands quickly in front of you: never crossed or doubled',
     'Estéreo: las manos en movimiento en el mismo lugar en los dos ojos (los controles leídos una vez por par; test_vr_hands_moving.py)', 'Mover las manos rápido adelante: nunca cruzadas ni dobles'),
    ('B13', 'Mod', 'Y', 'Y', '', "Stereo: Link's body and gear posed once a pair, walking without flicker (SAVAGEWIND_VR_PAIR_POSE=0: off; test_vr_body_walk.py)", 'Walk looking down: legs, belt and torso steady in both eyes',
     'Estéreo: el cuerpo de Link y su equipo posados una vez por par, caminar sin parpadeo (SAVAGEWIND_VR_PAIR_POSE=0: apagado; test_vr_body_walk.py)', 'Caminar mirando abajo: piernas, cinturón y torso quietos en los dos ojos'),
    ('B14', 'Mod', 'Y', 'Y', '', "Worn weapons and shield keep the body's turn while running (no flicker; SAVAGEWIND_VR_BODY_OTHER_GATE=0: the old line; test_vr_body_run.py)", 'Sprint and run diagonally with a claymore and shield on the back: nothing appears and disappears',
     'Las armas y el escudo que lleva puestos siguen el giro del cuerpo al correr (sin parpadeo; SAVAGEWIND_VR_BODY_OTHER_GATE=0: lo anterior; test_vr_body_run.py)', 'Correr y esprintar en diagonal con un mandoble y un escudo en la espalda: nada aparece y desaparece'),
    # ---- C. Controls (Quest layout)
    ('C01', 'BVR', 'Y', 'Y', '', 'Left stick: walk where you look', 'Walk looking to a side: he goes where you look',
     'Stick izquierdo: caminar hacia donde mirás', 'Caminar mirando a un lado: va hacia donde mirás'),
    ('C02', 'BVR', 'Y', 'Y', '', 'Walk where the left controller points', 'Options > VR > Walking direction: the left hand',
     'Caminar hacia donde apunta el control izquierdo', 'Opciones > VR > Dirección al caminar: la mano izquierda'),
    ('C03', 'Mod', 'Y', 'Y', '', 'Left stick click: crouch; held: run', 'Hold the click while walking: he runs',
     'Clic del stick izquierdo: agacharse; mantenido: correr', 'Mantener el clic caminando: corre'),
    ('C04', 'BVR', 'Y', 'Y', '', 'Right stick: turn (smooth, snap or head only)', 'Options > VR > Turning; try the three',
     'Stick derecho: girar (suave, por pasos o solo cabeza)', 'Opciones > VR > Giro; probar los tres'),
    ('C05', 'Mod', 'Y', 'Y', '', 'Right stick up: jump', 'Push the right stick up: he jumps (not during Magnesis)',
     'Stick derecho arriba: saltar', 'Empujar el stick derecho arriba: salta (no durante Magnesis)'),
    ('C06', 'Mod', 'Y', 'Y', '', 'A: accept, interact', 'Talk, open a chest with A',
     'A: aceptar, interactuar', 'Hablar, abrir un cofre con A'),
    ('C07', 'Mod', 'Y', 'Y', '', 'B: cancel, put away (a tap; held does not run)', 'Hold B: he does not run',
     'B: cancelar, guardar (un toque; mantenido no corre)', 'Mantener B: no corre'),
    ('C08', 'Mod', 'Y', 'Y', '', 'Right trigger: attack with the right hand', 'Sword out: the right trigger attacks',
     'Gatillo derecho: atacar con la mano derecha', 'Espada afuera: el gatillo derecho ataca'),
    ('C09', 'Mod', 'Y', 'Y', '', "Right trigger held: a charged attack (the weapons' menu: the right shoulder's grip; SAVAGEWIND_VR_TRIGGER_MENUS=1: also the trigger held, hand empty)", 'Sword out, hold the trigger: Link charges, let go: the spin',
     'Gatillo derecho mantenido: ataque cargado (menú de armas: el grip en el hombro derecho; SAVAGEWIND_VR_TRIGGER_MENUS=1: también el gatillo mantenido con la mano vacía)', 'Espada en mano, mantener el gatillo: Link carga, al soltar: el giro'),
    ('C10', 'Mod', 'Y', 'Y', '', 'Left trigger: guard, lock on, and a parry at the press', 'Shield: press just before a hit: parry',
     'Gatillo izquierdo: cubrirse, fijar y parry al apretar', 'Escudo: apretar justo antes del golpe: parry'),
    ('C11', 'Mod', 'Y', 'Y', '', "Left trigger held: the guard as long as held (the shields' menu: the left shoulder's grip)", 'Shield out, hold the trigger: he keeps guarding, no menu',
     'Gatillo izquierdo mantenido: la guardia mientras se mantenga (menú de escudos: el grip en el hombro izquierdo)', 'Escudo en mano, mantener el gatillo: sigue cubriéndose, sin menú'),
    ('C12', 'Mod', 'Y', 'Y', '', 'A while guarding does not parry', 'Guarding, press A: nothing',
     'A cubriéndote no hace parry', 'Cubierto, apretar A: no hace nada'),
    ('C13', 'Mod', 'Y', 'Y', '', 'Right grip: the bow out or away', 'Right grip away from the body: bow out; again: away',
     'Grip derecho: sacar o guardar el arco', 'Grip derecho lejos del cuerpo: arco afuera; otra vez: lo guarda'),
    ('C14', 'Mod', 'Y', 'Y', '', "Right grip held: the bows' menu", 'Hold it: the bows menu; no arrow on letting go',
     'Grip derecho mantenido: menú de arcos', 'Mantener: el menú de arcos; al soltar no sale flecha'),
    ('C15', 'Mod', 'Y', 'Y', '', "Left grip held with the bow out: the arrows' menu", 'Bow out, hold the left grip: the arrows menu',
     'Grip izquierdo mantenido con el arco afuera: menú de flechas', 'Arco afuera, mantener el grip izquierdo: el menú de flechas'),
    ('C16', 'BVR', 'Y', 'Y', '', 'Left grip: grab, interact', 'Left grip at an object: he picks it up',
     'Grip izquierdo: agarrar, interactuar', 'Grip izquierdo frente a un objeto: lo levanta'),
    ('C17', 'Mod', 'Y', 'Y', '', "Y: the rune; held: the runes' menu", 'Y: the rune out; hold: the menu',
     'Y: la runa; mantenido: menú de runas', 'Y: saca la runa; mantener: el menú'),
    ('C18', 'Mod', 'Y', 'Y', '', 'X: the map', 'X: the map opens',
     'X: el mapa', 'X: abre el mapa'),
    ('C19', 'Mod', 'Y', 'Y', '', 'Menu button: pause', 'Left menu button: the pause menu',
     'Botón menú: pausa', 'Botón menú izquierdo: el menú de pausa'),
    ('C20', 'BVR', 'Y', 'Y', '', 'Right stick click: inventory; held: the scope', 'Click: the inventory',
     'Clic del stick derecho: inventario; mantenido: la mira', 'Clic: el inventario'),
    ('C21', 'BVR', 'Y', 'Y', '', "In menus the buttons are the game's letters (triggers L / R)", 'Inventory: the triggers turn the pages',
     'En menús los botones son las letras del juego (gatillos L / R)', 'Inventario: los gatillos cambian de página'),
    ('C22', 'Mod', 'Y', 'Y', '', 'A button held when a menu opens or closes is not repeated', 'Open the map with X held: it does not close by itself',
     'Un botón mantenido al abrir o cerrar un menú no se repite', 'Abrir el mapa con X mantenido: no se cierra solo'),
    ('C23', 'Mod', 'Y', 'Y', '', 'Quest button icons instead of Switch ones', 'Video > Button icons: Automatic; prompts show A, B, the triggers',
     'Íconos de botones del Quest en vez de los de Switch', 'Video > Íconos de botones: Automático; los carteles muestran A, B, gatillos'),
    ('C24', 'BVR', 'Y', 'Y', '', "The game's rumble on the controllers", 'Hit or get hit: it vibrates',
     'La vibración del juego en los controles', 'Golpear o recibir un golpe: vibra'),
    ('C25', 'BVR', 'Y', 'Y', '', 'Vibration strength', 'Options > VR > Vibration and Vibration strength',
     'Fuerza de la vibración', 'Opciones > VR > Vibración y Fuerza de la vibración'),
    ('C26', 'BVR', 'Y', 'Y', '', 'Left-handed mode (hands swapped)', 'Options > VR > Left-handed: everything to the other hand',
     'Modo zurdo (manos intercambiadas)', 'Opciones > VR > Zurdo: todo pasa a la otra mano'),
    ('C27', 'BVR', 'Y', 'Y', '', "BetterVR's buttons (SAVAGEWIND_VR_CONTROLS=bettervr)", 'B jumps, A held runs',
     'Botones de BetterVR (SAVAGEWIND_VR_CONTROLS=bettervr)', 'B salta, A mantenido corre'),
    ('C28', 'Mod', 'Y', 'Y', '', 'Classic layout (SAVAGEWIND_VR_CONTROLS=classic)', 'Buttons as a gamepad, no gestures',
     'Esquema clásico (SAVAGEWIND_VR_CONTROLS=classic)', 'Botones como un joystick, sin gestos'),
    ('C29', 'BVR', 'Y', 'P', '', "Index, WMR, Vive, Pico, Vive Cosmos and Steam Frame controllers (their bindings checked against the OpenXR spec's paths, the Pico and Cosmos extensions enabled: test_vr_controllers.py; their buttons not driven)", 'Only with those controllers',
     'Controles Index, WMR, Vive, Pico, Vive Cosmos y Steam Frame (sus asignaciones comprobadas contra las rutas de la especificación de OpenXR, las extensiones de Pico y Cosmos activadas: test_vr_controllers.py; sus botones no se prueban)', 'Solo si tenés esos controles'),
    ('C30', 'Mod', 'Y', 'Y', '', 'A gamepad still works next to the VR controllers', 'Connect an Xbox controller: it plays too',
     'Un joystick común sigue funcionando junto a los de VR', 'Conectar un control Xbox: también juega'),
    ('C31', 'BVR', 'Y', 'Y', '', 'Stick dead zone', 'Options > VR > Stick dead zone: raise it if Link walks on his own',
     'Zona muerta de los sticks', 'Opciones > VR > Zona muerta de los sticks: subila si Link camina solo'),
    ('C32', 'BVR', 'Y', 'P', '', "Fix controller rotation (Meta's Oculus runtime)", 'Options > VR > Fix controller rotation: Automatic turns it on with the Oculus runtime',
     'Corregir la rotación de los controles (runtime Oculus de Meta)', 'Opciones > VR > Corregir la rotación de los controles: Automático la activa con el runtime Oculus'),
    ('C33', 'BVR', 'Y', 'Y', '', 'No "nothing to draw" head shake', 'Without a bow, the right grip or trigger does not make Link shake his head',
     'Sin sacudida de cabeza cuando no hay nada para sacar', 'Sin arco, el grip derecho o el gatillo no hacen que Link sacuda la cabeza'),
    ('C34', 'BVR', 'Y', 'Y', '', 'Ladders: up and down whatever the view. On a real ladder (Gerudo Highlands, test_vr_ladder_real.py) the game climbs with forward wherever the head looks (0, 90, -90, 180 degrees); BetterVR\'s stick turn stopped the climb looking 90 degrees aside and is off since 2026-12-12 (SAVAGEWIND_VR_LADDER=1: on)', 'On a ladder, look to a side and push forward: Link climbs',
     'Escaleras: subir y bajar mire donde mire. En una escalera real (Tierras altas Gerudo, test_vr_ladder_real.py) el juego sube con adelante mire donde mire la cabeza (0, 90, -90, 180 grados); el giro del stick de BetterVR frenaba la subida mirando 90 grados al costado y está apagado desde 2026-12-12 (SAVAGEWIND_VR_LADDER=1: encendido)', 'En una escalera, mirar a un costado y empujar adelante: Link sube'),
    ('C35', 'Mod', 'Y', 'Y', 'ok', 'A quick menu does not turn the view (the right stick picks in it; test_vr_quickmenu_view.py: the weapons\' menu picked with the stick, closed with it pushed, the view where it was)', 'Hold the runes or weapons menu, push the right stick to the sides, let go: the view looks where it did',
     'Un menú rápido no gira la vista (el stick derecho elige en él; test_vr_quickmenu_view.py: el menú de armas elegido con el stick, cerrado con el stick empujado, la vista donde estaba)', 'Mantener el menú de runas o armas, mover el stick derecho a los costados, soltar: la vista mira adonde miraba'),
    ('C36', 'Mod', 'Y', 'Y', '', 'Climbing (Quest layout): A stays A (take an apple), B lets go', 'Hang on a tree with an apple near: A takes it, Link does not drop',
     'Escalando (esquema Quest): A sigue siendo A (tomar una manzana), B suelta', 'Colgado de un árbol con una manzana cerca: A la toma, Link no se cae'),
    ('C37', 'Mod', 'Y', 'Y', '', 'Closing a menu leaves the view where it was, also with the body turned from where it was centred (test_vr_menu_heading.py; SAVAGEWIND_VR_BLENDED=0: as before)', 'Turn your body well aside, open and close the map and the inventory many times: the view never flashes another way',
     'Cerrar un menú deja la vista donde estaba, también con el cuerpo girado respecto de donde se centró (test_vr_menu_heading.py; SAVAGEWIND_VR_BLENDED=0: como antes)', 'Girar bien el cuerpo, abrir y cerrar muchas veces el mapa y el inventario: la vista nunca muestra otro lado por un instante'),
    # ---- G. Gestures and body slots
    ('G01', 'BVR', 'Y', 'Y', '', 'Right shoulder + grip: the weapon out or away', 'Right hand at the shoulder, grip: sword out; again: away',
     'Hombro derecho + grip: sacar o guardar el arma', 'Mano derecha al hombro, grip: espada afuera; otra vez: la guarda'),
    ('G02', 'BVR', 'Y', 'Y', '', "Right shoulder grip held: the weapons' menu", 'Hold 0.5 s: the menu',
     'Hombro derecho, grip mantenido: menú de armas', 'Mantener 0,5 s: el menú'),
    ('G03', 'BVR', 'Y', 'Y', '', 'Left shoulder + grip: the bow', 'Hand at the left shoulder, grip: the bow',
     'Hombro izquierdo + grip: el arco', 'Mano al hombro izquierdo, grip: el arco'),
    ('G15', 'BVR', 'Y', 'Y', '', 'The bow put away over the left shoulder brings back the weapon it was taken out over (SAVAGEWIND_VR_WEAPON_BACK=0: off; test_vr_weapon_back.py)', 'Sword in hand, left shoulder + grip: the bow; again: the sword back',
     'Guardar el arco sobre el hombro izquierdo devuelve el arma sobre la que se sacó (SAVAGEWIND_VR_WEAPON_BACK=0: apagado; test_vr_weapon_back.py)', 'Con la espada en la mano, hombro izquierdo + grip: el arco; otra vez: vuelve la espada'),
    ('G04', 'BVR', 'Y', 'Y', '', 'Left shoulder held: shields (with a weapon out) or bows', 'Hold 0.5 s: the menu',
     'Hombro izquierdo mantenido: escudos (con arma) o arcos', 'Mantener 0,5 s: el menú'),
    ('G05', 'BVR', 'Y', 'Y', '', 'Left hip + grip: the rune; held: the runes', 'Hand at the left hip',
     'Cadera izquierda + grip: la runa; mantenido: las runas', 'Mano a la cadera izquierda'),
    ('G06', 'BVR', 'Y', 'Y', '', 'Right hip grip held: drop what that hand holds', 'Options > VR > Drop gesture; hold 0.5 s: the weapon falls (never the Slate)',
     'Cadera derecha, grip mantenido: soltar lo de esa mano', 'Opciones > VR > Gesto de soltar; mantener 0,5 s: el arma cae (la tableta nunca)'),
    ('G07', 'BVR', 'Y', 'Y', '', 'Throw the weapon: trigger held at the shoulder, let go', 'Weapon out, trigger at the right shoulder, let go: thrown',
     'Lanzar el arma: gatillo mantenido en el hombro, soltar', 'Arma afuera, gatillo en el hombro derecho, soltar: la tira'),
    ('G08', 'Mod', 'Y', 'Y', '', 'Whistle: both hands at the mouth + both triggers', 'The horse comes; at the mouth the triggers do not guard or attack',
     'Silbido: las dos manos en la boca + los dos gatillos', 'Viene el caballo; en la boca los gatillos no cubren ni atacan'),
    ('G09', 'BVR', 'Y', 'Y', '', "BetterVR's whistle: both grips at the mouth", 'bettervr layout: grips at the mouth',
     'Silbido de BetterVR: los dos grips en la boca', 'Esquema bettervr: grips en la boca'),
    ('G10', 'BVR', 'Y', 'Y', '', "Physical parry: a quick push of the left hand while guarding, by the trigger or the raised hand (test_vr_parry.py)", 'Shield up, push the left hand ahead: parry',
     'Parry físico: un empuje rápido de la mano izquierda cubriéndote, con el gatillo o la mano levantada (test_vr_parry.py)', 'Escudo arriba, empujar la mano izquierda adelante: parry'),
    ('G11', 'BVR', 'Y', 'Y', '', 'Guard by raising the shield hand', 'Options > VR > Raise the left hand to guard; hand in front of the chest: guards',
     'Cubrirse levantando la mano del escudo', 'Opciones > VR > Levantar la mano izquierda para cubrirse; mano frente al pecho: se cubre'),
    ('G12', 'BVR', 'Y', 'Y', '', 'A vibration at each body slot', 'Pass the hand over the shoulder: it vibrates',
     'Vibración al tocar cada lugar del cuerpo', 'Pasar la mano por el hombro: vibra'),
    ('G13', 'BVR', 'Y', 'Y', '', "The body slots' guide", 'Options > VR > Body slot guide: pale discs at the shoulders and hips when a hand is near (none at the mouth since 2026-11-29; the whistle still works); a hand over a shoulder or the left hip shows the game\'s picture of what is there ahead of you, see-through if it is already in Link\'s hand (test_vr_slot_pictures.py)',
     'Guía de los lugares del cuerpo', 'Opciones > VR > Guía de los lugares del cuerpo: discos celestes en hombros y caderas al acercar la mano (en la boca ya no, desde el 2026-11-29; el silbido sigue andando); con una mano en un hombro o en la cadera izquierda, el dibujo del juego de lo que hay ahí aparece delante, atenuado si Link ya lo tiene en la mano (test_vr_slot_pictures.py)'),
    ('G14', 'BVR', '-', 'N', '', 'The shield aimed by the hand (the guard faces the view)', 'Not needed if the guard follows the view (BetterVR sets it from Link\'s facing; here Link turns to the view to guard): guarding, does it block hits from the side you look at?',
     'El escudo apuntado con la mano (la guardia mira hacia la vista)', 'No haría falta si la guardia sigue la vista (BetterVR la toma de hacia dónde mira Link; acá Link gira a la vista al cubrirse): cubierto, ¿bloquea golpes del lado al que mirás?'),
    # ---- A. Combat
    ('A01', 'BVR', 'Y', 'Y', '', "Slashes and stabs by motion (Acudofy's analysis)", 'Options > VR > Motion combat; slash the air: Link attacks; thrust: a stab',
     'Cortes y estocadas con movimiento (análisis de Acudofy)', 'Opciones > VR > Combate con movimiento; cortar en el aire: Link ataca; estocada: estocada'),
    ('A02', 'BVR', 'Y', 'Y', '', 'Slow moves and wrist flicks do not count', 'Move the hand slowly: no attack',
     'Movimientos lentos o de muñeca no cuentan', 'Mover la mano despacio: no ataca'),
    ('A03', 'BVR', 'Y', 'Y', '', "The weapon hits where it is (its hitbox follows the hand)", 'Hit an enemy at your side: it is hit where the hand is',
     'Pega donde está el arma (su hitbox sigue la mano)', 'Pegarle a un enemigo al costado: le pega donde está la mano'),
    ('A04', 'BVR', 'Y', 'Y', '', 'It hits when swung, harder the faster', 'A soft swing and a hard one: different damage',
     'Pega cuando la movés, más fuerte cuanto más rápido', 'Golpe suave y golpe fuerte: distinto daño'),
    ('A05', 'BVR', 'Y', 'Y', '', 'One hit per swing', 'Options > VR > One hit per swing: the same enemy is not hit twice',
     'Un golpe por tajo', 'Opciones > VR > Un golpe por tajo: no le pega dos veces al mismo'),
    ('A06', 'BVR', 'Y', 'Y', '', 'Cutting trees', 'A chop at a tree: it falls',
     'Cortar árboles', 'Hachazo a un árbol: cae'),
    ('A07', 'Mod', 'Y', 'Y', '', "A swing also plays Link's attack", "Options > VR > Swings play Link's attack (off by default since 2026-11-27: its animation moved Link's body under the hands - \"four arms\"): off, it hits without the animation",
     'El tajo también hace el ataque de Link', 'Opciones > VR > Los tajos hacen el ataque de Link (apagado por defecto desde el 2026-11-27: su animación movía el cuerpo de Link bajo las manos, "cuatro brazos"): apagado, pega sin la animación'),
    ('A08', 'BVR', 'Y', 'Y', '', 'Easy swings profile', 'Options > VR > Easy swings',
     'Perfil de tajos fáciles', 'Opciones > VR > Tajos fáciles'),
    ('A09', 'BVR', 'Y', 'Y', '', 'Two-handed weapons held with both hands', 'Options > VR > Two-handed grip; a claymore out, left grip on the hilt: the blade points at the other hand',
     'Armas a dos manos con las dos manos', 'Opciones > VR > Agarre a dos manos; mandoble afuera, grip izquierdo en el mango: la hoja apunta a la otra mano'),
    ('A11', 'BVR', 'Y', 'Y', '', 'Flurry rush by swinging: after a perfect dodge a swing starts it and gives each blow (test_vr_flurry.py)', 'Lock on, dodge a blow at the last moment: both hands vibrate; swing the weapon: Link rushes, and each swing is a blow (Y works too)',
     'Ráfaga con el gesto: después de una esquiva perfecta un tajo la arranca y da cada golpe (test_vr_flurry.py)', 'Fijar a un enemigo y esquivar un golpe en el último momento: vibran las dos manos; dar un tajo: Link se lanza, y cada tajo es un golpe (Y también sirve)'),
    ('A10', 'BVR', 'Y', 'P', '', 'Lighting fires, cutting ropes by motion (test_vr_swing_element.py: the Flameblade burns the grass, and the three elemental blades spend their charge, swung as in the game\'s attack; magic rods cast where the player looks; test_vr_torch.py: a torch lit in a fire by the hand burns the grass; ropes not yet driven by a test)', 'A torch to the grass; cut a rope; the Flameblade, Frostblade and Thunderblade swung: a slash lets the element out, the way back does not; a magic rod swung casts where you look',
     'Prender fuego, cortar cuerdas con movimiento (test_vr_swing_element.py: la espada de fuego quema el pasto, y las tres espadas elementales gastan su carga, con el gesto igual que con el ataque del juego; las varas mágicas lanzan hacia donde se mira; test_vr_torch.py: una antorcha encendida en un fuego con la mano quema el pasto; las cuerdas todavía sin test)', 'Antorcha al pasto; cortar una cuerda; las espadas de fuego, hielo y rayo: un tajo suelta el elemento, la vuelta no; una vara mágica agitada lanza hacia donde mirás'),
    # ---- R. Bow
    ('R01', 'BVR', 'Y', 'Y', 'ok', 'Aiming with the hands (string hand to bow hand)', 'The arrow flies along the hands\' line, not where you look',
     'Apuntar con las manos (de la cuerda al arco)', 'La flecha sale por la línea de las manos, no hacia donde mirás'),
    ('R02', 'BVR', 'Y', 'Y', '', 'Trajectory arc (yellow dots) and its modes', 'Draw: the dots show; Options > VR > Bow trajectory: Full, Faint, Aiming dot only, Off',
     'Arco de trayectoria (puntos amarillos) y sus modos', 'Tensar: se ven los puntos; Opciones > VR > Trayectoria del arco: Completa, Tenue, Solo el punto de mira, Desactivada'),
    ('R03', 'Mod', 'Y', 'Y', '', 'The arrow stays on the bow while drawing', 'Draw: the arrow points at the bow, not anywhere',
     'La flecha queda sobre el arco al tensar', 'Tensar: la flecha apunta al arco, no a cualquier lado'),
    ('R04', 'Mod', 'Y', 'Y', '', 'No arrow when letting go of a bow menu', 'Bows menu, let go: no shot',
     'Al soltar un menú de arco no sale flecha', 'Menú de arcos y soltar: no dispara'),
    ('R05', 'SW', 'Y', 'Y', '', 'Slow motion jumping with the bow (test_vr_bow_slowmo.py: drawn by hand in the air, Link falls 0.7 m in a second against 22 m)', 'Jump from high and draw: slow motion',
     'Cámara lenta saltando con el arco (test_vr_bow_slowmo.py: tensado con la mano en el aire, Link cae 0,7 m en un segundo contra 22 m)', 'Saltar desde alto y tensar: cámara lenta'),
    ('R06', 'Mod', 'Y', 'Y', '', 'Aiming with the head', 'Options > VR > Aim the bow with your hands: off, arrows fly where you look',
     'Apuntar con la cabeza', 'Opciones > VR > Apuntar el arco con las manos: apagado, sale hacia donde mirás'),
    ('R07', 'BVR', 'Y', 'Y', '', 'The string follows the drawing hand', 'Draw: the string goes to your hand',
     'La cuerda sigue a la mano que tensa', 'Tensar: la cuerda va a tu mano'),
    ('R08', 'Mod', 'Y', 'Y', '', "Multi-shot bows (Lynel, Savage Lynel): every arrow follows the hands' aim, the spread about the bow (test_vr_bow.py --others 2)", 'Shoot a Savage Lynel Bow with the head turned away: all arrows go along the bow',
     'Arcos de disparo múltiple (de centaleón): todas las flechas siguen la puntería de las manos, la dispersión alrededor del arco (test_vr_bow.py --others 2)', 'Disparar un arco de centaleón salvaje con la cabeza girada: todas las flechas van por el arco'),
    # ---- U. Runes
    ('U01', 'BVR', 'Y', 'Y', '', 'Runes aimed with the head (the reticle)', 'Bombs, Stasis, Cryonis aim at the view\'s centre',
     'Runas apuntadas con la cabeza (retícula)', 'Bomba, Stasis, Cryonis apuntan al centro de la vista'),
    ('U02', 'Mod', 'Y', 'Y', '', 'The right trigger uses the rune', 'Rune out, right trigger: it is used',
     'El gatillo derecho usa la runa', 'Runa afuera, gatillo derecho: la usa'),
    ('U03', 'BVR+Mod', 'Y', 'Y', '', 'Magnesis by hand: left and right', 'Grab something with Magnesis, move the hand sideways',
     'Magnesis con la mano: izquierda y derecha', 'Agarrar algo con Magnesis, mover la mano al costado'),
    ('U04', 'Mod', 'Y', 'Y', '', 'Magnesis: up and down by hand', 'Raise and lower the hand: the object follows',
     'Magnesis: subir y bajar con la mano', 'Subir y bajar la mano: el objeto acompaña'),
    ('U05', 'Mod', 'Y', 'Y', '', 'Magnesis: the stick brings it near or far', 'Right stick up and down',
     'Magnesis: el stick acerca o aleja', 'Stick derecho arriba y abajo'),
    ('U06', 'Mod', 'Y', 'Y', '', 'Magnesis: the view does not turn by itself', 'Move the object: the view stays',
     'Magnesis: la vista no gira sola', 'Mover el objeto: la vista queda quieta'),
    ('U07', 'SW', 'Y', 'P', '', 'Stasis, Cryonis, bombs', 'Use them as usual',
     'Stasis, Cryonis, bombas', 'Usarlas normal'),
    ('U08', 'BVR', 'Y', 'Y', '', 'Magnesis: twist the wrist to spin the object (the grip held: it turns as the hand does; let go, it stays as left; test_vr_magnesis_spin.py)', 'Hold something with Magnesis, squeeze the grip and turn the wrist: it turns with the hand; let go of the grip: it stays turned (SAVAGEWIND_VR_MAGNESIS_SPIN=0: off)',
     'Magnesis: girar el objeto con la muñeca (con el grip apretado gira como la mano; al soltarlo queda como se dejó; test_vr_magnesis_spin.py)', 'Sostené algo con Magnesis, apretá el grip y girá la muñeca: gira con la mano; soltá el grip: queda girado (SAVAGEWIND_VR_MAGNESIS_SPIN=0: apagado)'),
    # ---- I. Objects
    ('I01', 'SW', 'Y', 'Y', '', 'Lifting objects (test_vr_throw.py)', 'A at a pot or a small rock: he lifts it',
     'Levantar objetos', 'A frente a una maceta o roca chica: la levanta'),
    ('I02', 'BVR', 'Y', 'Y', '', "Throwing with the hand's velocity (test_vr_throw.py)", 'Carrying it: right trigger pressed, swing the hand and let go: it flies where you threw',
     'Tirar con la velocidad de la mano', 'Cargándola: gatillo derecho apretado, tirar la mano y soltar: sale hacia donde tiraste'),
    ('I03', 'BVR', 'Y', 'Y', '', 'What you carry drawn in your hand(s) (test_vr_throw.py)', 'Carrying: small things in the right hand, big ones between the hands, scaled down',
     'Lo que cargás se ve en la mano', 'Cargando: lo chico en la mano derecha, lo grande entre las dos manos, achicado'),
    ('I04', 'Mod', 'Y', 'Y', 'ok', "The item windows: a chest's item, a new item, the inventory's description", "Open a chest; open the inventory: the boxes at the game's size and place",
     'Las ventanas de objetos: el del cofre, el objeto nuevo, la descripción del inventario', 'Abrir un cofre; abrir el inventario: los cuadros del tamaño y en el lugar del juego'),
    ('I05', 'SW', 'Y', 'Y', '', 'Riding a horse (test_vr_ride_swim.py)', 'Mount and ride: the view follows',
     'Montar a caballo', 'Subir y andar: la vista acompaña'),
    ('I06', 'SW', 'Y', 'Y', '', 'Gliding, climbing, swimming (climbing: test_vr_climb.py; swimming: test_vr_ride_swim.py; gliding: test_vr_glide.py, the jump in the air (the right stick up) opens it, ~3 m/s down, the stick steers, the eye in his head)', 'Try each',
     'Planear, escalar, nadar (escalar: test_vr_climb.py; nadar: test_vr_ride_swim.py; planear: test_vr_glide.py, el salto en el aire (stick derecho arriba) lo abre, ~3 m/s de bajada, el stick lo dirige, el ojo en su cabeza)', 'Probar cada uno'),
    ('I07', 'SW', 'Y', 'Y', '', 'Cooking, talking, shopping (test_vr_talk.py: talking to Kakariko\'s painter on the virtual screen from its start, through with A, the world back; test_vr_cook.py: five apples cooked at a stable\'s pot in first person; test_vr_shop.py: fire arrows bought twice in Kakariko)', 'Cook at a pot, buy at a shop',
     'Cocinar, hablar, comprar (test_vr_talk.py: hablar con el pintor de Kakariko en la pantalla virtual desde el principio, hasta el final con A, el mundo de vuelta; test_vr_cook.py: cinco manzanas cocinadas en la olla de un establo en primera persona; test_vr_shop.py: flechas de fuego compradas dos veces en Kakariko)', 'Cocinar en una olla, comprar en una tienda'),
    ('I08', 'BVR', 'Y', 'Y', '', 'Soothing the horse: on horseback with nothing in hand, the right trigger (BetterVR 1.0.2)', 'Ride with no weapon out and pull the right trigger: the horse calms down, no weapon is drawn; with a weapon out it attacks',
     'Calmar al caballo: montado y con la mano vacía, el gatillo derecho (BetterVR 1.0.2)', 'Montar sin arma afuera y apretar el gatillo derecho: el caballo se calma, no saca el arma; con un arma afuera ataca'),
    ('I09', 'Mod', 'Y', 'Y', '', "Petting the horse: an empty hand patting low ahead (its neck)", "Riding, pat the air low in front of you: Link pets the horse",
     'Acariciar al caballo: palmear con la mano vacía bajo y adelante (su cuello)', 'Montado, palmear el aire bajo y adelante: Link acaricia al caballo'),
    # ---- K. Comfort
    ('K01', 'BVR', 'Y', 'Y', '', 'Smooth turning and its speed', 'Options > VR > Turning speed',
     'Giro suave y su velocidad', 'Opciones > VR > Velocidad de giro'),
    ('K02', 'BVR', 'Y', 'Y', '', 'Snap turning and its angle', 'Options > VR > Snap angle',
     'Giro por pasos y su ángulo', 'Opciones > VR > Ángulo del paso'),
    ('K03', 'Mod', 'Y', 'Y', '', 'Turning with the head only', 'Turning: Head only; the stick does not turn',
     'Giro solo con la cabeza', 'Giro: Solo cabeza; el stick no gira'),
    ('K04', 'Mod', 'Y', 'Y', '', 'Comfort vignette while moving', 'Options > VR > Comfort vignette: High; walking darkens the edges',
     'Viñeta de confort al moverse', 'Opciones > VR > Viñeta de confort: Alta; caminar oscurece los bordes'),
    ('K05', 'BVR', 'Y', 'Y', '', 'Seated or standing', 'Options > VR > Play position: Standing uses your real height',
     'Sentado o parado', 'Opciones > VR > Posición de juego: Parado usa tu altura real'),
    ('K06', 'BVR', 'Y', 'Y', '', 'Height offset (-30 to +30 cm)', 'Options > VR > Height',
     'Ajuste de altura (-30 a +30 cm)', 'Opciones > VR > Altura'),
    ('K07', 'BVR+Mod', 'P', 'Y', '', 'Roomscale: walking in the room walks Link (the simple way)', 'Options > VR > Roomscale; two steps in the room: Link walks; at a wall the view comes back',
     'Escala de habitación: caminar en la sala camina a Link (la forma simple)', 'Opciones > VR > Escala de habitación; dos pasos en la sala: Link camina; contra una pared la vista vuelve'),
    ('K08', 'BVR', 'Y', 'Y', '', 'Comfort presets (Gentle, Balanced, Immersive)', 'Options > VR > Comfort preset; change a row after it: Custom',
     'Presets de confort (Suave, Equilibrado, Inmersivo)', 'Opciones > VR > Preset de confort; cambiar una fila después: Personalizado'),
    ('K09', 'BVR', 'N', 'N', '', "Full roomscale (Link's body moved with its own world casts)", 'Not done: the simple roomscale above',
     'Escala de habitación completa (el cuerpo de Link movido con sus propios rayos)', 'No hecho: está la versión simple'),
    # ---- H. HUD and menus
    ('H01', 'BVR', 'Y', 'Y', '', 'The HUD apart, floating ahead', 'Hearts and minimap on a panel ahead, not on the eyes',
     'El HUD aparte, flotando adelante', 'Corazones y minimapa en un panel delante, no pegados a los ojos'),
    ('H02', 'BVR', 'Y', 'Y', '', 'The HUD follows the gaze or stays', 'Options > VR > HUD follows your gaze: off, it stays low ahead',
     'El HUD sigue la mirada o queda fijo', 'Opciones > VR > El HUD sigue tu mirada: apagado, queda abajo'),
    ('H03', 'BVR', 'Y', 'Y', '', 'HUD size and distance', 'Options > VR > HUD size / HUD distance',
     'Tamaño y distancia del HUD', 'Opciones > VR > Tamaño / Distancia del HUD'),
    ('H04', 'BVR', 'Y', 'Y', '', 'Pause, map, inventory on the virtual screen', 'Open them: a floating screen',
     'Pausa, mapa, inventario en la pantalla virtual', 'Abrirlos: una pantalla flotante'),
    ('H05', 'Mod', 'Y', 'Y', '', "Savage Wind's overlay menu on the virtual screen", 'Open with F1 or hold the VR menu button for 0.6 s during play',
     'El menú de Savage Wind en la pantalla virtual', 'Abrir con F1 o mantener 0,6 s el botón menú del visor durante el juego'),
    ('H06', 'BVR', 'Y', 'Y', '', 'Performance overlay in the headset', 'Video > Performance overlay: up and to the right',
     'Overlay de rendimiento en el visor', 'Video > Overlay de rendimiento: arriba a la derecha'),
    ('H07', 'BVR', 'Y', 'Y', '', 'VR options in the game', 'Pause > System > Options > VR',
     'Opciones de VR dentro del juego', 'Pausa > Sistema > Opciones > VR'),
    ('H08', 'BVR', 'Y', 'Y', '', 'Controls guide page', 'Options > VR > Controls guide: each button and gesture',
     'Página de guía de controles', 'Opciones > VR > Guía de controles: cada botón y gesto'),
    ('H09', 'SW', 'Y', 'Y', '', 'Dialogues and texts readable (test_vr_text.py: the pause menu on the virtual screen, 1374x772, its text sharp; an NPC dialogue takes the same screen from its start, test_vr_talk.py)', 'Talk to someone: it reads well on the screen',
     'Diálogos y textos legibles (test_vr_text.py: el menú de pausa en la pantalla virtual, 1374x772, su texto nítido; un diálogo con un NPC usa la misma pantalla desde el principio, test_vr_talk.py)', 'Hablar con alguien: se lee bien en la pantalla'),
    ('H10', 'BVR', 'Y', 'P', '', 'Screen markers placed on the floating HUD (names, targets)', 'Lock on to an enemy, pin a map marker: the marker sits over the thing, not nearer the centre (HUD following the gaze)',
     'Marcadores de pantalla sobre el HUD flotante (nombres, objetivos)', 'Fijar un enemigo, poner un pin en el mapa: el marcador queda sobre la cosa, no más al centro (HUD que sigue la mirada)'),
    ('H11', 'BVR', 'Y', 'Y', '', "The stamina wheel placed for the floating HUD (first person: upper left, right of the champions' abilities; test_vr_stamina.py)", "Sprint or climb in first person with a save past the Divine Beasts: the wheel beside the champions' icons, not over Mipha's Grace",
     'La rueda de stamina ubicada para el HUD flotante (primera persona: arriba a la izquierda, a la derecha de las habilidades de los Elegidos; test_vr_stamina.py)', 'Correr o escalar en primera persona con una partida pasadas las Bestias Divinas: la rueda al lado de los íconos de los Elegidos, no sobre la Gracia de Mipha'),
    ('H12', 'BVR', '-', 'Y', '', 'UI blending fixes', 'Not needed here: the HUD is split another way; captures look right',
     'Arreglos de transparencias de la interfaz', 'No hace falta: el HUD se separa de otra forma; las capturas se ven bien'),
    ('H14', 'BVR', 'Y', 'Y', '', "The quick menus (weapons, shields, bows, arrows, runes) over the world in 3D, a still of it (SAVAGEWIND_VR_QUICK_3D=0: on the virtual screen; test_vr_quickmenu_world.py)", 'Hold a shoulder slot: the menu floats before the world, which stays sharp, in depth and in its place as you look round',
     'Los menús rápidos (armas, escudos, arcos, flechas, runas) sobre el mundo en 3D, quieto (SAVAGEWIND_VR_QUICK_3D=0: en la pantalla virtual; test_vr_quickmenu_world.py)', 'Mantener un lugar del hombro: el menú flota delante del mundo, que sigue nítido, con profundidad y en su lugar al mirar alrededor'),
    ('H15', 'BVR', 'Y', 'Y', '', "The arrows left, by the bow hand (SAVAGEWIND_VR_ARROW_COUNT=0: none; test_vr_arrow_count.py)", 'Bow out: the number beside the hand, one less for a shot, in the colour of the kind of arrow',
     'Las flechas que quedan, junto a la mano del arco (SAVAGEWIND_VR_ARROW_COUNT=0: no se muestra; test_vr_arrow_count.py)', 'Con el arco en la mano: el número al lado, uno menos por disparo, en el color del tipo de flecha'),
    ('H13', 'Mod', 'Y', 'Y', '', "VR loading tips: 16 tips of the headset's controls and gestures in the game's text language (SAVAGEWIND_VR_TIPS=0: the game's; test_vr_tips.py)", 'Load a save or warp: the loading screen shows a VR control tip in your language',
     'Consejos de carga de VR: 16 consejos de los controles y gestos del visor en el idioma de texto del juego (SAVAGEWIND_VR_TIPS=0: los del juego; test_vr_tips.py)', 'Cargar una partida o viajar: la pantalla de carga muestra un consejo de controles de VR en tu idioma'),
    # ---- E. Events and cutscenes
    ('E01', 'BVR', 'Y', 'Y', '', "Automatic cutscene mode (BetterVR's table of 1497 events)", 'Options > VR > Cutscenes: Automatic',
     'Modo de cinemáticas automático (tabla de 1497 eventos de BetterVR)', 'Opciones > VR > Cinemáticas: Automático'),
    ('E02', 'BVR', 'Y', 'Y', '', 'Cutscenes always first person, third person or flat', 'Try each mode with an event (opening a chest)',
     'Cinemáticas siempre en primera, tercera persona o en pantalla', 'Probar cada modo con un evento (abrir un cofre)'),
    ('E03', 'BVR', 'Y', 'Y', '', 'Black bars for cutscenes on the flat screen', 'Options > VR > Cutscene black bars',
     'Barras negras para cinemáticas en la pantalla', 'Opciones > VR > Barras negras en cinemáticas'),
    ('E04', 'Mod', 'Y', 'Y', '', 'Events without the frame rate drop (chests appearing, opening)', 'Clear a camp: the chest appears at a good frame rate',
     'Eventos sin bajada de fps (aparece el cofre, abrirlo)', 'Limpiar un campamento: aparece el cofre a buen fps'),
    ('E05', 'SW+Mod', 'Y', 'Y', '', 'Events that must run at 30 fps (Kohga) on the screen (test_vr_events.py held: the opening event held at 30 fps as Kohga\'s is, on the virtual screen at 30 frames a second)', 'Only if you get there',
     'Eventos que deben ir a 30 fps (Kohga) en la pantalla (test_vr_events.py held: el evento inicial retenido a 30 fps como el de Kohga, en la pantalla virtual a 30 cuadros por segundo)', 'Solo si llegás'),
    # ---- O. Options, install and platform
    ('O01', 'Mod', 'Y', 'Y', '', 'Installer Install BOTW VR.bat', 'Install from scratch',
     'Instalador Install BOTW VR.bat', 'Instalar de cero'),
    ('O02', 'Mod', 'Y', 'Y', '', 'The VR launcher (Savage Wind VR.exe)', 'Start it from Virtual Desktop',
     'El lanzador de VR (Savage Wind VR.exe)', 'Abrirlo desde Virtual Desktop'),
    ('O03', 'Mod', 'Y', 'Y', '', 'The options are kept between runs', 'Change one, restart: it stays',
     'Las opciones se guardan entre sesiones', 'Cambiar algo, reiniciar: sigue'),
    ('O04', 'Mod', 'Y', 'Y', '', 'The VR options in Spanish', 'Language Spanish: all VR texts in Spanish',
     'Las opciones de VR en español', 'Idioma español: todo lo de VR en español'),
    ('O05', 'Mod', 'Y', 'Y', '', 'The vr console command (status)', 'In-game console: vr',
     'El comando vr en la consola (estado)', 'Consola del juego: vr'),
    ('O06', 'Mod', 'Y', 'P', '', 'Linux (AppImage with VR)', 'Only with Linux and SteamVR / Monado / WiVRn',
     'Linux (AppImage con VR)', 'Solo si tenés Linux y SteamVR / Monado / WiVRn'),
    ('O07', 'BVR', 'Y', 'Y', '', 'Foveated rendering (Options > VR > Foveated rendering: Off, Low, Medium, High; a restart; experimental): the eyes\' full-size scene passes shaded coarser away from each eye\'s axis (VK_KHR_fragment_shading_rate\'s attachment, inside the game\'s own passes - no runtime extension needed); High: 12% at 1x1, 23% 2x2, 64% 4x4. RTX 3090: GPU busy 85.5% -> 76.5% at 2160-line eyes, 13.7 -> 16.0 fps GPU-bound at 3600 (test_vr_foveated.py: the edge in 4x4 blocks, the middle untouched, Multiview and Stereo)', 'On a GPU-bound headset (standalone, Steam Frame) or high eye resolution: try Medium; the edges should look softer, not the middle; compare the fps. The first minutes may stutter (shaders prepared again)',
     'Renderizado foveado (Opciones > VR > Renderizado foveado: Apagado, Bajo, Medio, Alto; al reiniciar; experimental): las pasadas de la escena de los ojos a tamaño completo se sombrean más gruesas lejos del eje de cada ojo (el adjunto de VK_KHR_fragment_shading_rate, dentro de las pasadas del juego - no hace falta extensión del runtime); Alto: 12% a 1x1, 23% 2x2, 64% 4x4. RTX 3090: la GPU ocupada 85,5% -> 76,5% con ojos de 2160 líneas, 13,7 -> 16,0 fps limitado por GPU a 3600 (test_vr_foveated.py: el borde en bloques de 4x4, el centro intacto, Multiview y Estéreo)', 'En un visor limitado por la GPU (autónomo, Steam Frame) o con resolución alta: probar Medio; los bordes deberían verse más suaves, el centro no; comparar los fps. Los primeros minutos pueden trabarse (se preparan de nuevo los shaders)'),
    ('O08', 'BVR', 'Y', 'P', '', 'Spectator view for recording (Options > VR > Spectator view): the monitor shows one eye without the HUD, its middle 16:9 across the window, black above and below (test_vr_spectator.py: the frames and the boxes; the picture itself not captured in play)', 'Turn it on, look at the monitor while playing: the world without the HUD, 16:9; does the headset still run smoothly?',
     'Vista de espectador para grabar (Opciones > VR > Vista de espectador): el monitor muestra un ojo sin el HUD, su centro 16:9 a lo ancho de la ventana, negro arriba y abajo (test_vr_spectator.py: los frames y los recuadros; la imagen misma no se captura en juego)', 'Encendela y mirá el monitor mientras jugás: el mundo sin el HUD, 16:9; ¿el visor sigue fluido?'),
    ('O27', 'BVR', 'Y', 'P', '', "Steady spectator view (Options > VR > Steady spectator view, off by default): the monitor's picture follows the head with a lag, its small shakes left out, a little closer in; sideways and up and down, a tilt stays (test_vr_spectator.py: the lag; the picture itself not captured in play)", 'Spectator view and this on, record the monitor while playing: steadier than with it off; the headset the same',
     'Vista de espectador estable (Opciones > VR > Vista de espectador estable, apagada por defecto): la imagen del monitor sigue la cabeza con retraso, sin sus temblores, un poco más de cerca; a los costados y arriba y abajo, la inclinación queda (test_vr_spectator.py: el retraso; la imagen misma no se captura en juego)', 'Con la vista de espectador y esta encendidas, grabá el monitor mientras jugás: más quieta que apagada; el visor igual'),
    ('O09', 'BVR', '-', '-', '', 'Boot straight into the game', 'Not needed: the VR launcher starts the game directly',
     'Arrancar directo al juego', 'No hace falta: el lanzador de VR arranca el juego directo'),
    ('O10', 'Mod', 'Y', 'Y', '', "A window the system keeps at another size (Steam Frame standalone, gamescope): the eyes at their own resolution, the eyes fused", 'Steam Frame: Options > VR > Eye resolution changes the sharpness; no eyestrain',
     'Ventana que el sistema deja de otro tamaño (Steam Frame standalone, gamescope): los ojos a su resolución y bien fusionados', 'Steam Frame: Opciones > VR > Resolución de los ojos cambia la nitidez; sin fatiga visual'),
    ('O11', 'Mod', 'Y', 'Y', '', 'No freezes from the monitor window: in play it is not updated (SAVAGEWIND_VR_MIRROR=1: shown)', 'Play with the game window on the monitor, move it: the headset never freezes (before: up to 2 s)',
     'Sin congelamientos por la ventana del monitor: jugando no se actualiza (SAVAGEWIND_VR_MIRROR=1: se muestra)', 'Jugar con la ventana del juego en el monitor, moverla: el visor nunca se congela (antes: hasta 2 s)'),
    ('O12', 'Mod', 'Y', 'Y', '', 'Lighter barriers between render passes in VR (SAVAGEWIND_VK_BARRIER_FRAG=0: as before)', 'Compare the fps with and without; the picture the same (terrain, grass, water, effects)',
     'Barreras más livianas entre pases de render en VR (SAVAGEWIND_VK_BARRIER_FRAG=0: como antes)', 'Comparar los fps con y sin; la imagen igual (terreno, pasto, agua, efectos)'),
    ('O13', 'Mod', 'Y', 'N', '', "(Stereo only; Multiview, the default since 2026-12-12, draws them once a pair already) The sun's shadows drawn once a stereo pair: off by default, the right eye's shadows came out wrong (SAVAGEWIND_VR_SHADOWS_ONCE=1: on)", 'Stand still near shadows (trees, rocks): the same shadows in both eyes',
     '(Solo Estéreo; Multiview, el modo por defecto desde 2026-12-12, ya las dibuja una vez por par) Las sombras del sol dibujadas una vez por par estéreo: apagado por defecto, las sombras del ojo derecho salían mal (SAVAGEWIND_VR_SHADOWS_ONCE=1: encendido)', 'Quieto cerca de sombras (árboles, rocas): las mismas sombras en los dos ojos'),
    ('O14', 'Mod', 'Y', 'Y', '', 'The HUD layer made once a stereo pair', 'The HUD (hearts, minimap, stamina) shows and updates as before',
     'La capa del HUD hecha una vez por par estéreo', 'El HUD (corazones, minimapa, vigor) se ve y se actualiza como antes'),
    ('O15', 'Mod', 'Y', 'Y', '', 'Linux 6.7+: the game geometry in video memory (SAVAGEWIND_NO_WRITE_WATCH=1: as before; Windows already had it)', 'Linux: the log says "write watch: userfaultfd" and "heap copy in video memory: on"',
     'Linux 6.7+: la geometría del juego en memoria de video (SAVAGEWIND_NO_WRITE_WATCH=1: como antes; Windows ya lo tenía)', 'Linux: el log dice "write watch: userfaultfd" y "heap copy in video memory: on"'),
    ('O16', 'Mod', 'Y', 'Y', '', 'The game\'s HUD drawn only in the right eye\'s frame, which makes the HUD layer (SAVAGEWIND_VR_HUD_ONCE=0: in both)', 'The HUD (hearts, minimap, stamina, prompts) shows and updates as before; compare the fps with and without',
     'El HUD del juego dibujado solo en el cuadro del ojo derecho, que arma la capa del HUD (SAVAGEWIND_VR_HUD_ONCE=0: en los dos)', 'El HUD (corazones, minimapa, vigor, indicaciones) se ve y se actualiza como antes; comparar los fps con y sin'),
    ('O17', 'Mod', 'P', 'N', '', '(Not needed: Multiview, the default since 2026-12-12, is one game frame a pair) Synchronous stereo, in progress (SAVAGEWIND_VR_SYNC=1, off by default): one game frame a pair, its lists translated again for the right eye with its camera - both eyes the same moment, the game simulated once a pair. The geometry and the light are right, eye-independent passes drawn once, the sun shadows right in both eyes; one far tree black and now and then a darker right eye (docs/vr/SYNC_STEREO.md)', 'Not for play yet',
     '(Ya no hace falta: Multiview, el modo por defecto desde 2026-12-12, es un cuadro del juego por par) Estéreo sincrónico, en desarrollo (SAVAGEWIND_VR_SYNC=1, apagado por defecto): un cuadro del juego por par, sus listas traducidas otra vez para el ojo derecho con su cámara - los dos ojos en el mismo momento, el juego simulado una vez por par. La geometría y la luz están bien, las pasadas que no dependen del ojo se dibujan una vez, las sombras del sol bien en los dos ojos; un árbol lejano negro y a veces el ojo derecho más oscuro (docs/vr/SYNC_STEREO.md)', 'Todavía no es para jugar'),
    ('O18', 'Mod', 'Y', 'Y', 'fail: in a headset (2026-11-25) smoke, part of the ground and an enemy marker showed in one eye only; item windows looked stretched up and down (fake_xr: the HUD layer is stretched in multiview only); things lower than they should be (missing terrain: fixed after); snow in a different place in each eye', 'Multiview (Options > VR > Rendering; the default - Automatic - since 2026-12-12): both eyes drawn in one pass from one game frame, the HUD apart, TAA per eye, smooth turning - 147.5 headset fps against 98.5 in stereo with TAA (fake_xr, RTX 3090, Ryzen 9 9950X3D, 5 interleaved runs). Not yet in it: object motion vectors for TAA, Video\'s Upscaler (Automatic picks Stereo when it is on; Sharpening and Colour per eye since 2026-11-26), a few 64x64 reflection passes left-eye only. 2026-11-25 (after that report): the HUD in its 16:9 layout as in Stereo, the right eye\'s outer edge complete (both eyes the union field), the right eye no longer the left one\'s picture in a third of the frames (Quest 3 dumps), eye-match at Kakariko 0.00-0.18% differing. 2026-12-12: with the eyes apart each eye draws from its own place (test_vr_eye_shift.py: the right eye at A against the left moved there, nothing beyond what moved in the time; Stereo alike), the eyes\' depth per eye; 196.5 headset fps against 122.5 in Stereo (165.9 before its constant-buffer copies were cut)', 'Play a while in the default mode: the hands and the world at the right depth in both eyes, no eye darker or doubled, turning with the stick smooth; compare the fps with Stereo',
     'Multiview (Opciones > VR > Renderizado; el modo por defecto - Automático - desde 2026-12-12): los dos ojos dibujados en una pasada desde un cuadro del juego, el HUD aparte, TAA por ojo, giro suave - 147,5 fps en el visor contra 98,5 en estéreo con TAA (fake_xr, RTX 3090, Ryzen 9 9950X3D, 5 corridas intercaladas). Todavía no tiene: vectores de movimiento por objeto para el TAA, Escalado de Video (Automático elige Estéreo si está activo; Nitidez y Color por ojo desde 2026-11-26), algunas pasadas de reflejos de 64x64 sólo en el ojo izquierdo. 2026-11-25 (después de ese reporte): el HUD en su diseño 16:9 como en Estéreo, el borde exterior del ojo derecho completo (los dos ojos con el campo unión), el ojo derecho ya no recibe la imagen del izquierdo en un tercio de los cuadros (capturas en un Quest 3), igualdad de ojos en Kakariko 0,00-0,18% distinto. 2026-12-12: con los ojos separados cada ojo dibuja desde su lugar (test_vr_eye_shift.py: el ojo derecho en A contra el izquierdo movido ahí, nada más allá de lo que se movió en ese tiempo; igual que Estéreo), la profundidad por ojo; 196,5 fps en el visor contra 122,5 en Estéreo (165,9 antes de recortar sus copias de constant buffers)', 'Jugar un rato en el modo por defecto: las manos y el mundo a la profundidad justa en los dos ojos, ningún ojo más oscuro ni doble, el giro con el stick suave; comparar los fps con Estéreo'),
    ('O19', 'Mod', 'Y', 'Y', '', 'Options > VR > Rendering (also in Savage Wind Configuration, the launcher): Automatic (recommended: Multiview when the driver has it and Video\'s Upscaler is off, else Stereo; since 2026-12-12), Stereo (most compatible), Multiview (faster), Mono; applies after a restart (SAVAGEWIND_VR_RENDER=auto, stereo, multiview or mono)', 'Pick each, restart: the log says "[vr] rendering: ..." and the picture and fps change; Automatic says multiview (automatic)',
     'Opciones > VR > Renderizado (también en Savage Wind Configuration, el launcher): Automático (recomendado: Multiview si el controlador lo tiene y el Escalado de Video está apagado, si no Estéreo; desde 2026-12-12), Estéreo (el más compatible), Multiview (más rápido), Mono; se aplica al reiniciar (SAVAGEWIND_VR_RENDER=auto, stereo, multiview or mono)', 'Elegir cada uno y reiniciar: el log dice "[vr] rendering: ..." y cambian la imagen y los fps; Automático dice multiview (automatic)'),
    ('O20', 'Mod', 'Y', 'Y', '', 'Mono: one centred picture shown to both eyes, no stereoscopic depth (for people who see with one eye, or for speed): only when chosen, never automatic. Both eyes the same bytes, the views from the head\'s centre, one game update a frame (test_vr_mono.py); 178.6 headset fps (fake_xr)', 'Options > VR > Rendering: Mono, restart: comfortable, menus and HUD single and readable; the 3D depth is gone (as it should)',
     'Mono: una imagen centrada para los dos ojos, sin profundidad estereoscópica (para quienes ven con un ojo, o por velocidad): sólo si se elige, nunca automático. Los dos ojos con los mismos bytes, las vistas desde el centro de la cabeza, una actualización del juego por cuadro (test_vr_mono.py); 178,6 fps en el visor (fake_xr)', 'Opciones > VR > Renderizado: Mono, reiniciar: cómodo, menús y HUD simples y legibles; sin profundidad 3D (como debe ser)'),
    ('O21', 'Mod', 'Y', 'Y', '', 'Multiview asked for (or Automatic) on a driver without it: Stereo, not the synchronous stereo prototype (SAVAGEWIND_VK_NO_MULTIVIEW=1 tries it)', 'Only on a GPU without multiview: the log says the driver has none and plays in Stereo',
     'Multiview pedido (o Automático) con un driver que no lo tiene: Estéreo, no el prototipo de estéreo sincrónico (SAVAGEWIND_VK_NO_MULTIVIEW=1 lo prueba)', 'Sólo con una GPU sin multiview: el log dice que el driver no lo tiene y juega en Estéreo'),
    ('O22', 'Mod', 'Y', 'Y', '', 'Options > VR > Experimental features (off by default; SAVAGEWIND_VR_EXPERIMENTAL=1): experimental paths run only with it on - today Rendering: Multiview; off, a chosen Multiview runs Stereo and the row says it needs it', 'Rendering: Multiview with it off: the row says "(needs Experimental features)", the game plays in Stereo; turn it on, restart: Multiview',
     'Opciones > VR > Funciones experimentales (apagado por defecto; SAVAGEWIND_VR_EXPERIMENTAL=1): lo experimental sólo corre encendido - hoy Renderizado: Multiview; apagado, Multiview elegido corre en Estéreo y la fila dice que lo necesita', 'Renderizado: Multiview con esto apagado: la fila dice "(requiere Funciones experimentales)" y se juega en Estéreo; encenderlo y reiniciar: Multiview'),
    ('O23', 'Mod', 'Y', 'Y', '', 'The game window on the monitor hidden while the headset session runs (Options > VR > Hide the window on the monitor, on; shown again when the session ends; SAVAGEWIND_VR_HIDE_WINDOW=0 keeps it)', 'Play in the headset: no game window on the desktop; Savage Wind Configuration stays open beside it; disconnect the headset: the window comes back',
     'La ventana del juego en el monitor oculta mientras corre la sesión del visor (Opciones > VR > Ocultar la ventana en el monitor, encendido; vuelve al terminar la sesión; SAVAGEWIND_VR_HIDE_WINDOW=0 la deja)', 'Jugar en el visor: sin ventana del juego en el escritorio; Savage Wind Configuration sigue abierta al lado; desconectar el visor: la ventana vuelve'),
    ('O24', 'Mod', 'Y', 'Y', '', 'Performance in VR (Options > VR > Performance, on by default): Draw distance Potato and SMAA in place of TAA in the headset only, Video\'s choices kept for flat play; +25% headset fps in Stereo, +24% in Multiview, +31% in Mono (fake_xr, RTX 3090; SAVAGEWIND_VR_PERFORMANCE=0 turns it off)', 'Play a while with it on and off (restart not needed): compare the fps and how far off trees and buildings show; the log says `[vr] performance: on`',
     'Rendimiento en VR (Opciones > VR > Rendimiento, encendido por defecto): Distancia de dibujado Potato y SMAA en lugar de TAA solo en el visor, lo elegido en Video se mantiene para el juego en plano; +25% fps del visor en Stereo, +24% en Multiview, +31% en Mono (fake_xr, RTX 3090; SAVAGEWIND_VR_PERFORMANCE=0 lo apaga)', 'Jugar un rato con y sin (no hace falta reiniciar): comparar los fps y a qué distancia aparecen árboles y edificios; el log dice `[vr] performance: on`'),
    ('O25', 'Mod', 'Y', 'Y', '', "BOTW VR's own version (alpha-YYYY.MM.DD.N) on the start screen and in the release files", 'The start screen says "Version alpha ..."; quote it in reports',
     'Versión propia de BOTW VR (alpha-AAAA.MM.DD.N) en la pantalla de inicio y en los archivos', 'La pantalla de inicio dice "Versión alpha ..."; citarla al reportar'),
    ('O26', 'Mod', 'Y', 'Y', '', 'Linux x86_64 AppImage: starts on software Vulkan (lavapipe) with no driver and says so; AppImageUpdate (.zsync) downloads only what changed', 'Run the AppImage in a machine with no Vulkan driver: the start screen with a notice; AppImageUpdate on an older AppImage',
     'AppImage x86_64: sin driver arranca con Vulkan por software (lavapipe) y lo avisa; AppImageUpdate (.zsync) baja sólo lo cambiado', 'Abrir el AppImage en una PC sin driver Vulkan: la pantalla de inicio con un aviso; AppImageUpdate sobre un AppImage anterior'),
    # ---- S. Savage Wind (the recomp) in VR
    ('S01', 'SW', 'Y', 'N', '', 'The whole game and both DLC (1.9.0)', 'Use something of the DLC (Majora\'s Mask, the Trial of the Sword)',
     'Todo el juego y los dos DLC (1.9.0)', 'Usar algo del DLC (Máscara de Majora, la prueba de la espada)'),
    ('S02', 'SW', 'Y', 'Y', '', 'Graphics presets (Potato to Savage; test_vr_video.py)', 'Video > Preset: the picture changes in the headset',
     'Presets gráficos (Potato a Savage; test_vr_video.py)', 'Video > Preset: cambia la imagen en el visor'),
    ('S03', 'SW', 'Y', 'Y', '', 'Draw distance, shadows, quality', 'Video > Advanced: it shows in the headset',
     'Distancia de dibujado, sombras, calidad', 'Video avanzado: se nota en el visor'),
    ('S04', 'SW', 'Y', 'P', '', 'DLSS / FSR 3 / FSR 4 / XeSS (test_vr_video.py: FSR 3 draws the scene at 2/3 in both eyes, ~230 world frames a second, no eye blended into the other - a shift explains 45% of their difference, SMAA 49%; DLSS and XeSS not offered on the test machine)', 'Video > Upscaler: does it look right in both eyes? (off recommended)',
     'DLSS / FSR 3 / FSR 4 / XeSS (test_vr_video.py: FSR 3 dibuja la escena a 2/3 en los dos ojos, ~230 cuadros de mundo por segundo, ningún ojo mezclado con el otro - un corrimiento explica 45% de su diferencia, SMAA 49%; DLSS y XeSS no se ofrecen en la máquina de prueba)', 'Video avanzado > Upscaler: ¿se ve bien en los dos ojos? (mejor apagado)'),
    ('S05', 'SW', '-', 'Y', '-', "FSR 3 / DLSS frame generation: off in the headset (measured 2026-12-11: each generated frame sent the headset the last real frame's pictures again, never an interpolated one; the runtime reprojects itself). SAVAGEWIND_VR_FG=1: on, for tests", 'Not for VR',
     'Generación de frames FSR 3 / DLSS: apagada en el visor (medido el 2026-12-11: cada frame generado le mandaba al visor otra vez las imágenes del último frame real, nunca una interpolada; el runtime reproyecta por su cuenta). SAVAGEWIND_VR_FG=1: encendida, para tests', 'No es para VR'),
    ('S06', 'SW', '-', '-', '-', 'HDR', 'In VR the window stays SDR',
     'HDR', 'En VR la ventana queda SDR'),
    ('S07', 'SW', 'Y', 'Y', '', 'Colour grading and colour vision in the headset (Colour vision did not reach the eyes until 2026-12-10; test_vr_colour.py)', 'Video > Colour > Saturation, Accessibility > Colour vision: both change the picture in both eyes and the HUD',
     'Gradación de color y daltonismo en el visor (Colour vision no llegaba a los ojos hasta el 2026-12-10; test_vr_colour.py)', 'Video > Color > Saturación, Accesibilidad > Daltonismo: los dos cambian la imagen en los dos ojos y el HUD'),
    ('S08', 'SW', '-', '-', '-', 'Keyboard and mouse', 'Not for VR',
     'Teclado y mouse', 'No aplica en VR'),
    ('S09', 'SW', '-', '-', '-', "Gyro, Steam Input (in VR a controller's gyroscope never aims, only a shrine apparatus takes it: test_vr_gyro_aim.py)", 'Not for VR',
     'Giroscopio, Steam Input (en VR el giroscopio de un control nunca apunta, solo lo toma un aparato de santuario: test_vr_gyro_aim.py)', 'No aplica en VR'),
    ('S10', 'SW', 'Y', 'P', '', 'Save profiles, backups, Wii U / Cemu import (test_vr_import.py: the test save to the Wii U\'s format and back, played in the headset, its flags the original\'s; profiles and backups not checked in VR)', 'Load an imported save',
     'Perfiles de guardado, backups, importar Wii U / Cemu (test_vr_import.py: la partida de prueba al formato de Wii U y de vuelta, jugada en el visor, sus flags los de la original; perfiles y backups sin probar en VR)', 'Cargar una partida importada'),
    ('S11', 'SW', 'Y', 'Y', '', 'Photo mode (the free camera) in the headset: the head on the free camera as on the game\'s in third person, both eyes, Link seen whole (until 2026-12-12 its view went to the eyes with no head tracking); test_vr_photo.py', 'Turn the free camera on in play: the view moves with your head, in 3D',
     'Modo foto (la cámara libre) en el visor: la cabeza sobre la cámara libre como sobre la del juego en tercera persona, los dos ojos, Link entero (hasta 2026-12-12 su vista llegaba a los ojos sin seguimiento de la cabeza); test_vr_photo.py', 'Activar la cámara libre en juego: la vista se mueve con la cabeza, en 3D'),
    ('S12', 'SW', 'Y', 'Y', '', 'Cheats, assists and the teleport (test_vr_teleport.py)', 'Teleport: the view arrives right',
     'Trucos, asistencias y teletransporte', 'Teletransportarse: la vista llega bien'),
    ('S13', 'SW', 'Y', 'N', '', 'amiibo', 'Use the amiibo rune',
     'amiibo', 'Usar la runa amiibo'),
    ('S14', 'SW', 'Y', 'Y', '', 'Quick inventory drop and sort', 'The drop gesture uses it',
     'Soltar y ordenar en el inventario rápido', 'El gesto de soltar lo usa'),
    ('S15', 'SW', '-', '-', '-', '30 to 360 fps', 'In VR the headset sets the frame rate (twice its Hz)',
     '30 a 360 fps', 'En VR los fps los marca el visor (el doble de su Hz)'),
    ('S16', 'SW', 'Y', 'N', '', 'Discord Rich Presence', 'Optional',
     'Discord Rich Presence', 'Opcional'),
    ('S17', 'SW', '-', 'Y', '-', 'Ray tracing: off in the headset (measured 2026-12-11: the eyes match, but 40 headset fps against 123 in Stereo). SAVAGEWIND_RT=1: on, for tests', 'Not for VR yet: its rows say why',
     'Ray tracing: apagado en el visor (medido el 2026-12-11: los ojos coinciden, pero 40 fps de visor contra 123 en Stereo). SAVAGEWIND_RT=1: encendido, para tests', 'Todavía no es para VR: sus filas dicen por qué'),
    ('S18', 'SW', 'Y', 'Y', '', 'SWMM+ (the mod manager): Configuration hands it the BOTW VR executable, and its Launch goes straight into the game in VR (test_vr_swmm.py); a mod\'s code patches keep VR\'s hooks in the functions they change (test_vr_mod_code.py)', 'Mods > Open SWMM+, deploy a mod, Launch: the game in the headset with it',
     'SWMM+ (el gestor de mods): la Configuración le pasa el ejecutable de BOTW VR, y su Launch entra directo al juego en VR (test_vr_swmm.py); los parches de código de un mod mantienen los hooks de VR en las funciones que cambian (test_vr_mod_code.py)', 'Mods > Abrir SWMM+, aplicar un mod, Launch: el juego en el visor con él'),
]

SECTIONS = [  # (id prefix, English title, Spanish title)
    ('V', 'V. Headset and picture', 'V. Visor e imagen'),
    ('P', 'P. View and camera', 'P. Vista y cámara'),
    ('B', 'B. Body and hands', 'B. Cuerpo y manos'),
    ('C', 'C. Controls (Quest layout)', 'C. Controles (esquema Quest)'),
    ('G', 'G. Gestures and body slots', 'G. Gestos y lugares del cuerpo'),
    ('A', 'A. Combat', 'A. Combate'),
    ('R', 'R. Bow', 'R. Arco'),
    ('U', 'U. Runes', 'U. Runas'),
    ('I', 'I. Objects', 'I. Objetos'),
    ('K', 'K. Comfort', 'K. Confort'),
    ('H', 'H. HUD and menus', 'H. HUD y menús'),
    ('E', 'E. Events and cutscenes', 'E. Eventos y cinemáticas'),
    ('O', 'O. Options, install and platform', 'O. Opciones, instalación y plataforma'),
    ('S', 'S. Savage Wind (the PC recomp) in VR', 'S. Savage Wind (el recomp de PC) en VR'),
]

IMPL = {'Y': '✅', 'P': '🟡', 'N': '❌', '-': '➖'}
AI = {'Y': '✅', 'P': '🟡', 'N': '⬜', '-': '➖'}


def human(h, es):
    if h == '': return '⬜'
    if h == '-': return '➖'
    if h == 'ok': return '✅'
    kind, _, what = h.partition(':')
    mark = '❌' if kind == 'fail' else '🟡'
    return mark + (' ' + what.strip() if what else '')


TEXT = {
    'en': dict(
        title='# VR feature table',
        intro="""Every feature of this mod, of BetterVR (the reference, for the Wii U game on Cemu) and of Savage Wind (the PC
recomp it builds on) that matters in VR, with three checks each. This table is the project's control list: it is
generated from [features.py](features.py) (edit the rows there and run `python3 docs/vr/features.py`).
En español: [FEATURES.es.md](FEATURES.es.md).

- **Implemented**: ✅ done, 🟡 partly, ❌ not yet, ➖ not needed here.
- **AI validated**: ✅ checked by an automated test (the fake_xr runtime, the hand simulator, a unit test or a
  profile; never a headset), 🟡 partly, ⬜ not checked yet.
- **Human validated**: what the player saw in the headset. ⬜ not tested yet, ✅ works, ❌ fails, 🟡 partly. Only
  the player fills it: test a row and report it by its ID (for example "C07 fails: B still runs"), with a capture of
  the game window and `savagewind.log` if you can.
- **Origin**: BVR from BetterVR, Mod this mod's own, SW Savage Wind's.""",
        head='| ID | Feature | Origin | Implemented | AI validated | Human validated | How to test |',
        summary='Summary: {n} features; implemented {i}, AI validated {a}, human validated {h}, failing in the headset {f}.',
        beyond="""## Where this mod goes beyond BetterVR

- Native, no emulator: a much higher frame rate (about 110 stereo pairs a second at 1080 lines an eye on an RTX 3090,
  measured against fake_xr).
- Savage Wind's graphics: DLSS, FSR, render scale, draw distance, shadows, TAA per eye.
- The 1.9.0 game with both DLC.
- Its own Quest layout, Magnesis up and down by hand, the arrow on the bow, the Quest's button icons.
- Tests with no headset (fake_xr, the hand simulator)."""),
    'es': dict(
        title='# Tabla de features de VR',
        intro="""Cada feature de este mod, de BetterVR (la referencia, para el juego de Wii U en Cemu) y de Savage Wind (el recomp
de PC en el que se apoya) que importa en VR, con tres controles cada una. Esta tabla es la lista de control del
proyecto: se genera desde [features.py](features.py) (las filas se editan ahí y se corre `python3 docs/vr/features.py`).
In English: [FEATURES.md](FEATURES.md).

- **Implementado**: ✅ hecho, 🟡 en parte, ❌ todavía no, ➖ acá no hace falta.
- **Validado IA**: ✅ comprobado por una prueba automática (el runtime fake_xr, el simulador de manos, un test
  unitario o un perfil; nunca un visor), 🟡 en parte, ⬜ todavía no.
- **Validado humano**: lo que vio el jugador con el visor puesto. ⬜ sin probar, ✅ anda, ❌ falla, 🟡 en parte. Solo
  lo completa el jugador: probá una fila y reportala por su ID (por ejemplo "C07 falla: B todavía corre"), con una
  captura de la ventana del juego y el `savagewind.log` si podés.
- **Origen**: BVR de BetterVR, Mod propio de este mod, SW de Savage Wind.""",
        head='| ID | Feature | Origen | Implementado | Validado IA | Validado humano | Cómo probar |',
        summary='Resumen: {n} features; implementadas {i}, validadas por IA {a}, validadas por humano {h}, fallando en el visor {f}.',
        beyond="""## Donde este mod va más allá de BetterVR

- Nativo, sin emulador: muchos más fps (unos 110 pares estéreo por segundo a 1080 líneas por ojo en una RTX 3090,
  medido con fake_xr).
- Lo gráfico de Savage Wind: DLSS, FSR, escala de render, distancia de dibujado, sombras, TAA por ojo.
- El juego 1.9.0 con los dos DLC.
- Un esquema de controles propio para Quest, Magnesis arriba y abajo con la mano, la flecha sobre el arco, los íconos
  del Quest.
- Pruebas sin visor (fake_xr, el simulador de manos)."""),
}


def write(lang):
    t = TEXT[lang]
    es = lang == 'es'
    n = len(ROWS)
    i = sum(r[2] == 'Y' for r in ROWS)
    a = sum(r[3] == 'Y' for r in ROWS)
    h = sum(r[4] == 'ok' for r in ROWS)
    f = sum(r[4].startswith('fail') for r in ROWS)
    out = [t['title'], '', t['intro'], '', t['summary'].format(n=n, i=i, a=a, h=h, f=f), '']
    for pre, en_t, es_t in SECTIONS:
        out += ['## ' + (es_t if es else en_t), '', t['head'], '|---|---|---|---|---|---|---|']
        for r in ROWS:
            if not r[0].startswith(pre): continue
            name, how = (r[7], r[8]) if es else (r[5], r[6])
            out.append('| %s | %s | %s | %s | %s | %s | %s |' % (r[0], name, r[1], IMPL[r[2]], AI[r[3]], human(r[4], es), how))
        out.append('')
    out.append(t['beyond'])
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'FEATURES.es.md' if es else 'FEATURES.md')
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    ids = [r[0] for r in ROWS]
    assert len(ids) == len(set(ids)), 'duplicate ids'
    for r in ROWS:
        assert len(r) == 9 and r[2] in IMPL and r[3] in AI, r[0]
    write('en')
    write('es')
    print('wrote FEATURES.md and FEATURES.es.md (%d rows)' % len(ROWS))
