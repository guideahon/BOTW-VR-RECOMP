#!/usr/bin/env python3
"""BOTW VR's regression suite: every check that once found a bug, run as one, before every release (docs/vr/TESTING.md
"Before every release"). Each case names the bug it guards against; a case is added here whenever a test finds a
bug, and is never taken out because the bug is fixed - that is what it is for.

  python tools/vr/regress.py --save <scratch save, the 100% one> [--exe build/native-vr/savagewind]
        [--quick] [--only id ...] [--list] [--out build/vr/regress]

--quick runs the cases of the default mode (Automatic: Multiview since 2026-12-12, Stereo where a case asks) and the unit tests (~15 min); without it every mode (~45 min). Prints a
table and writes <out>/regress.json; the exit code is the number of failed cases. The fps floors are this project's
reference PC's (RTX 3090, Ryzen 9 9950X3D; fake_xr, the Performance preset on): --no-perf leaves them out elsewhere.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.abspath(os.path.join(HERE, '..', '..'))
PY = sys.executable
MV = ['SAVAGEWIND_VR_RENDER=multiview', 'SAVAGEWIND_VR_EXPERIMENTAL=1']

# (id, quick, the bug it guards against, the command; {exe} {save} {out} {B} filled in)
CASES = [
    ('unit-gestures', True, 'right A dropped Link off a tree instead of taking an apple (Quest layout, 2026-11-26); the '
     'controls\' mapping', ['make', '-s', 'VR=1', 'DEPS={deps}', 'B={B}', '{B}/test_vr_gestures', '&&', '{B}/test_vr_gestures']),
    ('windows-syntax', True, 'the sources did not compile for Windows and a release went out without its zip (2026-12-27)',
     [PY, 'tools/vr/check_windows.py', '{deps}']),
    ('scope-stall', False, 'the scope stopped short of where the player looks when the game stalled as it opened (2026-12-27)',
     [PY, 'tools/vr/test_vr_scope_stall.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('canted', False, 'a headset with its panels turned apart (Pimax, Index): Multiview\'s shadows were elsewhere in the right eye '
     '(2026-12-27)', [PY, 'tools/vr/test_vr_canted.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('canted-stereo', False, 'the far fog and the light do not go by the head\'s turn: the eyes turned apart, in Stereo (no bug yet)',
     [PY, 'tools/vr/test_vr_canted.py', '--mode', 'stereo', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('rune-gone-magnesis', False, 'the object Magnesis has gone out of the world while the hand is on it: the game plays on (Savage Wind '
     '#1829, BetterVR 1.0.3\'s crash; no bug here yet)', [PY, 'tools/vr/test_vr_magnesis_spin.py', '--gone', 'magnesis', '--exe', '{exe}',
                                                          '--save', '{save}', '--out', '{out}']),
    ('rune-gone-stasis', False, 'the object Stasis has gone out of the world while the hand is on it: the game plays on (Savage Wind '
     '#1829, BetterVR 1.0.3\'s crash; no bug here yet)', [PY, 'tools/vr/test_vr_magnesis_spin.py', '--gone', 'stasis', '--exe', '{exe}',
                                                          '--save', '{save}', '--out', '{out}']),
    ('memory', False, 'a memory watched again: the movie whole on the virtual screen, with its subtitles (BetterVR 1.0.3 '
     'mended them cut off; no bug here)', [PY, 'tools/vr/test_vr_memory.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('menu-hitch', False, 'opening a menu, the map or the scope stopped the game for 0.3 s: the hidden window\'s present (X11, '
     '2026-12-27)', [PY, 'tools/vr/test_vr_menu_hitch.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('unit-pair', True, 'which eye each game frame draws, in every order (Stereo\'s pair)',
     ['make', '-s', 'VR=1', 'DEPS={deps}', 'B={B}', '{B}/test_vr_pair', '&&', '{B}/test_vr_pair']),
    ('version', True, 'the start screen showed Savage Wind\'s version, not BOTW VR\'s (2026-11-26)',
     ['{exe}', 'version']),
    ('launcher-first', True, 'Savage Wind Configuration did not come first in a VR build on Windows (2026-11-26); here '
     'Linux\'s, the same code path', [PY, 'tools/vr/test_vr_live_launcher.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('hands-moving-stereo', True, 'moving hands crossed between the eyes in Stereo (26.2\'s tester, 2026-11-26)',
     [PY, 'tools/vr/test_vr_hands_moving.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--mode', 'stereo']),
    ('hands-walking-stereo', True, 'walking, the hands half a step apart between the eyes (2026-11-26); hands crossed '
     'turning with the stick (2026-11-25)', [PY, 'tools/vr/test_vr_stereo_sync.py', '--exe', '{exe}', '--save', '{save}',
                                            '--out', '{out}', '--mode', 'compat', '--walk']),
    ('pair-anchor-stereo', True, 'turning, the right eye drawn from another place (2026-11-24, Steam Frame); the view '
     'standing still then jumping 0.35 rad (2026-11-25)', [PY, 'tools/vr/test_vr_stereo_sync.py', '--exe', '{exe}',
                                                           '--save', '{save}', '--out', '{out}', '--mode', 'compat']),
    ('body-walk-stereo', True, 'walking, Link\'s body posed again in the right eye\'s frame: "the whole body flickers" '
     '(2026-11-27)', [PY, 'tools/vr/test_vr_body_walk.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('body-run-gear', True, 'running, the weapons on Link\'s back went in and out of his body\'s turn frame to frame: '
     '"cuando corro a veces aparecen y desaparecen las armas o el cuerpo de link" (2026-11-29); a claymore and another '
     'shield on his back', [PY, 'tools/vr/save_equip.py', '{save}', '{out}/save_claymore', 'Weapon_Lsword_037',
                            'Weapon_Shield_022', '&&', PY, 'tools/vr/test_vr_body_run.py', '--exe', '{exe}', '--save',
                            '{out}/save_claymore', '--out', '{out}']),
    ('body-run-gear-90', True, 'body-run-gear at a headset\'s 90 Hz with the save\'s own gear: the old code held at fake_xr\'s '
     '~200 fps, the tester saw it at the headset\'s rate (B14; passes since 2026-12-18)',
     [PY, 'tools/vr/test_vr_body_run.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--env', 'FAKE_XR_HZ=90']),
    ('no-mouth-disc', True, 'the body slots\' guide put a light-blue disc in front of the face whenever the hands came '
     'near the mouth: "saques el círculo celeste que aparece al poner las manos cerca de la boca" (2026-11-29); the '
     'whistle kept', [PY, 'tools/vr/test_vr_slot_guide.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('slot-pictures', True, 'the body slots\' guide shows what is at the slot a hand is over: the weapon, the bow, the '
     'Slate, see-through once in the hand (its disc alone is behind the head, out of view); its first run also found a '
     'read past a table, here and in the arrow count, that at times ended the game (2026-12-27)',
     [PY, 'tools/vr/test_vr_slot_pictures.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('colour-in-headset', True, 'Accessibility > Colour vision was put on the window\'s picture only: the eyes take the '
     'game\'s picture before it, so it never reached the headset (2026-12-10); Video > Colour\'s Saturation with it',
     [PY, 'tools/vr/test_vr_colour.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('swmm', True, 'SWMM+ with BOTW VR: Configuration names the VR executable in SWMM+\'s settings and SWMM+\'s Launch '
     'goes straight into the game in the headset (Savage Wind 0.7 integrated SWMM+; no bug yet)',
     [PY, 'tools/vr/test_vr_swmm.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('spectator', True, 'Options > VR > Spectator view: the window updated in play with one eye\'s HUD-less 16:9 picture, '
     'and stopping when turned off (new 2026-12-11)', [PY, 'tools/vr/test_vr_spectator.py', '--exe', '{exe}', '--save',
                                                       '{save}', '--out', '{out}']),
    ('throw', True, 'a lifted object thrown with the hand\'s velocity, drawn in the hand while carried (I01-I03); since '
     'Savage Wind 0.7.1 the bomb is over Link\'s head once the rune is chosen, which the test\'s script had not followed',
     [PY, 'tools/vr/test_vr_throw.py', '--save', '{save}', '--out', '{out}']),
    ('teleport', True, 'the teleport (goto, as the Cheats page): the view arrives in Link\'s head at four places, the eyes '
     'keep getting pictures (S12; no bug yet)', [PY, 'tools/vr/test_vr_teleport.py', '--exe', '{exe}', '--save', '{save}',
                                                 '--out', '{out}']),
    ('ride-swim', False, 'riding a horse (mount, walk, spur, brake) and swimming in VR (I05, I06; no bug yet; ~20 min)',
     [PY, 'tools/vr/test_vr_ride_swim.py', '--save', '{save}']),
    ('head-shadow', True, 'first person: Link\'s head hidden from the eyes by squeezing its bones took its shadow too; '
     'then zeroing its shapes\' draw switches did as well, the test passing by chance (2026-12-15); now its materials '
     'leave the camera\'s passes and the shadow keeps the head (B08), shown and hidden again live',
     [PY, 'tools/vr/test_vr_head_shadow.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('magnesis-spin', True, 'Magnesis: the wrist turns the held object (U08; no bug yet): an iron box follows the hand\'s '
     'turn with the grip held and stays as left once it is let go (the game puts it back at a quarter turn)',
     [PY, 'tools/vr/test_vr_magnesis_spin.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('magnesis-spin-stuck', True, 'Magnesis\'s spin on an object that does not turn (a door, a sliding block: BetterVR leaves '
     'them alone) gives up within a second instead of pushing on (2026-12-15)',
     [PY, 'tools/vr/test_vr_magnesis_spin.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--stuck']),
    ('head-shadow-multiview', True, 'B08 in Multiview: the head out of both eyes\' one pass, its shadow kept (2026-12-15)',
     [PY, 'tools/vr/test_vr_head_shadow.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--mode', 'multiview']),
    ('through-walls', True, 'third person, Camera through walls: the game\'s camera pulled in by a rock behind Link is put '
     'back at its free distance; off, left as the game has it (P14, 2026-12-11)',
     [PY, 'tools/vr/test_vr_through_walls.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('video-settings', True, 'Video settings in the headset: Render scale, Snapdragon GSR and the graphics presets '
     'taken live in both eyes (V09, V17, S02; no bug yet, the rows had no automated check)',
     [PY, 'tools/vr/test_vr_video.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('vr-loading-tips', True, 'the game\'s loading tips told a VR player about buttons and the gyro, not the headset\'s '
     'controls: "podríamos cambiar los mensajes ingame de carga por instrucciones específicas del juego en VR" '
     '(2026-11-29); in Spanish, the user\'s language', [PY, 'tools/vr/test_vr_tips.py', '--exe', '{exe}', '--save',
                                                       '{save}', '--out', '{out}', '--lang', 'USes']),
    ('menu-heading-stereo', True, 'closing a menu, the view swung round for a frame or two by the head\'s turn and by the '
     'turns kept from it (178 degrees): the game hands back a blend of its camera and ours, taken as its own (2026-12-25)',
     [PY, 'tools/vr/test_vr_menu_heading.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--mode', 'stereo']),
    ('menu-heading-multiview', False, 'menu-heading-stereo in Multiview (one jump in 8 closes before the fix, 2026-12-25)',
     [PY, 'tools/vr/test_vr_menu_heading.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--mode', 'multiview']),
    ('fire-light-stereo', True, 'the lights worked out for a centred field in the off-centre eyes: a torch lit things on '
     'one side in one eye and on the other in the other (2026-11-27; Lurelin at night 33% of the picture apart)',
     [PY, 'tools/vr/test_vr_eye_match.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--mode', 'stereo',
      '--place', 'Lurelin', '--hour', '21', '--yaws', '90', '180', '--limit', '4', '--edge', '0.2']),
    ('third-person-stereo', True, 'third person: the left eye a frame behind orbiting (25.9) and the head\'s turn put on '
     'twice (26.2\'s tester, 2026-11-26)', [PY, 'tools/vr/test_vr_third_person.py', '--exe', '{exe}', '--save', '{save}',
                                            '--out', '{out}', '--mode', 'stereo']),
    ('bow-multishot', True, 'a Lynel bow\'s other arrows flew where the head looked, the main one along the bow '
     '(2026-11-27); the bow aimed by hand at all (2026-11-11)',
     [PY, 'tools/vr/save_equip.py', '{save}', '{out}/save_lynel', 'Weapon_Bow_032', '&&', PY, 'tools/vr/test_vr_bow.py',
      '--exe', '{exe}', '--save', '{out}/save_lynel', '--out', '{out}', '--others', '2']),
    ('attack-no-anim', True, 'a swing played Link\'s attack animation under the hands that follow the controllers: '
     '"as if Link had four arms" (2026-11-27); sleeves and gloves off the arms', [PY, 'tools/vr/test_vr_attack_arms.py',
                                                                            '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('eye-res-live', True, 'Eye resolution changed in play drew nothing new: the window hidden (the default), play\'s '
     'frames skipped the render scale (2026-11-29); the page\'s ends, 720 and 3600',
     [PY, 'tools/vr/test_vr_eye_res.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--heights', '720', '1080',
      '2160', '3600']),
    ('climb-eye', True, 'climbing, the eye 0.38 m over Link\'s head and 0.32 m back (2026-11-26)',
     [PY, 'tools/vr/test_vr_climb.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('eyes-stereo', True, 'something drawn in one eye only, a darker eye, the eyes apart after a menu, in third person '
     '(seven places; Stereo\'s fires flicker per eye: up to 15%)', [PY, 'tools/vr/bench/validate.py', '--exe', '{exe}',
                                                                    '--save', '{save}', '--out', '{outdir}', '--case',
                                                                    'eyes-stereo', '--limit', '15', '--min-fps', '{fps_stereo}',
                                                                    '--env', 'SAVAGEWIND_VR_RENDER=stereo']),
    ('gyro-aim', False, 'a controller\'s gyroscope (a gamepad, DSU, a handheld\'s own) turned the game\'s aiming camera and '
     'the view swung with it while drawing the bow (13-30 degrees, 2026-12-18): fake_dsu.py swinging, the view held',
     [PY, 'tools/vr/test_vr_gyro_aim.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('talk', False, 'a talk whose name starts NPC_ (Kakariko\'s painter, NPC_artist_009) showed the eyes\' picture until '
     'the dialogue box drew, then the virtual screen (only Npc_ went to it at once, 2026-12-18); the talk gone through '
     'with A and the world back after it (I07)',
     [PY, 'tools/vr/test_vr_talk.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('events', False, 'events (cutscenes) in each SAVAGEWIND_VR_EVENTS mode, and one held at the console\'s 30 fps (as '
     'Master Kohga\'s entrance is, E05) on the virtual screen at ~30 frames a second: the test existed but was not in '
     'the suite (2026-12-18)', [PY, 'tools/vr/test_vr_events.py', '--out', '{out}']),
    ('mod-code', False, 'a mod\'s code patches (SWMM+\'s patches.txt, from a .pchtxt / .ips) on a function VR hooks: '
     'the function translated again with the mod\'s change has to keep VR\'s hook sites (the bow aimed by the hand; '
     'no bug yet, STATUS 3 "which mods break VR", 2026-12-18)',
     [PY, 'tools/vr/test_vr_mod_code.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('controllers', False, 'the Pico 4 / Neo 3 and Vive Cosmos controllers\' bindings refused by a runtime that knows them: '
     'their extensions never enabled (C29, 2026-12-18); every profile\'s paths as the OpenXR spec has them, with and '
     'without the extensions offered', [PY, 'tools/vr/test_vr_controllers.py', '--exe', '{exe}', '--save', '{save}',
                                        '--out', '{out}']),
    ('map-close-stereo', False, 'closing the map, the first frame back went to the left eye from the game\'s own camera: '
     'Link from behind in one eye for a frame (the map left between the game\'s camera sets of a frame; eyes-stereo\'s '
     'after_minus one run in two, 2026-12-18); six closes, the frames counted', [PY, 'tools/vr/test_vr_menu_flicker.py',
     '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--menu', 'minus', '--rounds', '6', '--post', '6']),
    ('eyes-multiview', False, 'smoke, ground, snow and markers in one eye only; the right eye the left one\'s picture '
     '(Multiview, 2026-11-25)', [PY, 'tools/vr/bench/validate.py', '--exe', '{exe}', '--save', '{save}', '--out', '{outdir}',
                                 '--case', 'eyes-multiview', '--limit', '1.0', '--min-fps', '{fps_multiview}', '--env'] + MV),
    ('mv-layers', False, 'Multiview: the land and the sky apart between the eyes after teleports, one boot in six (the sun\'s '
     'shadow copy per eye, its depth twin by the game\'s layers; constants kept too long); the light shafts the left eye\'s in '
     'both (2026-12-17)', [PY, 'tools/vr/test_vr_mv_layers.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('mv-vectors', False, 'Multiview: no motion vectors of the objects (people, animals, Link\'s body) for TAA with Performance '
     'off - the history looked one present back, where a multiview frame draws nothing; both eyes\' vectors now, close '
     '(2026-12-18)', [PY, 'tools/vr/test_vr_mv_vectors.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('mv-vectors-one-eye', False, 'mv-vectors with the eyes in one place: the eyes\' vectors the same (the right eye\'s from '
     'the left\'s clip space, 2026-12-18)', [PY, 'tools/vr/test_vr_mv_vectors.py', '--exe', '{exe}', '--save', '{save}',
     '--out', '{out}', '--ipd', '0']),
    ('taa-stereo', False, 'TAA with a history shared by the eyes: each blended into the other. Savage Wind b418bd1\'s light TAA '
     'brought one more image kept between frames (the last 8 lumas) that both eyes wrote (2026-12-25)',
     [PY, 'tools/vr/test_vr_taa.py', '--save', '{save}', '--out', '{out}']),
    ('taa-multiview', False, 'taa-stereo in Multiview: its TAA per layer (2026-12-25)',
     [PY, 'tools/vr/test_vr_taa.py', '--save', '{save}', '--out', '{out}', '--mode', 'multiview']),
    ('scene-post-multiview', False, 'Volumetric fog, Finer ambient occlusion, Debanding and Outlines were taken in Multiview '
     'and did nothing (2026-12-25): each drawn, and alike in both eyes',
     [PY, 'tools/vr/test_vr_scene_post.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('flurry-swing', False, 'a perfect dodge\'s flurry rush needed Y: a swing starts it and gives its blows (2026-12-25)',
     [PY, 'tools/vr/test_vr_flurry.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('eyes-mono', False, 'Mono: both eyes the same picture', [PY, 'tools/vr/bench/validate.py', '--exe', '{exe}', '--save',
                                                             '{save}', '--out', '{outdir}', '--case', 'eyes-mono', '--limit',
                                                             '0.05', '--min-fps', '{fps_mono}', '--env',
                                                             'SAVAGEWIND_VR_RENDER=mono']),
    ('depth-per-eye', True, 'the eyes\' depth to the compositor (V15): Multiview gave none (Automatic fell back to Stereo '
     'for it; its right eye, the frame\'s second present, found no depth) until 2026-12-12; each eye its own',
     [PY, 'tools/vr/test_vr_depth.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('photo-mode', True, 'photo mode (the free camera) in the headset: its view went to the eyes with no head tracking, '
     'the eyes the same, first person kept (S11, 2026-12-12)', [PY, 'tools/vr/test_vr_photo.py', '--exe', '{exe}', '--save',
                                                              '{save}', '--out', '{out}']),
    ('improvised-weapons', True, 'a torch and a tree branch swung by hand hit as a sword does (B07; no bug yet)',
     [PY, 'tools/vr/test_vr_improvised.py', '--save', '{save}', '--out', '{out}']),
    ('modes-match', True, 'Multiview\'s terrain did not blend over what stands in it, in both eyes alike: '
     'reads of a target bound to their own pass got an empty texture (every test set eye against eye; 2026-12-25). Against '
     'Mono', [PY, 'tools/vr/test_vr_modes_match.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('weapon-back', True, 'the bow put away over the left shoulder brings back the weapon it was taken out over (G15; new, '
     '2026-12-25)', [PY, 'tools/vr/test_vr_weapon_back.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('cook', True, 'cooking at a stable\'s pot: apples held from the inventory, A at the pot, seen in first person to the '
     'dish\'s card and the world after it (I07; no bug yet, 2026-12-26)', [PY, 'tools/vr/test_vr_cook.py', '--shots', '--exe', '{exe}',
                                                                         '--save', '{save}', '--out', '{out}']),
    ('shop', True, 'buying in a shop: fire arrows on Kakariko\'s counter, twice, on the virtual screen, the rupees paid and the '
     'world back (I07; no bug yet, 2026-12-26)', [PY, 'tools/vr/test_vr_shop.py', '--exe', '{exe}', '--save', '{save}',
                                                 '--out', '{out}']),
    ('swing-element', True, 'an elemental blade swung by hand burns, freezes or shocks and spends its charge as the game\'s '
     'attack does (its element never came out: only the attack button\'s did, 2026-12-26)',
     [PY, 'tools/vr/test_vr_swing_element.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('swing-rod', True, 'a magic rod casts when it is swung, where the player looks (only the attack button cast, and where '
     'Link faces: off to a side with the head turned, 2026-12-26)',
     [PY, 'tools/vr/test_vr_swing_element.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--items',
      'Weapon_Sword_060', 'Weapon_Sword_048']),
    ('torch-fire', True, 'a torch held in a fire by the hand lights, and lights the grass it is swung at (A10; no bug yet)',
     [PY, 'tools/vr/test_vr_torch.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('scope-look', True, 'the scope opens where the player looks (it opened the way the game\'s camera points), and the right '
     'stick aims it: up jumped, which put it away, and sideways was snap turning\'s (2026-12-26)',
     [PY, 'tools/vr/test_vr_scope_look.py', '--part', 'scope', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('camera-rune', True, 'the Camera rune: its zoom (no control gave it, and the right trigger put the camera away) and its '
     'picture of oneself (the stick\'s aim had taken its button), the inventory and the album from it (2026-12-26)',
     [PY, 'tools/vr/test_vr_scope_look.py', '--part', 'rune', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('rune-stays', True, 'the runes\' menu opened with the left hand up went back to the first rune by itself: the raised guard\'s ZL (2026-12-27)',
     [PY, 'tools/vr/test_vr_rune_stays.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('parry', True, 'the shield shoved ahead parries with the guard by the raised hand too (only the trigger\'s guard was looked '
     'at, 2026-12-26), and raising or lowering it does not',
     [PY, 'tools/vr/test_vr_parry.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('quickmenu-world', True, 'a quick menu over the world in 3D: the eyes keep it, sharp and where it was, the menu alone '
     'before it (it was a flat blurred copy of the window on the virtual screen, 2026-12-26)',
     [PY, 'tools/vr/test_vr_quickmenu_world.py', '--mode', 'multiview', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('quickmenu-world-stereo', True, 'a quick menu over the world in 3D (Stereo): the eyes keep it, sharp and where it was, the menu alone '
     'before it (it was a flat blurred copy of the window on the virtual screen, 2026-12-26)',
     [PY, 'tools/vr/test_vr_quickmenu_world.py', '--mode', 'stereo', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('arrow-count', True, 'the arrows left by the bow hand: there with the bow out only, one less for a shot; and the '
     'headset\'s layers with the slots\' guide, the vignette, the HUD and it (the list had room for six, 2026-12-26)',
     [PY, 'tools/vr/test_vr_arrow_count.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('fire-ground', True, 'a fire lights the ground about it the same whichever way the head is tilted (Multiview): the '
     'lighting took each eye\'s view as centred, and every point 0.4 m off at 3 m (2026-12-26)',
     [PY, 'tools/vr/test_vr_fire_light.py', '--mode', 'multiview', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('fire-ground-stereo', True, 'a fire lights the ground about it the same whichever way the head is tilted (Stereo): the '
     'lighting took each eye\'s view as centred, and every point 0.4 m off at 3 m (2026-12-26)',
     [PY, 'tools/vr/test_vr_fire_light.py', '--mode', 'stereo', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('arm-steady', False, 'an arm hung by Link\'s side for a frame in a hundred, off its controller: his armor calculated '
     'on another thread while the arm was solved (2026-12-26)',
     [PY, 'tools/vr/test_vr_arm_steady.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('arm-rig', False, 'the arms follow the hands (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_arm_rig.py', '--save', '{save}', '--out', '{out}']),
    ('fixed-window', False, 'the fixed window of the picture on the screen (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_fixed_window.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('overlay', False, 'the overlay on the headset (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_overlay.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('perf-overlay', False, 'the performance overlay in the headset (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_perf_overlay.py', '--save', '{save}', '--out', '{out}']),
    ('runes', False, 'the runes from the hands (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_runes.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('shadows', False, 'the sun\'s shadows in both eyes (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_shadows.py', '--save', '{save}', '--out', '{out}']),
    ('sun-flare', False, 'the sun\'s flare in VR as flat (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_sun_flare.py', '--save', '{save}', '--out', '{out}']),
    ('swing-hits', False, 'a swing of the hand hits (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_swing_hits.py', '--save', '{save}', '--out', '{out}']),
    ('vignette', False, 'the vignette while turning and moving (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_vignette.py', '--save', '{save}', '--out', '{out}']),
    ('weapon-hits', False, 'the held weapon hits where it is (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_weapon_hits.py', '--save', '{save}', '--out', '{out}']),
    ('drop', False, 'the drop gesture pressed Y after Savage Wind 0.7.2 moved the drop to X: nothing was dropped (2026-12-10 to 26)',
     [PY, 'tools/vr/test_vr_drop.py', '--save', '{save}', '--out', '{out}']),
    ('frustum', False, 'each eye\'s off-centre frustum, sharp and the right way up (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_frustum.py', '--save', '{save}', '--out', '{out}']),
    ('head-turn', False, 'the body follows the head\'s turn (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_head_turn.py', '--save', '{save}', '--out', '{out}']),
    ('tp-climb', True, 'a far teleport asked for while Link climbs held the game at 25 fps for up to two minutes (2026-12-27)',
     [PY, 'tools/vr/test_vr_tp_climb.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('ladder', False, 'climbing a ladder (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_ladder.py', '--save', '{save}', '--out', '{out}']),
    ('markers', False, 'the markers in the eyes (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_markers.py', '--save', '{save}', '--out', '{out}']),
    ('options', False, 'the VR options change what they say (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_options.py', '--save', '{save}', '--out', '{out}']),
    ('roomscale', False, 'walking in the room walks Link (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_roomscale.py', '--save', '{save}', '--out', '{out}']),
    ('rune-aim', False, 'a rune aimed with the hand (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_rune_aim.py', '--save', '{save}', '--out', '{out}']),
    ('standing', False, 'the eyes\' height standing and seated (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_standing.py', '--save', '{save}', '--out', '{out}']),
    ('two-hands', False, 'a two-handed weapon held with both hands (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_two_hands.py', '--save', '{save}', '--out', '{out}']),
    ('window', False, 'the monitor\'s window shows one eye in Stereo, not both in turn (a test the suite did not have until 2026-12-26)',
     [PY, 'tools/vr/test_vr_window.py', '--save', '{save}', '--out', '{out}']),
    ('air-slices', False, 'the light shafts\' veil over the air stopped short of the left edge of Stereo\'s left eye, a band of '
     'bluer sky: it reaches every edge, both modes (2026-12-26)',
     [PY, 'tools/vr/test_vr_air_slices.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('world-still', False, 'the world moving or turning by itself inside the Divine Beasts, the land outside from the wrong place: '
     'the pictures turned back by the head\'s turn match, in the four and on the Plateau; the eye going round 22 cm as '
     'the head turned, and the quiver and the Slate left in the air (2026-12-26)',
     [PY, 'tools/vr/test_vr_world_still.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('supersample', True, 'Render scale over 100% in Multiview averaged over each pixel\'s area in both eyes, as flat and '
     'Stereo: it was one tap, and far detail flickered (2026-12-26)',
     [PY, 'tools/vr/test_vr_supersample.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('ladder-real', True, 'on a real ladder, forward climbs wherever the head looks: BetterVR\'s stick turn (on until '
     '2026-12-12) stopped the climb with the head 90 degrees aside (C34)', [PY, 'tools/vr/test_vr_ladder_real.py', '--exe',
                                                                           '{exe}', '--save', '{save}', '--out', '{out}']),
    ('roomscale-wall', True, 'roomscale: Link follows a step in the open; a step into a rock gives up and the view comes '
     'back over him, not inside the rock (K07/K09; no bug yet, 2026-12-14)', [PY, 'tools/vr/test_vr_roomscale_wall.py',
                                                                            '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('quickmenu-view', True, 'a quick menu picked with the right stick and closed with the stick still pushed: the game\'s '
     'camera turn kept from the view (C35; the turn came on closing, 2026-11-24)', [PY, 'tools/vr/test_vr_quickmenu_view.py',
                                                                                 '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('glide', True, 'the paraglider opened by the Quest layout\'s jump in the air (the right stick up), slow down, steered, '
     'the eye in Link\'s head (I06; no bug yet, 2026-12-14)', [PY, 'tools/vr/test_vr_glide.py', '--exe', '{exe}', '--save',
                                                              '{save}', '--out', '{out}']),
    ('mirror-off', True, 'Savage Wind 0.7.2\'s Mirrored world flipped each eye\'s picture in VR (the parallax swapped, '
     'the world inside out; found by this test on the merge, 2026-12-15): off in VR whatever the setting',
     [PY, 'tools/vr/test_vr_mirror_off.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('menu-text', True, 'menus\' and dialogues\' text on the virtual screen: the pause menu leaves the world, at least '
     '1280x720 and sharp (H09; no bug yet)', [PY, 'tools/vr/test_vr_text.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('bow-slowmo', True, 'drawing the bow in the air slows the game (R05; no bug yet)',
     [PY, 'tools/vr/test_vr_bow_slowmo.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('import-save', False, 'a Wii U (Cemu) save converted and played in the headset, its flags the original\'s (S10; no bug '
     'yet)', [PY, 'tools/vr/test_vr_import.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('foveated', False, 'Options > VR > Foveated rendering: the eyes\' edges shaded in 4x4 blocks, the middle at full rate, '
     'in Multiview and Stereo (O07, new 2026-12-12)', [PY, 'tools/vr/test_vr_foveated.py', '--exe', '{exe}', '--save',
                                                       '{save}', '--out', '{out}']),
    ('eyes-apart-multiview', False, 'Multiview\'s right eye drawn from the left eye\'s place with the eyes apart (a pass '
     'drawn for the left eye only: smoke, ground, a marker moved; 2026-11-25), which the eyes-0-m-apart checks cannot '
     'see; before Automatic picked Multiview (2026-12-12)', [PY, 'tools/vr/test_vr_eye_shift.py', '--exe', '{exe}',
                                                              '--save', '{save}', '--out', '{out}', '--mode', 'multiview']),
    ('hands-moving-multiview', False, 'moving hands between the eyes (Multiview)',
     [PY, 'tools/vr/test_vr_hands_moving.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--mode', 'multiview']),
    ('third-person-multiview', False, 'third person, the head\'s turn put on twice (Multiview)',
     [PY, 'tools/vr/test_vr_third_person.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--mode', 'multiview']),
    ('stamina-wheel', False, 'the stamina wheel in first person on Mipha\'s Grace and its count, under the hearts (a '
     'tester\'s screenshot, 2026-11-28)', [PY, 'tools/vr/test_vr_stamina.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
    ('depth-multiview', False, 'Multiview "the same as Mono" (2026-11-29: it had run Stereo; eyes-multiview, the eyes '
     '0 m apart, also passes with no depth): its eyes from two places, as far apart as Stereo\'s on a common field',
     [PY, 'tools/vr/test_vr_mono.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}', '--depth', 'multiview']),
    ('mono', False, 'Mono: the same bytes in both eyes, views from the head\'s centre, one update a frame',
     [PY, 'tools/vr/test_vr_mono.py', '--exe', '{exe}', '--save', '{save}', '--out', '{out}']),
]
# headset fps floors on the reference PC (the Performance preset on; measured 2026-11-26: 127-134 / 168 / 244)
FPS = {'stereo': 115, 'multiview': 150, 'mono': 210}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--save', help='the 100%% save (copied per run, never written)')
    ap.add_argument('--exe', default=os.path.join(TREE, 'build', 'native-vr', 'savagewind'))
    ap.add_argument('--deps', default='build/linux/x86_64/deps')
    ap.add_argument('--out', default=os.path.join(TREE, 'build', 'vr', 'regress'))
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--no-perf', action='store_true')
    a = ap.parse_args()
    if a.list:
        for cid, quick, why, _ in CASES:
            print('%-24s %-6s %s' % (cid, 'quick' if quick else 'full', why))
        return 0
    if not a.save:
        raise SystemExit('--save <the 100% save>')
    # (each run keeps every case's pictures and saves, a few GB a full run: 89 GB of old ones filled the disk,
    # 2026-12-15. The runs beside this one whose names start with "regress": the newest KEEP_RUNS kept, the rest removed)
    KEEP_RUNS = int(os.environ.get('SAVAGEWIND_REGRESS_KEEP', '3'))
    out_abs = os.path.abspath(a.out)
    parent = os.path.dirname(out_abs)
    if os.path.isdir(parent):
        runs = [os.path.join(parent, d) for d in os.listdir(parent)
                if d.startswith('regress') and os.path.isdir(os.path.join(parent, d)) and os.path.join(parent, d) != out_abs]
        runs.sort(key=os.path.getmtime, reverse=True)
        import shutil
        for old_run in runs[max(KEEP_RUNS - 1, 0):]:
            print('(an old run removed: %s)' % old_run, flush=True)
            shutil.rmtree(old_run, ignore_errors=True)
    exe = os.path.abspath(a.exe)
    B = os.path.relpath(os.path.dirname(exe), TREE)
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = os.path.join(TREE, a.deps, 'lib') + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
    env['SAVAGEWIND_TEST_EXE'] = os.path.abspath(a.exe)   # (the tests without --exe: test_vr_game.py EXE)
    # (no sound: with a headset connected the default output is WiVRn's, and the game waited on it at boot, 2026-11-28)
    env.setdefault('SDL_AUDIO_DRIVER', 'dummy')
    # (Savage Wind 0.7.2 runs code mods, exefs/subsdk*, from the mods folder: the suite checks BOTW VR, not a mod)
    env.setdefault('SAVAGEWIND_NO_CODE_MODS', '1')
    os.makedirs(a.out, exist_ok=True)
    # (another game or a headset session on this PC shares the GPU: the fps floors mean nothing then - a run made while
    # the game was being played measured half the speed, 2026-11-26)
    busy = subprocess.run(['pgrep', '-fa', 'savagewind|wivrn-server|vrserver|monado'], capture_output=True, text=True).stdout.strip()
    if busy and not a.no_perf:
        print('WARNING: something else uses the GPU (the fps floors will not hold; close it or pass --no-perf):\n  ' +
              busy.replace('\n', '\n  '), flush=True)
    # (a case that passed keeps its logs, not its captures, some GB a case: they filled the disk again, 2026-12-26, and
    # the case then running failed for it. SAVAGEWIND_REGRESS_CAPTURES=1: kept)
    keep_caps = os.environ.get('SAVAGEWIND_REGRESS_CAPTURES') == '1'
    results = []
    for cid, quick, why, cmd in CASES:
        if a.only and cid not in a.only:
            continue
        if a.quick and not quick and not a.only:
            continue
        sub = {'exe': exe, 'save': a.save, 'out': os.path.join(a.out, cid), 'outdir': a.out, 'B': B, 'deps': a.deps}
        for m, f in FPS.items():
            sub['fps_' + m] = '0' if a.no_perf else str(f)
        line = ' '.join("'%s'" % c.format(**sub) if c != '&&' else '&&' for c in cmd)
        t0 = time.monotonic()
        print('=== %s: %s' % (cid, why), flush=True)
        p = subprocess.run(line, shell=True, cwd=TREE, env=env, capture_output=True, text=True, timeout=1800)
        text = p.stdout + p.stderr
        open(os.path.join(a.out, cid + '.log'), 'w').write(text)
        if cid == 'version':
            ok = p.returncode == 0 and re.search(r'^BOTW VR (alpha|beta) \d{4}\.\d\d\.\d\d\.\d+ \(Savage Wind ', text, re.M)
        elif cid.startswith('unit-'):
            ok = p.returncode == 0 and re.search(r' 0 failed', text)
        else:
            ok = p.returncode == 0
        if ok and not keep_caps:
            for d, _, files in os.walk(sub['out']):
                if os.path.basename(d) == 'cap':
                    for f in files:
                        if f.endswith('.ppm'):
                            os.remove(os.path.join(d, f))
        fails = [l.strip() for l in text.splitlines() if 'FAIL' in l and not l.strip().startswith('FAIL ')][:4]
        results.append({'id': cid, 'ok': bool(ok), 'seconds': round(time.monotonic() - t0), 'why': why, 'fails': fails})
        print('    %s (%d s)%s' % ('PASS' if ok else 'FAIL', results[-1]['seconds'],
                                  ''.join('\n      ' + f for f in fails)), flush=True)
    json.dump(results, open(os.path.join(a.out, 'regress.json'), 'w'), indent=1)
    bad = [r for r in results if not r['ok']]
    print('\n%-24s %-5s %s' % ('case', '', 'guards against'))
    for r in results:
        print('%-24s %-5s %s' % (r['id'], 'ok' if r['ok'] else 'FAIL', r['why'][:90]))
    print('\n%d of %d passed' % (len(results) - len(bad), len(results)))
    return len(bad)


if __name__ == '__main__':
    sys.exit(main())
