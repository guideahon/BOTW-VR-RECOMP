# BOTW VR: development log

*En español (with every measurement in full): [DEVLOG.es.md](DEVLOG.es.md)*

What was done, how it was tested and what is left, newest first. Settings and tests: [../VR.md](../VR.md); reverse
engineering: [re-notes.md](re-notes.md); the state of every feature: [FEATURES.md](FEATURES.md).

## 2026-12-27 (Savage Wind 0.7.3)

- **A far teleport asked for while Link climbs held the game at 25 fps** (bookmarks and the benchmark use the same one). The wall
  took him back every update and the teleport sent him off again, a move of kilometres for the game's physics each time: 36 ms
  a frame, for up to two minutes. Now it pulls for up to 2 s and arrives (2 of 2, 4 km in 2.1 s; the route that showed it: 40 ms
  a frame before, 3 after); held anyway, it gives up and says so (that end has not come up in a run). Case `tp-climb`.
- **Hitches with the applet's stalls set apart**: walking 33 s and ten menus opened or closed, none over 25 ms of the game's own
  (one run). Right after far teleports there still are some, up to 343 ms by the
  castle in one run; straight there in another, 29 and 43 ms in 36 s. Their cause is not known yet (2026-12-27).
- **Hitches in play on the test PC: found outside the game.** A monitor applet ran `xrandr --query` every 3 s, which probes the
  monitors and holds NVIDIA's driver on both cards for 150 ms, twice: a small Vulkan program with no game open waits the same.
  `xrandr --current` gives the same answer in 3-8 ms. The hitches measured here before, menus included, have these in them; what
  is left without it is not measured yet. New: `SAVAGEWIND_VK_REC_SLOW=<ms>` logs each driver call of the recorder over that
  time (2026-12-27).
- **The body slots' guide shows what is there** (BetterVR 1.0.3's guide of the held items, our own): the discs at the shoulders are
  behind the head, never in view, so with a hand over a shoulder or the left hip the game's own picture of the weapon, the bow or the
  Slate comes up ahead, 26 degrees to that side, see-through once it is in Link's hand. The Slate, not the rune in use; the right hip
  (drop) has none. BetterVR also opens its guide with X, here the map. Read from the player's files, off the game's thread
  (`vr_slot_icons.c`). Game 1.9.0 only. Case `slot-pictures`. Not seen in a headset.
- **The game could close as the bow first came out** (2026.12.27.1 to .3): the log's line about the arrow count's image read past
  a table of names. It mostly wrote noise in the log; the same mistake in the new pictures ended the game in one run of two. The table
  has every name now, and the build stops if one is missing (2026-12-27).
- **Opening a menu, the map or the scope stopped the game for 0.3 s** on X11 (up to 1.7 s): with the monitor's window hidden, the
  default, those frames still went through it, and X11 kept the first one. They are drawn into an image of ours now
  (`frame_own`, device.c). 48 openings and closings: 9 presents held before, none now. New case `menu-hitch`; the 26 cases
  with menus and the window pass. NVIDIA on X11 only; not measured on Windows or a Steam Frame (2026-12-27).
- **The scope after a stall, once more**: a stall while it was turning made it look put away for a frame; the view was taken again
  from the scope half way (4.4 degrees off) and the turn so far never left the view. Time is counted in the game's frames and it is
  down only after 15 of them. Case `scope-stall`: ten stops, and the view after putting it away (2026-12-27).
- **Merged Savage Wind 0.7.3** (`test` to bcb17bc). Its ambient occlusion at half size and its light shafts run for each eye
  with that eye's own camera. Windows: a VR build never starts Savage Wind's left-over `SW Update.exe`.
- **The scope with the game stalled as it opens**: stopped 1.3 s at eight moments of its opening, it ends 0.0-0.4 degrees
  from where the player looks (the old code: 48 degrees off, once in the eight). New case `scope-stall`.
- **Speed** (3 rounds each, Multiview): 188.0 headset frames a second, 186.0 before; p95 of a pair 5.8 ms, 6.0 before.
- **The whole suite: 107 of 109.** `frustum`: a cloud over the place in one of its three runs (clear weather and one light asked
  for now; passed twice since). `cook`: A at the pot started nothing in four tries; **not explained**, 6 of 6 since on the same
  build. A push lost on the way to the materials' page was the guess, but one push less still cooks; the test goes to that
  page on every try now, and keeps its pictures. Unit tests: `test-two-button-rows` did not link (upstream's; mended).
- **Headsets with their panels turned apart (Pimax, Index; `FAKE_XR_CANT`), in Multiview, had the shadows elsewhere in the
  right eye**: one game frame's shadows are made with the left eye's way of looking. Both eyes look the head's way now, each
  with the field that covers its panel's (8-22% of difference in the light before, 0.0% now). And the head's heading was the
  left eye's, the panel's angle to one side: halfway between the two now. Cases `canted`, `canted-stereo`; the latter also
  shows that the far fog does not go by the head's turn (BetterVR 1.0.3 mended one that did). Other headsets: nothing changes.
- **Steady spectator view** (O27, Options > VR, off by default; BetterVR 1.0.3 has one): the monitor's picture follows the head
  with a lag of 0.3 s, a part 18% closer in moved against the head's shaking. A tremor of a degree is under 0.2; a tilt stays.
- Not seen in a headset. 0.7.3's lamp shadows are ray tracing, off in VR; Savage draw distance's fade in only shows with Options >
  VR > Performance off (it puts the shortest distance in the headset), and was read, not tried, in VR.

## 2026-12-27 (the runes' menu went back to the bombs by itself)

- **The runes' quick menu, opened with the left hand raised, went back to the first rune half a second later**: with the
  menu open Link is not drawn, so what he holds is not known, and the guard by the raised hand took that for a yes, with
  no shield out too. Its ZL takes the choice to the row's first. No guard by the hand in a quick menu now; the left
  trigger is as it was. New case `rune-stays` (the old code fails it).
- The whole suite on alpha 2026.12.27.1's first build, 106 cases: 105 passed; `camera-rune` failed for the above (it
  failed 2 of 4 runs). It also pushed the stick so long that the row went on two or three runes at a time: one now.
- **Two tests that failed by the weather or by Link's idle**, in the second whole run: `taa-stereo` and `taa-multiview`
  compared a run under a passing cloud with one in the sun (now both wait for the sun); `head-shadow-multiview` measured one
  picture of a shadow that moves 20 rows as Link breathes (now the middle one of three).
- The rest of that run's six failures: `mirror-off` asked for a picture as alike as before as well as not mirrored (a cloud
  again); `swing-element` asked for more burnt grass than a cut always leaves; `scope-look` met a real one: **the scope left
  short of where the player looks when the game stalls as it opens** (2.3 s, 4.5 degrees). Mended for the next release.
- **Alpha 2026.12.27.1 went out without its Windows zip**: an `#include` left inside `#ifdef __linux__` (Xarishark had seen it,
  pull request 4) and a variable called `far`, a macro of `windows.h`. 2026.12.27.2 is the same with the two mended. New case
  `windows-syntax`: every source read by a compiler for Windows, from Linux, in 3 seconds.
- **Windows: a `SW Update.exe` left in the folder by a Savage Wind the VR zip was unpacked over is never started** (no check,
  no update, no recovery): it would have put Savage Wind back. Found by sandymac's pull request 3; our own change. Checked in
  the objects a cross compiler makes (the VR build's no longer name it), not run on Windows.

## 2026-12-26 (elemental blades and magic rods do their magic when swung; the scope and the Camera rune open where you look and are aimed; render scale over 100% in Multiview; captures 15 times faster)

- **An arm hung by Link's side for a frame, off its controller, about one frame in a hundred**: the game
  calculates its models on several threads, and the sleeves and gloves calculated while the arm was being solved found it
  unsolved or half written. Link, what he wears and what he holds are calculated one at a time now
  (`SAVAGEWIND_VR_SKEL_LOCK=0`: as before). In 1218 frames in a row with the head and hands still: 11 such frames before, none
  now. New case `arm-steady`. Found through `mv-vectors`, whose far too long vectors were this arm's; that test also counted,
  with the head turning, what one eye alone drew, and does not any more. Not seen in a headset.
- **The title screen said "Savage Wind alpha"**: it says "BOTW VR alpha" and the release's date (sandymac's pull request 5, tried
  on a Steam Frame; here in the picture that goes to the headset, fake_xr).
- **Link from behind in the eyes for a frame, now and then, as the map opened**: the map came up in the middle of the frame, a
  camera of it was the game's own, and the thread that presents still had "in the world" as its answer. That frame is not
  shown; the headset keeps the one before (`SAVAGEWIND_VR_WORLD_HOLD=0`: as before). Rare: seen in one of three runs of
  `map-close-stereo`, and one such frame held back in 99 openings with the fix (none came in 99 without it).
- The whole suite, 105 cases: 101 passed. `map-close-stereo` led to the frame above; `bow-multishot` drew at fixed times, which
  fell in the game's stalls, and aims 45 degrees aside now, where the arc is in the eye's picture; `arm-rig` makes the wrist's
  turn again when Link shifts in the middle of it; `mv-vectors` was the arm above.
- **A band of bluer sky with a straight edge along the left 12% of the left eye, in Stereo**: the light shafts' veil is drawn
  on slices of air as wide as a view with its axis in the middle, and the eye's is off-centre. The slices follow the eye's
  field now. None was seen in Multiview. `SAVAGEWIND_VR_SLICE_FIX=0`: as before. Case `air-slices`. Not seen in a headset.
- **The virtual screen flashed for one frame now and then in the opening's scenes**: the game had set no camera for that frame.
  The headset keeps the previous picture for up to three in a row (`SAVAGEWIND_VR_WORLD_HOLD=0`: as before). With it, none in
  six recordings; without, in two of four. The case `events` looks at every frame now, not at samples.
- **The ground swam as the head turned, in first person**: the eye was kept 22 cm ahead of Link's head the way the player looks,
  so a turn of the head also carried it aside, 6 cm for 15 degrees, on top of the real movement the headset gives. Near things
  went up to a degree off. The eye stays now, and Link's drawn body is put behind it. Turned 15 degrees, the world goes 0.0
  degrees in the median (0.1 to 0.5 before). While climbing, swimming, riding or gliding, where his body is not turned, the
  eye goes round only past 60 degrees. `SAVAGEWIND_VR_EYE_STILL=0`: as before. Not seen in a headset.
- **The quiver and the Sheikah Slate did not turn with Link's body**: with the head turned they hung in the air.
- **Inside a Divine Beast the land outside was drawn from the wrong place, and the view could turn by itself** (trees floating
  in Vah Ruta's sky; 90 to 180 degrees round after a hitch of a quarter of a second). The game makes two more cameras there from
  ours, one in the land's own space and one 500 m behind; each was taken for Link's and given his view again, some 12000 times
  in a minute, against 1 to 3 now. They are left as the game makes them. `SAVAGEWIND_VR_OUTER_CAMERA=0`: as before. Not seen
  in a headset.
- BetterVR 1.0.3's "world moving with the head inside a Divine Beast" led to the three above. Case `world-still`: the four
  Beasts and the Plateau.
- The whole suite, 103 cases then, passed 101 of them: `events` failed for the flash above, and `depth-multiview` compared a
  run in the sun with one under clouds (both at noon in clear weather now).
- **The drop gesture dropped nothing since 2026-12-10** (release 2026.12.10.2 too): Savage Wind 0.7.2 moved the quick selector's
  drop from Y to X, with Y to sort, and the gesture went on pressing Y. It presses X now, and a build fails if the two part
  again. Found by a test that was in no suite: case `drop`.
- **A fire hardly lit the ground about it in Multiview, and what it lit changed as the head tilted**: upside down, the inside of
  the pot over it. The lighting makes each pixel's place from its depth and the view's centre, which the game's function for
  those constants (main+0x1238e6c) read from its own projection: 0, while the eyes' field is off-centre. Every point was 0.4 m
  off at 3 m in fake_xr. The two loads there now give the field's centre (sites `view_offset_ctx`, `view_offset_scene`: the
  game code is generated again). It replaces the 2026-11-27 fix, which mended the block as it was bound and in Stereo alone
  (`SAVAGEWIND_VR_RAY_FIX`, gone). `SAVAGEWIND_VR_LIGHT_OFFSET=0`: as before. Cases `fire-ground`, `fire-ground-stereo`. Not
  seen in a headset.
- **Flames stay upright in the world with the head tilted 45 degrees**: BetterVR 1.0.3's particle fix is not needed for fire.
  The far fog has not been checked.
- **Tests that had gone stale**: 21 VR tests were in no suite, and 11 of them failed.
  Ten were stale; `drop` had found a real fault. They are cases now.
- **The quick menus open over the world in 3D**, as BetterVR 1.0.3 (our own implementation). The game draws no scene while
  one is up, only a flat blurred copy of the window, shown until now on the virtual screen. The eyes keep their last
  pictures of the world, sharp, in depth and where they were as the head turns, and the menu alone floats before them where
  it opened. The world is a still: turned far, its edge shows. In Multiview and Stereo. `SAVAGEWIND_VR_QUICK_3D=0`: as
  before. Cases `quickmenu-world`, `quickmenu-world-stereo`. Not seen in a headset.
- **A frame of the window between bars, HUD and all, flashed in the eyes as a menu opened**: a frame of play drawn once the
  game had already left it had no eyes' picture, and took the window's. It is not shown now.
- **The arrows left, by the bow hand** (BetterVR 1.0.3's 3D counter, our own), in the kind's colour, red with none, while the
  bow is out in first person. Read from the inventory; the same number as the game's HUD. `SAVAGEWIND_VR_ARROW_COUNT=0`:
  none. Case `arrow-count`. Not seen in a headset.
- **The headset's list of layers had room for six**: the body slots' guide always on, with the vignette and the HUD, went
  past it, over other memory. Room for all of them now.
- Tests: three that asked for Multiview (`parry`, `scope-look`, `camera-rune`) ran in Mono, as the launcher's own default won;
  the mode asked for wins now. `scope-look` and `supersample` failed once each for the test's own reasons (one empty
  reading; measured with the light still coming up). `ladder-real` failed once and has not since; its cause is not known.
- **The Flameblade, Frostblade and Thunderblade only cut when swung by hand**: their element came out, and their charge
  was spent, in the attack button's attacks alone. The weapon's AI looks for an attack before its attack step, where a swing
  is armed, and the game clears it at the end of every frame. A swing is now shown to the AI there, once each, from a real
  slash on (6 rad/s): 1000 of the charge's 4000 a slash, as the game's attack, nothing for the way back to guard. New
  site `weapon_mode_reset` (the game code is generated again). `SAVAGEWIND_VR_SWING_ELEMENT=0`: as before. Case `swing-element`: the grass
  burnt, the charge of the blades against the game's attack. Not seen in a headset.
- **Magic rods cast when they are swung, and where you look.** Only the attack button cast, with Link's own attack played over
  the player's arm, and the spell left where Link faces: off to a side with the head turned. A slash now shows the rod's AI
  an attack at the end of the frame, as with the blades but in the mode it casts on, so the spell leaves with no attack of
  Link's; one a slash, 100 of the 400 of charge as the button's, none for the way back. The spell, from the button too, is
  turned to the view, up and down as well (new site `magic_aim`: the game code is generated again).
  `SAVAGEWIND_VR_SWING_ROD=0`: a swing only hits. Case `swing-rod` (Fire Rod and Meteor Rod, the head 40 degrees aside);
  the other four rods pass too, run once. Not seen in a headset.
- **A torch works by hand, now with a test** (`torch-fire`; the game did not change): its tip held in the fire under a
  stable's pot lights it, it stays lit through a teleport, and swung in tall grass it burns it (32 to 41 % of the grass
  ahead black, under 1 % before). `--off`, never near the fire, fails.
- **The bow test looked at the wrong draw** (`bow-multishot` and `mod-code` failed in the whole run: the arc missing). Its
  hands follow a script by the clock, one round every 40 s; one had gone by before the game was ready and left the bow out,
  so the next round's gesture put it away. The arc was drawn (1500 pixels in the round before). The test now takes a round
  with the bow out. The game did not change.
- **The right stick could not aim the scope or the Camera rune.** Pushed up it was the jump (X), which put the scope away;
  sideways it was snap turning's. While either is up on the virtual screen the stick is its aim, and neither a jump nor a
  step of turning comes after it until the stick has come back.
- **The guard by the raised hand never parried.** Shoving the shield ahead was looked at only with the left trigger held; with
  the hand raised (Options > VR) it did nothing. It parries now, once the hand has come to rest up there: raising it and
  lowering it, both fast, are no parry. The guard is held for 0.25 s from the shove, as an arm stretched out is past the raised
  hand's reach and A alone is no parry. New case `parry`. Not seen in a headset.
- **The Camera rune's zoom and its picture of oneself.** The zoom is the d-pad's, which no VR control gave there, and the
  right trigger's attack put the camera away; the picture of oneself is X, the right stick pushed up, taken by its aim
  above (never released). With the Camera up the right trigger now zooms in, the left one out, and Y turns the camera round; its
  prompts show those buttons. The inventory and the map open from the scope, and the inventory and the album (X, the
  game's own) from the Camera, as they did. Case `camera-rune`. Not seen in a headset.
- **The scope and the Camera rune open where you look**, as BetterVR 1.0.3 (our own implementation): they opened the way the
  game's camera points, which neither the head nor snap turning moves, up to 180 degrees off. Turned there through the
  game's own camera input in 0.1 s and held while the game raises the scope 7 degrees on opening; put away, the view is the
  way it was, and as far as the stick turned it. `SAVAGEWIND_VR_SCOPE_LOOK=0`: as before. Case `scope-look`: five ways of
  the head and the Camera rune, 0.0 degrees off. Not seen in a headset.
- **Render scale over 100% in Multiview** is averaged over each pixel's area in both eyes, as flat and Stereo: it was one
  bilinear tap, and far detail flickered. The finest detail's flicker over a fifth of a pixel: 8-10 to 6-7 grey levels at 125% and 150%;
  0.12 ms a frame more on this machine (159 to 156 fps at 150%). Live: `opt scene_area_down 0|1`. Case `supersample`.
- **Buying checked (I07)**: case `shop` buys fire arrows twice at Kakariko's counter with A: on the virtual screen, 20 rupees paid
  each time, the world back the same way. No fault found. The `rupees` command now reads the wallet when asked.
- fake_xr's captures read the picture from memory the CPU caches: a shot took 4.5 s, now 0.3.

## 2026-12-25 (Savage Wind b418bd1; a flurry rush by swinging; fog, occlusion, debanding and outlines in Multiview; five tests that failed by chance)

- **In Multiview, the default mode, the ground did not blend over what stands in it.** Planks and stones had hard edges on
  the grass, plant stems floated on the bare edge of the ground, and the shallow water was drawn differently.
  A draw that reads a target bound to its own pass (the depth it is tested against) got a one-layer view, the two-layer
  shader's slot refused it and an empty texture went in its place: depth 0. The same in both eyes, so none of the tests,
  which set eye against eye, saw it. Now those reads get both eyes' layers, and the copies made for GPUs without
  attachment feedback loops (older AMD, Intel) carry the right eye too: with `SAVAGEWIND_VK_FEEDBACK_COPY=1` the ground
  was black. `SAVAGEWIND_VR_MV_BOUND_READS=0`: as before. Case `modes-match`: Multiview against Mono at
  Kakariko: up to 2% of the planks' blocks and 8% of the bank's rim differ, at least 19% and 39% with the fault. Not seen in a headset.
- **Cooking checked (I07)**: case `cook` holds five apples from the inventory, walks to a stable's pot and presses A; it is
  seen in first person with the view still, to the dish's card and back. No fault found.
- The right eye's camera is made from the left one's in double, as one step (`vr_sync.c` `eye_step`): with the eyes in one
  place all 538 camera blocks of a frame are the same bytes. `SAVAGEWIND_VR_SYNC_FLOAT=1`: as before.
- **The bow put away over the left shoulder brings back the melee weapon it was taken out over (G15)**, as BetterVR 1.0.3.
  `SAVAGEWIND_VR_WEAPON_BACK=0`: off. Case `weapon-back`.
- **Merged Savage Wind `test` to b418bd1** (FSR 4, quick menus with the mouse, thin lines in TAA). Its light TAA now
  keeps the last 8 lumas of each pixel in one image: each eye has its own here (cases `taa-stereo`, `taa-multiview`).
- **Flurry rush by swinging (A11)**: a perfect dodge asks for the attack button, once to start the rush and for each blow,
  and a swing no longer presses it (A07), so the rush needed Y. While the dodge's slow motion lasts a swing presses it, and
  both hands feel the window open. The state is the game's own (vr_skel.c `vr_player_flurry`). `SAVAGEWIND_VR_FLURRY_SWING=0`:
  off. Case `flurry-swing`: a real Moblin locked on, the dodge's state written into the player (the enemy's blow cannot be
  timed by a script); the game starts its rush and the next swing is its next blow. With the option off it fails, as it should.
- **Volumetric fog, Finer ambient occlusion, Debanding and Outlines did nothing in Multiview (V20)**, the default: the menu
  took them and only colour and sharpening ran on the two-layer scene. Each eye now gets them with its own depth and camera.
  Screen filters stay on the monitor's window only.
- **How it was measured** (case `scene-post-multiview`): the world moves far more between two shots than these effects
  change it, so `SAVAGEWIND_VR_POST_EYES=1` gives them to the left eye alone and the right one, in the same place, is the
  same frame without them. Fog 0.23 levels, occlusion 3.7, debanding 0.4, off 0.000; with both eyes on, 0.000 apart.
  Left: with the eyes in one place this does not tell whose camera the right eye used; a headset's look.
- **Speed with them off** (`bench.py`, Multiview, interleaved): 186.3 headset fps against 186.7 before (medians of 7 runs each).
- **Closing a menu swung the view round for a frame or two** (both stereo modes, first person). For the first frames
  back the game hands over a blend of its own camera and ours (95% ours, then 99.8%); equal to neither, it was taken as
  the game's own and the head's turn, and the turns kept from the view (`c.turn`), were put on it again: 178 degrees in
  the case that showed it (`map-close-stereo`, one close in twelve, its eyes apart). With the player turned 50 degrees
  aside: 228 jumps in 30 closes; now 0 (`vr_camera.c` `blended_view`, the `vr` command's `blended_cameras`;
  `SAVAGEWIND_VR_BLENDED=0`: as before). The camera of Link's figure in the inventory, set once more as the menu
  closes, is no longer taken for the world's either. Cases `menu-heading-stereo` (0 of 10 closes) and
  `menu-heading-multiview` (1 jump in 8 closes without the fix, 0 with it). Not seen in a headset.
- **Magnesis: the wrist's spin no longer writes to an object that went away**: the thread that writes it looks at the body
  again before each write and stops 50 ms after the last frame that asked. Found by reading the code (BetterVR 1.0.3 fixed
  a like crash); no crash was seen here, and the object going away in the middle of a spin was not tried. `magnesis-spin`
  and `magnesis-spin-stuck` pass.
- **Tests that failed by chance**, fixed: a cloud's shadow between two shots (`colour-in-headset` takes the round again), a
  torch only one eye sees glowing over the edge (`fire-light-stereo` leaves the edges out; without V19's fix still 40% apart,
  limit 4), the closing menu's own frame (`eyes-stereo`), the enemy out of view (`flurry-swing`); the weather and the hour held (`colour-in-headset`, `body-walk`), rounds tried again
  when the weapon was put away or no arrow flew (`attack-no-anim`, `gyro-aim`), `mod-code` runs its mod inside the suite.

## 2026-12-18 (Multiview's object motion vectors for TAA; B14 at 90 Hz; a frame of the game's camera after the map; Pico and Cosmos controllers; a gyroscope swinging the view; mods' code patches in VR; a talk on the screen from its start)

- **Multiview had no motion vectors of its own objects**: with Options > VR > Performance off (TAA in the headset),
  people, animals and Link's body got the camera's motion alone, so whatever moved smeared. Two faults: its passes
  left the motion target out, and the vectors' history (`mvec.c`) never found the frame before - a multiview frame is
  two presents and the previous one was looked for one present back, where nothing is drawn (0% of the draws matched;
  now 99.4%, 11-13% of them drawn with motion).
- **Now**: each multiview pass draws a two-layer motion target (one layer per eye); the motion programs keep the
  draw's own multiview key. The history holds the game's constants, the left eye's camera, so the right eye's previous
  position is the left one's carried to the right eye's clip space: `P_R V_R V_L^-1 P_L^-1` (`vr_sync_eye_clip`), kept
  in the history slot's first bytes (`mvec_set_eye_clip`) and applied in the motion vertex shader when
  `gl_ViewIndex == 1`.
- **New cases `mv-vectors` and `mv-vectors-one-eye`** (`tools/vr/test_vr_mv_vectors.py`): Multiview with Performance
  off at Kakariko at noon (people walking), looking down at Link's body, and Hateno, three frames each; both layers read
  back. Now: object vectors on 8-35% of each eye's picture, the eyes' amounts within 0.4% and their vectors 0.0003-0.0014
  (NDC) apart; with the eyes in one place (`--ipd 0`) the same in both (at most 0.00025). The build without the
  history fix: 0.000% in every frame (fails).
- **Tool**: `SAVAGEWIND_VR_MV_VECTORS=<file>` (VR builds): when the file appears, the next frame's two-layer motion
  target is read after its scene passes into `<file>.txt` (amount written per eye, mean length, how far apart).
  `SAVAGEWIND_VR_MV_DIFF` is no use for this: its readbacks after every pass leave that frame's draws unmatched, so its
  vectors are all zero.
- **Speed** (`bench.py --ab 3`, Multiview at Kakariko): Performance on (the default, SMAA, no vectors) 216.0 against
  218.2 headset fps before (noise: the paired runs 0.2-2.2 apart); Performance off 180.4 against 192.2 (-6%: the
  vectors' cost, as Stereo pays it).
- **The mixed 64x64 passes are not a fault**: the one cube reflection target borrows the per-eye scene depth as its
  scratch depth; nothing is drawn per eye there.
- **B14 at a headset's rate**: `test_vr_body_run.py` with `FAKE_XR_HZ=90` passes with the claymore save and with the
  100% save's own gear (0 unturned frames); new case `body-run-gear-90`.
- Also run: `test_vr_taa.py --mode multiview` (passes), unit tests 61/61, the flat build.
- **Closing the map: a frame of the game's own camera in one eye** (Stereo; both eyes in Multiview). The full suite's
  `eyes-stereo` failed at `after_minus_0` (88% apart: the left eye Link from behind, the right in first person), one
  run in two. The game sets its camera three times a frame; in the first frame after the map, the map was still up for
  the first two (left as the game's: third person) and gone by the third (ours), so the frame counted as play and went
  to the left eye. 5 of 7 closes had such a frame; the test only saw the ones its capture fell on. Now
  `vr_world_view` goes from the virtual screen back to the world only between frames: a frame begun on the screen
  stays there (`SAVAGEWIND_VR_WORLD_LATCH=0`: as before). Such a frame, if one is ever sent, is logged ("a frame with
  the game's camera in it went to the eyes"), and `test_vr_menu_flicker.py` counts them. New case `map-close-stereo`
  (six map closes): with the latch off 6 such frames and 2 seen apart (fails); with it 0.
- **Two test faults the suite showed**: `mv-layers` read fake_xr's ack file mid-write (its bytes zeros on the HDD's
  filesystem): fake_xr now writes it aside and renames it over, and the tests skip an unreadable one. `ride-swim`: the
  wild horse, mounted at Dueling Peaks, ran into the river while Link calmed it: Link swam off it (flags 410), or it
  stood in deep water and neither walked nor galloped (0.02 m, 0.21 m). The horse part now goes once more when any of
  it fails, and each run's output is kept in `build/vr/play_horse.out.txt`.
- **Pico and Vive Cosmos controllers had no bindings on a runtime that knows them**: their profiles need
  `XR_BD_controller_interaction` and `XR_HTC_vive_cosmos_controller_interaction`, which the game never enabled; a
  runtime refuses a profile whose extension is off. The game now enables them when the runtime offers them
  (`SAVAGEWIND_VR_CONTROLLER_EXTS=0`: not, as before). fake_xr now checks every suggested binding against the spec's
  paths for nine profiles and refuses an extension's profile without it (`FAKE_XR_CONTROLLER_EXTS=0`: not offered).
  New case `controllers` (`tools/vr/test_vr_controllers.py`): offered, all nine taken; not offered, the three left out
  and the rest taken. With the game's side off it fails (three refused). Their buttons are still not driven (C29: P).
- **The frame the latch holds is not shown either**: on the virtual screen it was the game's own camera for a frame
  between the map and play (`eyes-mono`'s `after_minus_0`, the suite after the latch: the capture fell on it). The
  headset now keeps the previous picture for it (`SAVAGEWIND_VR_WORLD_HOLD=0`: shown, to compare).
- **A controller's gyroscope swung the view while aiming**: with a gamepad, a DSU server or a handheld's own sensors
  giving motion, the game's motion aiming turned its aiming camera, and VR builds the view from that camera: drawing
  the bow, the world swung 13-30 degrees back and forth with the gyroscope (new `tools/vr/fake_dsu.py`, a DSU server
  swinging 120 deg/s every 2 s). In VR the gyroscope no longer aims (`motion.c` `source`: the virtual controller, still,
  unless at a shrine apparatus, whose tilt is not the view); `SAVAGEWIND_VR_GYRO_AIM=1`: as before. New case `gyro-aim`
  (`test_vr_gyro_aim.py`): the view moves 0.0 degrees while drawing; with the old behaviour 19.4 (fails).
- **Checked, nothing to fix**: (1) "Link's heading drifts between `goto`s" (`test_vr_climb.py`): in the open he
  walks exactly where the head points, 8 `goto`s each in Multiview and Stereo (180.0 +- 0.1 deg); the drift was his
  walks toward the rock face ending in a climb (flags 0x90) that the next `goto` did not end, the climbing camera
  turning by itself. (2) The menus' right stick debounce only touches a gamepad's stick: the VR controllers are
  applied after it. (3) Setup precompiles only the flat variants, so its "skip the pipeline a driver died in" never
  meets VR's; from a fresh cache made by Setup (49 s) Multiview built 1660 pipelines in play against Mono's 1015 with
  the same freezes (while loading). (4) The aarch64 VR release installs its own qemu.
- **A talk showed the eyes' picture until its dialogue box drew**: VR takes a talk to the virtual screen as it starts
  (before the box's first draw: switching once it draws lost the text and choices, 2026-11-24), but only for event
  names starting `Npc_`; Kakariko's painter's is `NPC_artist_009`, which went to the screen late, on "a dialogue".
  Now either case (`SAVAGEWIND_VR_NPC_CASE=0`: as before). New case `talk` (`test_vr_talk.py`, I07): Link walked up
  to the painter with the thumbstick, the controller's A: the talk's first VR line is the virtual screen, only quad
  layers (1374x772) while it lasts, A through it (4 presses) and the world back; the old rule fails it. The suite
  also gets `events` (`test_vr_events.py`, which was not in it): each events mode and one held at 30 fps as Master
  Kohga's entrance is, on the screen at 30 frames a second (E05). Noted, not a bug yet: the travellers on the road
  (`Npc_TripMaster_00`, `Npc_Road_002`) walk, so starting their talk is a matter of luck, and one did not end in 60
  presses of A (likely a question asked again; to look at in the headset).
- **Mods in VR (STATUS section 3)**: a mod's code patches (SWMM+ turns a `.pchtxt` / `.ips` into
  `savagewind-code/<mod>/patches.txt`) make the functions they change translated again at start, and VR's changes to
  the game are hook sites inside the game's functions: new case `mod-code` (`test_vr_mod_code.py`) deploys a mod that
  rewrites one instruction of the function an arrow is shot in and runs the bow test with it: the function runs from
  the mod's library and the arrow still flies along the hand (-53 deg, the head at 0). A change on the hook site
  itself is left out (Savage Wind's stays, as on the console's patches it replaces); without the sites in the
  rebuilt function (`SAVAGEWIND_CODEMODS_NO_SITES=1`, development) the arrow flies where the head looks and the case
  fails. File mods: a mod that replaces the language's `Bootup` pack keeps the game's loading tips (logged), the
  rest of VR draws on top of the game's files. SWMM+'s own case (`swmm`) passes; the issue forms already send
  mod-only problems to SWMM+.

## 2026-12-17 (Multiview's eyes apart after teleports: the sun's shadow copy per eye, stale camera constants)

- **The 2026-12-15 entry was wrong**: xlate_lean's form 4 (NO_TINT) did not part the eyes; the fault came one boot in
  six (every bisect step's "pass" was luck). VR builds use every form again (xlate_lean 127).
- **The cause**: the sun's 448x448 three-layer shadow copy (R16) is sometimes marked as the camera's and made per eye.
  Upstream's `shadow_twin_layer` then refreshed its depth twin by the game's layer numbers (layer L is 2L + eye in a
  per-eye image), so the twin kept old cascades: the light shafts, the far land and the sky differed between the eyes
  (shafts 4-153% apart). The twin's mask is now spread over both eyes' layers, and `cascade_clear_all` leaves per-eye
  images alone. `SAVAGEWIND_VR_MV_FORCE=448x448` makes the copy per eye every boot, so the fault is no longer luck.
- **The light shafts used the left eye's camera in both eyes**: their constants (projection, then the inverse view)
  were kept per address in `sync_cam_buf`'s cache after `UpdateUniformBuffer` had changed them, and `vr_sync_patch_any`
  only looked records up by the view. The cache entry is now checked against newer updates; records are also found by
  the inverse view, and a projection in the four rows before it becomes the right eye's.
- **Speed**: the light shafts' fix and set_reuse's (below) first cost multiview 8% (220.9 to 203.4 headset fps, `bench.py --ab 3`): every update
  remade a set holding the eyes' blocks, and every block found written again was searched again under the frames' lock.
  The set now follows multiview's table's ranges, and the search keeps its copy of the records until a new one is
  made: 220.3 against 222.4 before (noise).
- **opt set_reuse**: a descriptor set holding the eyes' own constant copies was kept after an update had changed them
  (their copies never told the memo which updates touch them); now any update remakes it.
- **New case `mv-layers`** (`tools/vr/test_vr_mv_layers.py`): Multiview with the eyes 0 m apart and the same field,
  the shadow copy forced per eye, two laps of Kakariko (noon, a rainy night) and Hyrule Castle; the shafts' images, the
  camera blocks, the blurs and the eyes' pictures compared. The build before: 18 failures; now: passes (shafts at most
  0.27% apart, 95 of 95 camera blocks the eye's own, the pictures 0.00-0.07 of 255 apart).
- **Tools**: `SAVAGEWIND_VR_MV_DIFF=<file>` (VR builds): when the file appears, the next frame's passes are compared eye
  against eye, target by target (and draw by draw for targets `SAVAGEWIND_VR_MV_DIFF_W` wide: constants, textures,
  shaders) into `<file>.txt`. fake_xr `FAKE_XR_FOV_SYM=1`: both eyes the same symmetric field. validate.py `--only`,
  `--no-menus`. `swing-hits` counts the sensor's steps (`swing_sensor_steps`): polled every 0.2 s it missed the cut one
  run in four.
- Kakariko's cliff at y 90 (a patch bottom left apart between the eyes) was taken for the game's shadow noise.
  It was not (2026-12-25: the terrain's blended layer missing in Multiview).

## 2026-12-15, night (the merge's full suite: Multiview's eyes parted by a translation form; the horse test)

- **Multiview's eyes apart since the merge**: `eyes-multiview` (the eyes 0 m apart) found 0.9-4.7% of the picture
  differing between the eyes in eight runs, a soft patch over the far land and the sky, against 0.00% on the build
  before. Bisected with upstream's switches (`SAVAGEWIND_OPT_OFF`): all off, 0.4%; the culprit `xlate_lean`, its form 4
  (MAXWELL_LEAN_NO_TINT: the per-draw tint code left out of the fragment shaders); forms 8, 32 and 1 + 64 left out each
  still failed (readback_keep off alone passed once, by chance). VR builds now default xlate_lean to 123 (every other form
  kept): 0.32% and 0.98% in two runs. Why the tint's absence parts the eyes is not found yet (`SAVAGEWIND_OPT_ON=
  xlate_lean=127` brings it back to look).
- **ride-swim**: each run mounts another wild horse on other ground: the same stick walked one 4.5 m in 3 s and another
  27.7 m, and Link on foot walked the same on both builds (15.6 against 15.7 m): the thresholds were 10 m and 10 m, now
  2 m walking and 3 m spurred (a horse left standing, 0.01 m, still fails), and the brake is held 1.5 s (0.8 left one
  at 1.9 m/s).
- **Old runs pruned**: the disk filled up (89 GB of old test folders); regress.py keeps the newest three runs beside its
  `--out` (`SAVAGEWIND_REGRESS_KEEP`).

## 2026-12-15, evening (Savage Wind's test to 5ea9bbe merged; every unit test target passes)

- **Merge**: 12 more commits of `upstream/test` (to 5ea9bbe: crashes on AMD, Intel and fast travel, shader
  precompiling without stutter, the Steam Deck's render thread, dispatcher and game code generator, code patches
  .pchtxt/.ips, settings search, Equip Set), 9 conflicts (docs/vr/UPSTREAMS.md). The game code regenerated; at -j32
  clang crashed on three generated files (memory), -j12 built them. The VR page's rows are in the new settings search
  on the start screen (in game they are the game's own Options > VR).
- **The quick suite on it**: 36 of 39; `eyes-stereo` (the first picture after the - menu, once) and
  `fire-light-stereo` (known) passed again; `magnesis-spin` had picked a big iron slab, which does not turn under
  the spin (its weight or a constraint; the spin gave it up as meant): the test now tries once more from a step aside
  when that happens.
- **Every `test-*` target passes (61; 18 failed before, the same on main)**: the tests linking SDL3 take it from
  DEPS (`TEST_SDL`: they assumed a system SDL3; run them with LD_LIBRARY_PATH=$DEPS/lib, an rpath breaks on a path with
  a space); stubs of BOTW VR's own for what the tests do not link (`rt_mirror` in eight, `control_settings_live`, the
  live settings watcher's clock); `test-two-button-rows` finds imgui; `gen_collectibles.py` reads the main field's
  Static units from Pack/TitleBG.pack as the runtime does (an extracted RomFS has them only there: it found 7 Koroks
  of 900); `test-sw-update` says it is Windows only elsewhere. `test-cli` (it builds the whole game first): its script
  against the built binary, 0 failures.

## 2026-12-15, later still (Magnesis: the wrist turns the held object, U08)

- **U08 done**: with something held by Magnesis, the main hand's grip held turns it as the hand turns (BetterVR's
  GetMagnesisHeldBodySpin: an angular velocity toward the rotation at the grip times the hand's turn since, 15 per
  radian behind, at most 20 rad/s); let go, it stays as it was left while Magnesis holds it (left to the game it went
  back to the nearest quarter turn from the grab). `SAVAGEWIND_VR_MAGNESIS_SPIN=0`: off. `vr` gives
  magnesis_body_yaw and magnesis_spin_rate.
- **How** (docs/vr/re-notes.md): the held body from the action (+0x250, +0x48, +0x190: ksys's RigidBody, checked by
  its hkpRigidBody's user data), its rotation from the hkpRigidBody's motion, the angular velocity into the RigidBody's
  motion accessor (+0x140) by a thread of its own every 100 us while it spins or holds: written once a frame from the
  game's thread it was always written over before Havok took it. The thread stops the moment Magnesis lets go or the
  body no longer checks out.
- **Tools**: `mem find hkt:` (Havok transforms near a point) and `mem find near:` (floats in a row).
- **Test** `tools/vr/test_vr_magnesis_spin.py` (suite `magnesis-spin`): the iron box grabbed, the hand turned 60
  degrees with the grip held: the box turns 60.0; the grip let go and the hand back: it stays (0.0). 30 and 45 alike.
  `--no-spin` is the negative control (fails: 0.0).
- **The sand seal (P15, partly)**: the move flags' 1 << 17 (BetterVR's IS_RIDING_SAND_SEAL) is read as `seal`: on a
  seal the grip away from the slots no longer grabs (A would make Link jump; BetterVR counts the seal as riding there),
  and none of the horse's controls apply. `test_vr_gestures` (188 checks; without the change 2 fail). The view on a
  seal follows Link's head as everywhere. Not seen in the game: sand seals are placed by the game's automatic
  placement, never at one place a test can go to.
- **Objects that do not turn** (a door, a sliding block: BetterVR skips them by a Magnesis manager flag not found
  here): the spin gives up on an object that comes no nearer a turn of over 20 degrees asked of it for 0.6 s, until the
  next grab (suite `magnesis-spin-stuck`: `SAVAGEWIND_VR_SPIN_DRY=1` asks for the turn and writes nothing).
- **Left**: the headset.

## 2026-12-15, later (B08 fixed: the head's shadow kept through the materials' view options)

- **Found** (one boot, the head's bytes written by hand with `mem write` and shot between, in the field at noon):
  the unit's +0x58 table holds each material's options for two views, 12 bytes each; byte 0 is 0x09 and **bit 0 of
  view 0 puts the material in the camera's passes**. Cleared for the face, head, eyeballs, eyelashes and the hair's
  materials, the head is drawn in neither eye (Stereo's and Multiview's) and the sun's pass still has it: the shadow
  keeps its head. Bit 3, or view 1's byte, changed nothing; the shape switches (+0x30, +0x33) are no longer touched
  (`SAVAGEWIND_VR_HEAD_SWITCHES` 1|2|3 brings them back to compare, 0 hides nothing).
- **`vr head shown` left the head hidden**: with the materials' way not in use, what it had cleared went back only
  when hiding. Now it goes back whenever that way is not in use, so the live switch works (and a test can compare in
  one boot). A unit freed and made again at the same address is started afresh (its +0x58 compared).
- **Belt pouches** no longer hidden with the hair (an `_Extra_` armor model carries both; `Mt_Pouch*` skipped).
- **Test** `test_vr_head_shadow.py` rewritten to one boot: materials, shown, squeezed and materials again through
  `vr head`, each shot waiting for the sun (up to four tries; a cloud stayed once even with `weather clear`). Under the
  eye it counts the hair's colours (hidden 0.00%, drawn 11-21%, +0x30's outline 1.0%: Link's idle moves the head between
  shots, so place-by-place comparisons failed); the shadow's top within 40 rows of the shown shot's (squeezed: over 50
  lower). Suite cases `head-shadow` and `head-shadow-multiview`; `--switches 0` and `--switches 3` are the negative
  controls (they fail).

## 2026-12-15 (Savage Wind's test branch to 3bdeeaa merged; B08's shadow had no head)

- **Merge**: Savage Wind `upstream/test` to 3bdeeaa (0.7.2: dialogue and hard-disk stutter fixes, Mirrored world, code
  mods, `rt_game_dir`, the `cache_gate` pipeline gate, achievement notices with no overlay, a longer Savage draw
  distance), 24 files in conflict, resolved on `merge-sw-3bdeeaa`. VR's post images keep 38-50 and the mirror's moved to
  51-57; frame generation's image 5 is VR's, 6/7 the mirror's. Builds VR and flat (`vr_sync_mode` guarded by SW_VR).
- **Mirrored world off in VR**: `rt_mirror()` is false in VR whatever the setting (each eye flipped swaps the parallax
  and fights the head's pose and the hands); the row is left out of Options in the headset. Test
  `tools/vr/test_vr_mirror_off.py` (suite `mirror-off`): each eye before and after `set mirrored_world 1` correlates
  with itself, not with itself flipped. Code mods (`exefs/subsdk*`) load in VR with a note in the log; the suite runs
  with `SAVAGEWIND_NO_CODE_MODS=1`.
- **The suite on the merge**: 45 of 47. `depth-multiview` passed on a second run (its Stereo reference 24% then 7.8%,
  known). `head-shadow` failed twice and, looked at, had been passing by chance: **B08's shadow had no head**, on main
  too. The shape's switches at +0x30 and +0x33 were taken for the two views'; one at a time, +0x33 alone leaves a
  headless shadow and +0x30 alone keeps the head in the shadow but leaves the head's outline under the eye in the
  tunic's colours (a depth pass of the camera's goes with +0x33). Both stay zeroed (nothing under the eye) and B08 is
  partly done in FEATURES; `SAVAGEWIND_VR_HEAD_SWITCHES 1|2|3` picks them to compare, `SAVAGEWIND_VR_TRACE_HEAD` logs
  the shapes hidden (Link's pouches are among them, from an `_Extra_` model: to look at).
- **head-shadow rewritten**: the weather held clear (a cloud over the sun in one boot left no shadow), the shadow's
  top measured on the blurred picture (shown 125-144, squeezed 207-270, the shadow's switch kept 154-161: `--switches 1`
  is that measure's positive control), the head not drawn under the eye as before; the shadow's head is printed, a
  check only with `--want-shadow`. The outline +0x30 alone leaves under the eye was seen in the pictures: across boots
  Link's idle and the light change more than it does, so no measure caught it reliably. The live `vr head` switch changes nothing on screen (to look at).
- **Left**: B08's shadow (done later the same day, above); Windows and Steam Frame builds of the merge; a headset test.

## 2026-12-14 (three more AI checks: roomscale at a rock, the quick menu's view, the paraglider)

- **Roomscale against a rock (K07)**: `tools/vr/test_vr_roomscale_wall.py` (written 2026-12-12, run now): a 50 cm step
  in the open moves Link 0.53 m; a 60 cm step into the rock ahead of the Great Plateau's start moves him 0 m, roomscale
  gives up ("Link could not reach the head") and the eye comes back to 0.18 m from his head. Roomscale off (negative
  control): 3 of 4 checks fail. In the suite (`roomscale-wall`). The tests' boot now retries a reply the game cut off
  (it raised and left the game running: `test_vr_game.launch` does not give it a process group, so `stop_game` now
  kills the process alone when the group kill fails).
- **A quick menu keeps the view (C35)**: `vr` gives `view_yaw` (the heading the view is drawn with).
  `tools/vr/test_vr_quickmenu_view.py` opens the weapons' menu (the grip over the right shoulder), picks with the right
  stick and lets go of the grip with the stick still pushed, as a player picks: the game turns its camera 178 degrees
  and the view keeps 0. With `SAVAGEWIND_VR_KEEP_VIEW=0` the view ends 27 degrees off (negative control; letting go of
  the stick first did not show the bug, so that order is the test's). The same push with no menu turns the view 112
  degrees (positive control). In the suite (`quickmenu-view`).
- **The paraglider (I06)**: `tools/vr/test_vr_glide.py` at Zora's Domain, 40 m up: the Quest layout's jump (the right
  stick up) opens it (flags 1 << 15), 3.1 m/s down, the left stick steers him 15 m in 2 s, the eye 0.28 m from his head.
  No jump: he lands and the test fails. `play_water.py` pressed B (the cancel), which is why its glider did not always
  open. In the suite (`glide`).

## 2026-12-12 (the translating thread +5%; Multiview the default; the eyes' depth in Multiview; foveated rendering; photo mode)

- **Ladders on a real ladder (C34)**: the map's placement (Map/MainField/*_Dynamic.smubin, read with the save
  converter's BYML reader) has ladders: the riverside Bokoblin bases' stand in water (Link swims there), the Gerudo
  Highlands' are on land. `tools/vr/test_vr_ladder_real.py` puts Link 1.5 m from one (-1583.6, 143.1, 2381.7), turns
  the head to it and walks him on with the thumbstick, then turns the head 0 / 90 / -90 / 180 degrees and pushes
  forward. Without BetterVR's stick turn he climbs 3.5 m in 2 s every time: here the game reads the stick against Link
  on a ladder. With the turn (on until now) he did not climb at all looking 90 degrees aside. The turn is off by default
  (`SAVAGEWIND_VR_LADDER=1`: on); the test is in the suite (`ladder-real`). (`look` does not steer the walk in first
  person: the view keeps the game camera's fast turns out; the head does.)

- **Multiview +18% (166.9 -> 196.5 headset fps)**: profiled, multiview's translating thread spent ~12% copying and
  zero-filling the per-eye constant block (cb3): the right eye's 64 camera rows came after the whole declared block
  (4032 rows for a dynamically indexed one) and the gap was zeroed every time - 1.3 GB a second against 75 MB of the
  game's bytes. Now the right eye's rows come first and the game's bytes after (translate.c cbuf_ref, exec.c
  cbuf_info), built in the transient memory directly, the range ending with the game's bytes (a read past them gives
  0 by robust buffer access, as the single-eye path's). The camera-row search skips rows that are not unit length.
  Eye-match, eye-shift, eyes-multiview, hands, third person, depth: unchanged. Writing the old layout in place (no
  second copy) alone gained nothing: the zero-fill was the cost. The patch's own searches (4-5% each) are memory
  reads, not comparisons: a cheaper test changed nothing and was left out.

- **The translating thread, profiled on Linux** (`perf record` on the game in Stereo, fake_xr): the thread busy ~97%,
  the limit. ~5% of it went to asking, for nearly every draw, whether the headset shows play (`vr_world_view`: the
  game's screens, event and pause walked each time, plus a clock read), through the sun flare's skip (asked before the
  shader hashes it checks), the eyes' field in the constants, `vr_sync_mode` for every command of a list and the sync
  census call. Now: the answer kept for 32 asks within a presented frame per thread, the hashes first, the mode once a
  list, the census only with its variable. **Stereo 116.7 -> 122.5 headset fps** (4 interleaved rounds, Great Plateau,
  the Performance preset). What is left is flat: the command loop (~10%), `draw_` (~15%), descriptor sets, constant
  buffers; the recorder's 60 us spin is upstream's tuning.
- **Multiview is Automatic's choice** (165.9 headset fps against Stereo's 122.5): it was held back since a headset
  report (2026-11-25: smoke, ground, a marker in one eye) that the eye-match checks, with the eyes 0 m apart, could not
  see again. `tools/vr/test_vr_eye_shift.py` (suite `eyes-apart-multiview`) looks with the eyes apart: in one boot the
  head is captured at A, then moved right by the IPD (B: its left eye where A's right eye was), then back at A (C).
  A's right eye against B's left eye, less A's right against C's right (what moved over the same seconds: water,
  leaves), shows anything an eye drew from the other's place. Kakariko, four yaws, the picture's upper 60% (Link's
  hands below follow the head with a lag of their own): Multiview 1.8, -0.6, 0.2, -0.7% beyond time; Stereo alike. The
  IPD alone changes 12-29% of the picture, so the test can see such a pass. Multiview is no longer behind Experimental
  features; the Rendering text in the 14 languages says so.
- **The eyes' depth in Multiview (V15)**: `SAVAGEWIND_VR_DEPTH=1` made Automatic fall back to Stereo. Multiview's depth
  is per eye (two layers); its candidates were left out (`cam_best` takes one-layer images) and the right eye, the
  frame's second present, came after the candidates were let go. Now the presented eye's layer goes to its depth
  swapchain, the right one from the pair's kept depth. fake_xr saves each view's composition depth at a `shot`
  (`<tag>_depth.pgm`, 16-bit) and logs it; `tools/vr/test_vr_depth.py` (suite `depth-per-eye`): in Multiview and
  Stereo both eyes get depth with the world in it (82%), the right eye's is not the left one's and is the left one's
  seen from the right (on the fields' common grid: Multiview 15 steps, Stereo 12). Still off by default (Virtual
  Desktop lost the GPU with it).
- **Foveated rendering (O07)**: Options > VR > Foveated rendering (`vr_foveated`, `SAVAGEWIND_VR_FOVEATED=low|medium|high`,
  off by default, a restart, 14 languages). VK_KHR_fragment_shading_rate's attachment inside the game's own passes:
  the eyes' full-size scene passes (a colour target of the scene's group at the frame's largest scene size) get a map
  of 16x16 texels, 1x1 around where each eye's axis falls in its picture (Stereo: 0.62 / 0.38 across in fake_xr;
  Multiview's union field: 0.50), 2x2 and 4x4 further out (High: 12 / 23 / 64%). A layer an eye; Multiview binds
  both. Every graphics pipeline gets the rate state and flag only with it on, so the precompiled pipelines are
  compiled again then. RTX 3090: at 1440-line eyes nothing changes (the CPU is the limit); at 2160 the GPU's busy
  share 85.5% -> 79% (Low), 76.5% (Medium, High); at 3600 (GPU-bound) 13.7 -> 16.0 headset fps. `test_vr_foveated.py`
  (suite `foveated`): the picture's edge in 4x4 blocks (the gradient at the block boundaries 15x, Stereo far more),
  the middle the same as off, in Multiview and Stereo. Options > VR > Experimental features (nothing behind it now)
  is no longer shown.
- **Photo mode in the headset (S11)**: the free camera's view went to the eyes as it was - no head tracking, both
  eyes the same picture, first person still on. Now the head is put on it as on the game's camera in third person
  (first person off while it is on). Control `freecam on|off|toggle`; `tools/vr/test_vr_photo.py` (suite
  `photo-mode`): the head turned 60 deg changes 92% of the picture, the eyes differ, first person back after.
- **B07**: `tools/vr/test_vr_improvised.py` (suite `improvised-weapons`): a Torch (Weapon_Sword_043) and a Tree Branch
  (044) equipped by `save_equip.py`, taken out by the shoulder grip and swung by hand: in the right hand, their attack
  sensor on during the cut only.
- **The suite on the new default**: 29 of 36 at first. The failures were the tests: `throw`, `ride-swim` and
  `fire-light-stereo` fail now and then on the build from before today too (a wild horse's pace; Lurelin's torches at
  4.1-4.4% against a 4% limit), `depth-multiview` passed on a second run (its Stereo reference moved 8-24% between
  runs), `eyes-apart-multiview`'s margins were wrong (time's own differences below zero; the IPD floor) and are fixed.
  `head-shadow` compares three boots and the grass sways between them by more than a head's shadow: it passes and
  fails alike on the same build; `vr head shown|materials|squeeze` switches the head's hiding live so it can be
  compared in one boot (to do: a measure that sees the head's shadow there).

## 2026-12-11 (third-person camera through walls, P14; a translating-thread try)

- **Camera through walls** (Options > VR, `vr_camera_through_walls`, `SAVAGEWIND_VR_CAMERA_THROUGH_WALLS=1`; off by
  default, 14 languages): the game pulls its camera in along the line to Link's head when something is behind him; the
  camera keeps its free distance (the longest unpulled one of the last 2 s, kept while it stays pulled in) along the
  same line. Not BetterVR's (it skips the collision in first person only, for speed). The rock ahead of the Great
  Plateau's start, the head turned away: the game's 6.0-6.7 m became 1.86-2.07 m; with the option 6.8 m
  (`tools/vr/test_vr_through_walls.py`, case `through-walls`; `SAVAGEWIND_VR_TRACE_WALLS=1` logs it).
- **Found:** the VR options' environment variables read "1" as off for any toggle not listed (they assume on by
  default): Spectator view's and this one's are listed now.
- **The translating thread:** profiled in Stereo (`bench/profile.py`): the profiler's own zones look big only while it
  records. Skipping the cycle counter in zones when not recording measured nothing (118.6 against 119.8 headset fps,
  3 runs each): not kept.
- **Magnesis (U08):** `play_magnesis.py` now picks Magnesis every time (the runes' row from its start, one push moves
  two slots), grabs with A (the Quest layout) and follows the dropped sword by its object; the grab itself did not take
  yet (the sword lay in tall grass): the next step before the wrist's spin.

## 2026-12-11 (Link's head keeps its shadow in first person, B08)

- **Found on the Switch** (the control's `mem` commands, fake_xr): the object `vr_skel_calc` gets for Link is the game's
  model unit (a vtable; the FMDL at +0xe0); its draw shapes, one per material, are at +0x20 (count at +0x10), each with
  its material wrapper at +0x28 (FMAT at +0x10, the name at FMAT+0x10). Link's: Belt_A, Belt_C, Earring, Eyeball_L,
  Eyeball_R, Eyelashes, Face, Head, Lower_Skin, Underwear, Upper_Skin. The unit's +0x58 holds the materials' view options
  (11 x 2 views, 12 bytes each, bit 0 the main pass, as BetterVR's Wii U layout), but clearing them changed nothing on
  its own; a shape's bytes at +0x30 and +0x33 are its two views' draw switches: zeroed, the shape is not drawn and Link's
  shadow still has it (the shadow goes another way).
- **Now:** in first person the face, head (hair), eyeballs and eyelashes are switched out (a head armor: every shape),
  instead of squeezing the head's bones, which took the shadow too; third person puts them back
  (`head_by_materials`; `SAVAGEWIND_VR_HEAD_SHADOW=0`: the bones squeezed). `vr` head_shapes_hidden counts them.
- **Test** `tools/vr/test_vr_head_shadow.py` (case `head-shadow`): looking down at noon, the picture under the eye like
  the squeezed run (5.4 against 29.7 with the head shown) and more shadow ahead than squeezed (20.4% against 17.3%).
  Third person, climbing, walking, attacks and moving hands still pass.

## 2026-12-11 (spectator view; sun shadows once a pair and Multiview looked into)

- **Spectator view (O08):** Options > VR > Spectator view (`vr_spectator`, `SAVAGEWIND_VR_SPECTATOR`; off by default):
  the window is shown and updated in play (as `SAVAGEWIND_VR_MIRROR=1`) and `window_eye` blits the presented eye's
  HUD-less picture (the headset's), its middle 16:9 into a 16:9 box as wide as the window, black above and below. In
  the 14 menu languages. `tools/vr/test_vr_spectator.py` (case `spectator`): ~120 frames a second drawn so, none once
  turned off, the boxes 16:9 (eye 1374x1440 -> 1374x772 in the 1374x1363 window). The window's own picture can't be
  captured in play (the `shot` command saves the game's picture); the risk that made the mirror opt-in (a present the
  system holds froze the headset, X11) stays, so the option says to turn it off if the headset stutters.
- **Sun shadows once a pair (O13), looked into, not done:** a pair's constant buffers dumped (`SAVAGEWIND_VR_CBUF_DIFF`,
  `[cbuf-full]` now with the target's size): the shadow passes (896x896) read the cascade block at slot k=3, 256 bytes,
  one per cascade; between the eyes its translation moves by ~0.3 in clip space (cascade 0: -142.11 against -142.42 at a
  0.185 scale, ~1.7 world units), which is why the right eye's shadows moved with the left eye's maps. The lighting
  passes do not hold those rows as they are (no exact match in the right frame's other blocks: they are combined with
  the camera), so substituting the blocks is not enough: the fix is the game's cascade fit using the pair's left camera
  in the right frame (reverse engineering), for ~4% fps.
- **Multiview against Stereo with the eyes apart:** a test that captured both modes at the same places with real eye
  separation could not compare them: the game camera's heading differs between boots (and Multiview's field is
  symmetric), left against left already 46-87% apart. Kept out of the suite; it needs the heading set by command first.

## 2026-12-11 (ray tracing and frame generation measured in VR; SWMM+ tested)

- **Ray tracing in Stereo** (`SAVAGEWIND_RT=1`, `bench/validate.py`, seven places, eyes 0 m apart): the eyes match
  (worst capture 3.5%, as Stereo's own 3.0%), but **40 headset fps against 123**: it stays off in the headset (S17).
- **Frame generation** (`SAVAGEWIND_VR_FG=1 SAVAGEWIND_FG=fsr3`): 176 "headset fps" against 123, the eyes match in
  `validate.py` and `test_vr_stereo_sync.py` - but each generated frame ends an OpenXR frame with the last real frame's
  eye pictures (`vk_frame_end` -> `vr_frame_record` -> `vk_vr_images`): the headset never gets an interpolated picture,
  only repeats, and the runtime reprojects by itself. It stays off (S05). A real one would need FSR 3 per eye with each
  eye's own history, and pays only below the headset's rate.
- **SWMM+** (`tools/vr/test_vr_swmm.py`, in the suite as `swmm`): Configuration's SWMM+ question writes SWMM+'s
  settings.yml naming the BOTW VR executable and starts it; SWMM+'s Launch (`SWMM_LAUNCHED=1`) goes straight into the
  game with "Open this screen first" on, with the headset getting the world (483 world frames in 2 s). 7 of 7 (S18).
- **Found on the way:** `tools/venv` had gone into git as a symlink in the 0.7.2 merge (`git add -A tools`), which made
  `main`'s own venv a link to itself when `main` moved; taken out of git, `.gitignore` covers a link too, venv made
  again. `main`'s game code library was also still the pre-merge one (`make gen` again).

## 2026-12-10 (alpha 2026.12.10.2 released)

- **Released** [alpha 2026.12.10.2](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.10.2): the
  first on Savage Wind 0.7.1 / 0.7.2, and the first with signed AppImages (`<AppImage>.sig`; the x86_64 one checked
  with the built-in key: `openssl` "Verified OK"). Windows zip, x86_64 and Steam Frame aarch64 AppImages.
- **Before it:** regression suite 27 of 27 (every mode) on the merged build; CI's Tests failed on `i18n_check`: Turkish,
  a language upstream added, had none of BOTW VR's 180 strings, and the update button's new line had no translation:
  both added, Tests green.
- **Its notes:** the first start sets the game up again (new generator) and the shaders are made again; on 28.4 or
  earlier do not press UPDATE (#2); from this release on UPDATE installs the next BOTW VR release by itself.

## 2026-12-10 (Savage Wind 0.7.1 and 0.7.2 merged into main)

- **Merged:** `main` into `merge-beta1` (2026.12.10.1 and after), then `upstream/test` (89 commits: 0.7.1 and 0.7.2's
  batches 1-5), then `merge-beta1` into `main`. 24 + 37 files with conflicts; how each was resolved is in
  [UPSTREAMS.md](UPSTREAMS.md). VR keeps its own version, updater and key; Savage Wind's nightly channel is not shown in
  VR builds; the VR page moved to id 40, VR's post images past GTAO's.
- **Found on the way, likely the frozen animals (2026-11-24):** VR hid the sun's flare by zeroing every occlusion
  query; Savage Wind 0.7.1 found (#1361) that a sun counted as unseen keeps enemies from chasing. Now only the sun's,
  reported as 1, as upstream. To confirm in the headset.
- **Tests:** regression suite 27 of 27, every mode (`video-settings` failed first: Savage Wind 0.7.1's Savage preset
  is at 100% render scale, not 150%; the test now reads the preset's own); VR unit tests pass; updater 27 of 27. A first
  run crashed at start (`the game code has no address for byml_get_string`): the game code library was the one made
  before the merge (`make` relinked it); `make gen` and a rebuild fixed it - a player's start screen rebuilds it.
- **Left:** a release (Windows and Steam Frame are built by CI only), a route in the Quest 3.

## 2026-12-10 (Video settings in the headset: an automated check)

- **`tools/vr/test_vr_video.py`** (Stereo, fake_xr, each setting changed live through `set`): Render scale 150 draws
  the scene at 1.5 times the eye's image (V09), Snapdragon GSR at 75% draws it smaller and brings it up with
  `sgsr1` with both eyes as far apart in brightness as without it (V17), and the Potato and Savage presets take (render
  scale, upscaler, anti-aliasing) with the scene at half and 1.5 times (S02). Both eyes captured and lit at each step,
  ~250 world frames a second. In the regression suite as `video-settings` (27 cases).
- **What the test needed:** `vr` now says `scene_per_mille` (the 3D scene's size against the final image's: render
  scale divided by the upscaler's mode); `set graphics_preset <name>` applies a preset as the Options page does.
- **Found while writing it:** with an upscaler on, Render scale multiplies the upscaler's own mode (GSR at 75% with
  Quality: 50%); with it off, Render scale only changes the 3D scene (the HUD stays sharp). The pictures' "sharpness"
  is no measure of Render scale: supersampling lowers it (less aliasing), Potato's sharpening raises it.
- **Shots helper** `tools/vr/vr_shots.py` (both eyes by fake_xr's `shot`, each line acked and each file read only once
  complete): the colour and video tests use it; it waits for the whole picture, a file read half-written failed a run.

## 2026-12-10 (the in-app Update installs signed BOTW VR releases)

- **BOTW VR's own signing key** (ECDSA P-256, made with openssl): the public half in `runtime/vr/botwvr_update_key.h`,
  the private one outside the repository (the maintainer's machine; it goes in as the `BOTWVR_UPDATE_KEY` secret).
  VR builds carry only this key, not Savage Wind's: a Savage Wind release can never pass (issue #2, twice over).
- **`vr-release.yml`** signs each AppImage with the secret (`tools/sign_update.py`, `<AppImage>.sig` uploaded with it)
  and stops if the secret is not the built-in key; without the secret it warns and the release goes out unsigned.
- **The AppImage:** a release with its `.sig` is downloaded, checked (size, GitHub's sha256, the signature), started
  once (`--update-health`) and put in place of the running AppImage, as Savage Wind does; one without a `.sig` (every
  release up to 2026.12.10.1) still opens its page (`update_opens_page`). The download address must be BOTW VR's.
- **Tests:** `make test-update-appimage` 27 of 27 (new: `vr_signed_release_installed`,
  `vr_signed_with_another_key_refused`); `make test-update-core` passes; the VR binary has BOTW VR's key and not Savage
  Wind's.
- **Left:** the secret (the maintainer adds it), then a release signed and an update from it in a real AppImage.
  Windows: SW Update is not in the VR zip.

## 2026-12-10 (Colour vision in the headset; BOTW VR's issue forms)

- **Colour vision never reached the headset (S07):** Accessibility > Colour vision is applied when the picture is
  presented to the window (`vk_present_draw`, present_cvd.frag), but the eyes take the game's picture before that (the
  HUD-less copy and the HUD apart, `vr_hud_prepare`): a colour-blind player got nothing in VR. Now the same matrix is
  put on each eye's picture and on the HUD's (`vr_colour_vision`, vr_cvd.frag; the HUD's alpha kept; linear or sRGB
  as the picture's format says), into images of their own (post images 46-48). Off (the default): nothing runs.
- **New test** `tools/vr/test_vr_colour.py` (Stereo, both eyes by fake_xr's `shot`, each shot waited for): Saturation
  -100 makes both eyes grey (colourfulness 0.0 against 78), back to 0 restores it, tritanopia moves both eyes' colours
  by 51 and 61 (the world alone: 3.4 and 3.7). Without the fix: 3.5 and 2.6, FAIL (the negative control). In the
  regression suite as `colour-in-headset` (26 cases). `colour_vision` and `colour_vision_strength` can now be set live
  through the control `set` (they were not in its table).
- **Issue forms of BOTW VR's own** (`.github/ISSUE_TEMPLATE`): the bug report asks for the BOTW VR version, the build
  (Windows, x86_64, Steam Frame), the headset and runtime, Options > VR > Rendering, first or third person, the
  feature's ID, mods; flat bugs go to Savage Wind. The feature request points at FEATURES and STATUS first.
- **Looked at and moved up a size:** O08 (spectator view) needs the window presented in play, off since presents held
  by the system froze the headset; H10 (markers at depth) needs the markers out of the HUD's flat layer.
- **Left:** the update installed in place needs a BOTW VR signing key (a CI secret): the user's call.

## 2026-12-10 (alpha 2026.12.10.1 released)

- **Released** [alpha 2026.12.10.1](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.10.1): `BOTWVR_RELEASE` bumped (149ef08), tag
  `vr-2026.12.10.1`, `vr-release.yml` run twice (x86_64 + Windows, aarch64): Windows zip, x86_64 and Steam Frame
  aarch64 AppImages (with `.zsync`). Notes: the issue #2 warning for 28.4 and earlier, what's new, what to test.
  [Issue #2](https://github.com/guideahon/BOTW-VR-RECOMP/issues/2) closed.
- **Regression suite:** 22 of 25 at first; `pair-anchor-stereo` and `body-walk-stereo` lost captures and `eyes-stereo`
  ran at 41 fps (min 115) while another program shared the GPU (an LLM server). Run again with the GPU free: 3 of 3,
  so 25 of 25. Harness weakness seen: the tests' `send()` waits 5 s for the ack and goes on anyway, so a slow game
  gets its shot request overwritten.
- **Updater against the real feed** (the 28 real releases, served locally: GitHub's unauthenticated limit was spent):
  28.4 installed says up to date; 26.2 offers 28.4 with the right file and page and refuses to install; 12.10.1 says
  up to date.

## 2026-12-10 (the in-app Update no longer installs Savage Wind over BOTW VR, issue #2)

- **Why it happened:** the AppImage asked Savage Wind's releases (`REPO` in update_appimage.c) and compared them with
  BOTW VR's version, `alpha-2026.11.28.4`, which is not a Savage Wind version: one that can't be read counts as older
  than any, so every Savage Wind release looked newer, and signed with Savage Wind's key (which the build carries) it
  passed the security check and replaced the VR AppImage. Windows VR builds ship no SW Update: never affected.
- **Now (SW_VR builds):** the AppImage asks `guideahon/BOTW-VR-RECOMP` only, takes only `vr-*` tags, compares BOTW
  VR's own release (`uc_vr_release_cmp`: `vr-2026.11.28.4` = `alpha-2026.11.28.4`, a missing `.N` is 0) and needs its
  platform's file (`-x86_64.AppImage`, `-aarch64.AppImage`); UPDATE opens that release's page (`xdg-open`,
  `update_open_page`) and `appimage_install` refuses: BOTW VR's releases are not signed, so nothing is installed by
  itself. `savagewind update` says "BOTW VR <release> is out" with the page. Flat builds unchanged.
- **Tests:** `make test-update-core` (BOTW VR's versions and picking; Savage Wind's releases passed over, with the old
  picker as the negative control); `make test-update-appimage` with a VR build of the tool, 25 of 25 (new:
  `vr_savage_wind_not_offered`, the plain build offering it as the negative control; `vr_own_release_shown_not_installed`).
  That suite had not linked since 476b6ee (2026-11-11: `plat_exe_path`, `APPDIR`); fixed in the test. The real binary
  compiled with VR names only BOTW VR's feed; the live check against GitHub was rate limited at the time.
- **Left:** builds up to 28.4 still have it (the next release's notes must say so); an in-place install needs a
  signing key of BOTW VR's own (STATUS, left to implement).

## 2026-12-10 (the docs brought up to date; what is left)

- **The feature table** has the work of 2026-11-26 to 11-30 as rows: B12 (moving hands in stereo), B13 (the body
  posed once a pair), B14 (gear while running), V19 (torch light in both eyes), P16 (third person turned once), C36
  (A on a wall), R08 (multi-shot bows), H13 (VR loading tips), O25 (own version), O26 (the AppImage without a Vulkan
  driver); H11 (the stamina wheel), G13 (no mouth disc) and A07 (attack animation off) updated. 203 rows.
- **STATUS** rewritten: where the code is (28.4 released, `main` ahead, `merge-beta1` apart), what was done, and two
  lists, **left to fix** and **left to implement** (by size). **CHECKLIST**: what to test in the next build.
- **Found while checking:** the in-app Update still downloads Savage Wind's releases (`REPO` in update_appimage.c and
  windows_update.c, [issue #2](https://github.com/guideahon/BOTW-VR-RECOMP/issues/2)): first on the list to fix; the
  checklist tells testers not to use it.

## 2026-11-29 (Savage Wind 0.7.0-beta.1 merged)

- **Savage Wind Beta 1 merged** (branch `merge-beta1`, on top of the day's uncommitted work saved as
  `wip-sessions-2026-11-29`): the performance work (PGO retrained, `-O2` game code, faster constant buffer copies),
  mods and SWMM+, achievements, the new Configuration and F1 menu, DLSS frame generation, ray tracing, and the fixes.
  36 files had conflicts; what was resolved how, and what is on or off in VR, is in [UPSTREAMS.md](UPSTREAMS.md).
- **Off in the headset:** frame generation, ray tracing and its presets, F5's 30 fps cap; the game's Options keep their
  own screen (the VR page). A "Mods in VR" note on the Mods page.
- **Tests:** x86_64 build and game code generated again (Beta 1's generator); 40 of the 49 unit test groups pass, and
  the 9 that don't fail the same way before the merge (they need other libraries or files here); `test_bind_capture`
  was fixed for Beta 1's console key (below Esc; upstream's own test still said F12). Launch flags table regenerated.
  The runtime compiles for aarch64 (C sources, zig cross compiler; the C++ UI needs a sysroot). Regression suite:
  see below. Found on the way: a completed save's achievement rewards (about 17 chests in front of Link) came every
  test run, because each copies its save afresh, and took multiview from 167 to 122 headset fps
  (`SAVAGEWIND_NO_ACH_REWARDS=1` now in the test harnesses: 166 fps with achievements on). A player gets them once per
  save.
- **`body-walk-stereo` was a flaky test, not a regression:** 6 alternating runs each, main failed it too (one capture
  at 12.7 %, limit 12). The eyes differ in the tall grass in front of Link, which bends around him half a step apart;
  his body matches. Now the walking captures' median is held to 12 % and a single capture to 18 % (Link posed in each
  eye, the bug it guards: every capture 19-34 %, median 22 %, still caught), Link must have walked, and the hour is
  held at noon (two runs in 14 walked into the evening's shade and passed measuring nothing): 8 runs of 8 pass.
  `stamina-wheel` took the last picture's box only: a sprint ending on a sunlit slope added its grass to the green
  (a suite failed); now the median box of the pictures that found the wheel. Full suite after both: 25 of 25. Ray tracing's rows say it is off in VR instead of "your graphics card doesn't
  support it", and the F1 menu's VRAM estimate counts the two eyes.
- **Left:** a play test in the Quest 3; the Windows and Steam Frame builds (CI only).

## 2026-11-29 (gear flickering while running, the mouth's disc, VR loading tips)

- **Running, "the weapons or Link's body appear and disappear":** his body is turned to where the head looks, and each
  model on him (armor, the weapons on his back) gets the same turn when its root is within 0.25 m of one of his bones
  (vr_skel.c `body_turn_other`). A weapon's root is 0.1-0.33 m from his nearest bone (the shield 0.26, the bow 0.33 with
  a claymore on his back), and now and then it is placed from his bones a frame behind (the armor's root 4.6 cm off his
  at fake_xr's ~200 fps: a frame's run, up to 0.2 m at a headset's rate). Against the one line the shield and the bow
  went in and out of the turn frame to frame, jumping between his body's way and the game's. Now the distance is to a
  bone where he is, was a frame ago or will be a frame on; a model is on him within 0.25 m as before, or within 0.4 m
  after 15 frames in a row that near (his own gear always is; an enemy's weapon swung at him is not, and turned about
  him it would jump), and once on him it stays while within 0.6 m
  (`SAVAGEWIND_VR_BODY_OTHER_GATE=0`: the old line; the `vr` command's `body_other_left`). Ruled out on the way: the
  Stereo pair (the left frame's pose in both eyes held, sprinting too), the game's culling (what it culled was never
  in the eye's view), the actors' job-push skip. `tools/vr/test_vr_body_run.py` (a diagonal sprint and run, with
  `Weapon_Lsword_037` and `Weapon_Shield_022` equipped by `save_equip.py`, which now equips any weapon or shield):
  856-1221 frames sprinting and 1223-1289 running left unturned with the old line (two runs), 0 now; suite case `body-run-gear`. With the 100% save's own sword
  and shield the old line held at fake_xr's frame rate: what the tester saw needs the headset's.
- **The light-blue circle at the mouth** (the body slots' guide, shown when a hand comes near a slot) is gone; the
  whistle (both hands at the mouth and both triggers, or both grips) is not. `tools/vr/test_vr_slot_guide.py`: no guide
  disc reaches fake_xr at the mouth (before: 535 quads), the whistle's d-pad down still comes, the shoulder's disc
  still shows (the `vr` command's `slot_guide_mask`); suite case `no-mouth-disc`.
- **VR loading tips:** in VR the game's loading tips (Tips/*.msbt but the game-over ones, in the text language's
  Pack/Bootup_<language>.pack) are BOTW VR's: 16 tips of the headset's controls and gestures (the Controls guide's),
  in turn in place of the game's 165, in the game's text language (13 languages, `runtime/ui/vr_tips.mm`; fs.c
  `vr_tips_patch` rebuilds the message archive at boot, 70 ms, and grows its ResourceSizeTable entry).
  `SAVAGEWIND_VR_TIPS=0`: the game's. `tools/vr/test_vr_tips.py` reads the patched pack back and takes the first
  load's screen (Spanish, Japanese, Thai and German looked at); suite case `vr-loading-tips`.

## 2026-11-28 (the stamina wheel covered by the champions' icons)

- **The stamina wheel in first person** went to BetterVR's place (layout -482, +170), under the hearts; a save past the
  Divine Beasts has the champions' abilities column there, and the wheel sat on Mipha's Grace and its "x1" (a tester's
  screenshot, in Mono; every mode has it). It now goes at -400, right of the column. New suite case: `stamina-wheel`
  (`tools/vr/test_vr_stamina.py`: Link sprints and the wheel must be upper left and right of the icons; at -482 it
  fails). `regress.py` runs the game without sound (`SDL_AUDIO_DRIVER=dummy`): with the headset connected the default
  output is WiVRn's and the game waited on it at boot.

## 2026-11-28 (the AppImage catalog's test)

- **"Could not find a single window on screen":** the AppImage catalog's test machine has no Vulkan driver, so the app
  stops at its window and shows its error box - but SDL's X11 box, in the runner's UTF-8 locale, names its window in
  "UTF-8" text, which the catalog's xdotool (2016) cannot read: it counted no window. Reproduced on a GitHub runner
  (`.github/workflows/catalog-test.yml`: `WM_NAME(UTF-8)`) and in a container like it; an all-ASCII error box is now
  shown in the C locale (its name in plain text) and says that no Vulkan driver was found. `tools/linux/test_catalog_window.sh`:
  26.2's AppImage fails, the new one shows its window in 1 s.
- **28.1, still "not a single window":** its xdotool now found the box, but the catalog then counts only the windows
  `xwininfo -tree` lists with a class, and SDL's X11 message box sets no WM_CLASS. With no window of ours yet, a plain
  one (a window surface: no Vulkan, no GPU) now sits under the box, with SDL's class. Both catalog tests count that
  way too: 28.1 fails them (as on the catalog), 28.2 passes; with Vulkan (lavapipe) the start screen opens as before.
- **28.2, "the screenshot shows an error message":** the catalog also reads its screenshot, and ours was the error
  box. The x86_64 AppImage now carries Mesa's software Vulkan (lavapipe, Ubuntu 22.04's, with LLVM and the libraries
  it needs: usr/lib/lavapipe, +46 MB); with no Vulkan driver the app starts again on it once (device.c
  `software_vulkan_retry`: the window or the instance can't be made, or no driver lists a GPU), and the start screen
  opens with a notice across the top that the game itself needs a driver (`SAVAGEWIND_NO_SOFTWARE_VULKAN=1`: the error
  box as before). The catalog's runner: the start screen in 1 s on llvmpipe; this PC's RTX 3090 still picked as
  before. Credited in docs/third-party.md, each package's license in usr/lib/lavapipe/licenses/.
- **Update information (28.4):** the AppImages carry AppImageUpdate's (`gh-releases-zsync`, `latest-all`: the newest
  release, pre-releases included, as every one so far) and each release has the `.zsync` next to its AppImage, so
  AppImageUpdate and the like download only what changed. The app's own updater is unchanged.
- **CI's i18n check** failed since 26.2: the logs' product line (`rt_product`) read as three menu texts; marked
  `i18n-skip`.
- **Names:** the release files are `BOTW-VR-Recomp-<version>-...` without "Linux" (`-x86_64.AppImage`,
  `-SteamFrame-aarch64.AppImage`, `-Windows.zip`), and the AppImage's desktop file says BOTW VR Recomp: the project's
  name, as the repository and the README, which the catalog compares.

## 2026-11-27 (a multi-shot bow's other arrows; attacking with "four arms")

- **A Lynel bow's other arrows went where the head looked** (the main one along the bow): they have a shoot step of
  their own, main+0x92ce7c (the same FirstSpeed / TargetPos / IsShootByPlayer as the main one's, their spread in the
  target). A new patch site after its direction (`arrow_aim_side`, main+0x92cfbc) gives each the main arrow's turn (the
  game's aim to the hands'), so the 3-degree spread stays about the bow. Savage Lynel Bow (Weapon_Bow_032), hands at
  -54 deg, head at 0: before, -0.4 to -4 deg; now all five -49 to -53. `tools/vr/save_equip.py` makes a save with it
  equipped; `test_vr_bow.py --others 2` checks every arrow; regression case `bow-multishot`.
- **Attacking, "as if Link had four arms":** a swing also pressed the game's attack, whose animation moved Link's body and
  shoulders under the arms that follow the controllers. Options > VR > Swings play Link's attack is now off by default,
  as BetterVR (the swing hits through the weapon's sensor; a new settings key, `vr_swing_anim`, so a saved value is not
  read inverted). The sleeves and gloves were measured on the arms through the attacks (1088 checks, 0 off: not the
  cause). `test_vr_attack_arms.py` (`--swing-attack 1`: the negative control); regression case `attack-no-anim`.

- **Walking, "the whole body flickers" (Stereo):** each eye is a game frame half a step apart and both are drawn from the
  left frame's place, but the right frame animated Link again: his torso, belt and legs were somewhere else in each eye
  while the arms (the controllers, kept once a pair) matched. The left frame now keeps the bones of Link and of the models
  on him (armor, weapons) and the right frame of the same pair draws those (vr_skel.c `pair_pose`;
  `SAVAGEWIND_VR_PAIR_POSE=0` off; the `vr` command's `pair_poses_kept`). `test_vr_body_walk.py` (eyes 0 m apart, looking
  down, walking): the lower picture differing 19-34% -> 2-9% (the grass and the light; 1.6% standing); regression case
  `body-walk-stereo`.
- **A torch's light on one side in one eye and on the other in the other (Stereo):** not a flicker - each eye kept its
  own light picture after picture (left vs left 0.5%, left vs right 4.7%, standing at Kakariko at night), and with
  symmetric fields (`SAVAGEWIND_VR_ASYMMETRIC=0`) both eyes were one picture (0.03%). The local lights (vertex shader
  72cb759a00, one draw a light) make each pixel's view ray from the field in cb3 +0xd0 (tan x, -tan y, centre x, centre
  y); the game leaves the centre 0, and each eye's field is off-centre, so the light was put on the wrong place of the
  screen, one way in each eye. exec.c `cbuf_info` gives that block (told by content) the eye's centre, minus its
  tangents (the sign measured against the symmetric picture). Kakariko at night 2.2-7.6% -> 0.5-1.2% between the eyes,
  Lurelin 0.6-33% -> 0.4-2.3% (the rest at the picture's edges, by a torch's flame). `SAVAGEWIND_VR_RAY_FIX=0`: as the
  game has it; the `vr` command's `rays_fixed`; regression case `fire-light-stereo`. Also not the game's random
  generator (the right frame given the left's numbers, sead::Random::getU32 main+0xeb6e7c: tried, no change, removed).
- **"With Performance on the climbing test's tree is not there": nothing was missing, the test missed.** Pictures there
  (fake_xr, four sides, Performance on and off, and with the terrain's distant trees pushed out) show the same tree and
  rocks, and what Link grips there is a rock face, not the tree. Ten walks with the same head yaw in one run: 2 of 10
  climbs both with Performance on and off, at the same place; his heading drifts tens of degrees from one `goto` to the
  next (even with the camera's yaw set), by a different amount each run (timing, so most likely the frame rate, which
  Performance changes: not measured). The test's eight fixed yaws missed the face in whole runs, more often with
  Performance on; draw-distance factors (0.67-1.2, the nearer actors kept) only moved that chance, single runs flipping
  both ways. `test_vr_climb.py` now starts 6 m from the face's tall part and steers: every 0.4 s it turns the yaw by how
  far his last steps were off the line to the face. On the first try every time: Performance on 4 of 4 (3 through
  `regress.py`), off 1 of 1, the eye checks hanging and climbing up all passing (steered from the tree, 6 of 6, but that
  line crossed a ~2 m rock he got on top of before "climbing up"). `climb-eye` runs with Performance on again; the draw
  distance is unchanged (no fps to measure).

## 2026-11-26 (26.2's tester: cross-eyed hands while moving them, third-person rotation; both reproduced and fixed)

- **Hands crossed while moving (Stereo, first person):** the head was located once a pair (2026-11-24), the
  controllers every game frame. In a headset the right eye's frame locates them later, and the runtime's prediction for
  the same display time has moved on with new tracking: moving hands were drawn somewhere else in each eye. fake_xr gave
  the same pose for the same time, and the hands checks measured a field (tangents to 0.6) the hands 25 cm under the
  eyes were not in: both hid it. Now the pair's left frame locates the controllers and its right frame draws with
  them (vr_camera.c `vr_pair_hand`; the `vr` command's `pair_hands_kept`). `test_vr_hands_moving.py` (new; fake_xr's
  `FAKE_XR_HAND_DRIFT` makes a later location see a later pose, as a runtime): before, the hands 3-12 samples apart
  between the eyes (up to ~3.4 deg); after, 0. `test_vr_stereo_sync.py --walk` now holds the hands where it measures.
- **Third-person rotation:** with the head turned, the game hands back our own camera with its at point at another
  distance; not recognised as ours, it got the head's turn again: the view swung between the game's way plus the
  head's turn and plus twice it, frame to frame and eye to eye, the right eye taking the doubled one from the pair's
  anchor. The checks had the head ahead (twice 0 is 0). Ours is now told by the eye and the direction, against the
  last eight written: the view off "game + head" in 22.3% of the camera updates before, 0 after.
- **Climbing (P10):** the eye sat 0.38 m over Link's head and 0.32 m back while he hung on the Plateau's tree (the
  `vr` command's new `eye_above_head` / `eye_from_head_flat`): it was put back from his feet at standing height. Now
  from his head bone, 0.12 m off the wall: 0.08 m over, 0.10-0.14 m back (`test_vr_climb.py`).
- **Right A on a wall (Quest layout):** it let go (the game's B, BetterVR's scheme), so "A Take" on an apple dropped
  Link off the tree; in the Quest layout A stays A while climbing, B lets go (`test_vr_gestures`, 180 checks).
- **The regression suite** (`tools/vr/regress.py`, TESTING.md): every check that found a bug, run before each release.

## 2026-11-26 (Options > VR > Performance; a few minutes a mode; the 25.9 tester's report checked)

`tools/vr/bench/quick.py`: one boot a mode (~2 min, fake_xr, the eyes 0 m apart): headset fps, both eyes at two yaws,
mid-turn and right after a menu closes. Each of what the "performance mods" change (Cemu's packs; Savage Wind already
has FPS++'s dynamic frame rate, framepace.c), alone in Stereo (base 104-106 fps, noise +-3%):

| Option | fps | Gain | Picture |
|---|---|---|---|
| Draw distance Potato | 116 | +11% | the same up close; fewer actors far off |
| SMAA in place of TAA | 111 | +6% | a little more aliasing |
| Grass off | 112 | +7% (nothing on top of the two above) | the grass gone: left out |
| Shadows Potato | 103 | 0% | left out |

**Options > VR > Performance** (on by default, `vr_performance`, `SAVAGEWIND_VR_PERFORMANCE=0` off): in the headset
the draw distance is Potato and TAA becomes SMAA (draw_distance.c `level`, output_scale.c `rt_antialias`); Video's
settings are not changed. With the default settings: Stereo 106.5 -> 133.6 headset fps, Multiview 136 -> 169, Mono
185 -> 243; every check passed in each (eyes alike, turning, the menu).

The 25.9 tester's report: third person, the view against the game camera while orbiting, 25.9: left eye 0.4 deg
(max 1.6), right 1.6 (max 3.1); now left 0.0, right 0.8 (max 1.6) - the right eye drawn from the pair's anchor, on
purpose (both eyes from one place: 0 px between them turning and walking, `test_vr_stereo_sync.py --view third
[--walk]`). Eyes after closing the inventory (`test_vr_menu_flicker.py`): no difference in Stereo in 25.9 or now; a
flicker that needs dropped frames is beyond fake_xr: the tester's log and rendering mode are needed. Sync (the hidden
prototype) still draws the eyes differently (9-14%, up to 100% after a menu).

**Savage Wind Configuration before the game, Windows too:** the VR zip has no `sw-manifest.txt` (no SW Update), and on Windows a plain start opened the configuration only in a release with it: the Windows VR build went straight into the headset while the AppImages showed the configuration first. In a VR build it now comes first on every platform (main.c); the source build's `play-vr.bat` and the installer's `Play BOTW VR.bat` no longer pass `--play`. Linux checked with `test_vr_live_launcher.py` (PASS); Windows not run here. The Steam entry "Savage Wind" (`--game`) still goes straight in; "Savage Wind Configuration" opens it.

**BOTW VR's own version:** `runtime/vr/botwvr_version.h` (`alpha-2026.11.26.2`, the start screen: "Version alpha 2026.11.26.2"); it was Savage Wind's 0.6.0-alpha.6. The release files are `BOTW-VR-<version>-...`; the release workflow checks the tag against it. Savage Wind's version is named beside it in the logs.

## 2026-11-26 (both eyes compared in every rendering mode, four places)

`test_vr_eye_match.py` (fake_xr, the eyes 0 m apart: both pictures must be one; the part differing by more than 24
levels) at Kakariko (chimneys' smoke, torches), Hebra Tower (snow, far view), Gerudo Town (bright sand, torches) and
Lurelin (sea, torches), four ways each:

| Mode | Kakariko | Hebra Tower | Gerudo Town | Lurelin |
|---|---|---|---|---|
| Stereo (default) | 2.3-3.8% | 0.3-1.2% | 0.0-3.9% | 1.9-2.7%, **22% at 90 deg** |
| Multiview | 0.00-0.16% | 0.00% | 0.00% | 0.00-0.02% |
| Sync (prototype, `SAVAGEWIND_VR_SYNC=1`) | up to 97% | up to 24% | up to 69% | up to 94% |

- **Multiview passes everywhere**, also at night in the rain at Kakariko (0.00-0.02%), and the hands while walking
  sideways are the same in both eyes (difference 0.0). It is now the mode where both eyes see one world.
- **Stereo's differences are the torches' light**: each eye is a different game frame and a fire's light flickers and
  moves between frames, so one eye sees a rock or a wall lit orange and the other not (Lurelin's shrine statue, Gerudo
  Town's walls). Inherent to a game frame per eye; in a headset, a light that shimmers differently in each eye near
  fires. Multiview does not have it.
- **Sync (the prototype, not in the menu)** loses much of the terrain in the right eye: so in a build from before this
  week's changes too (`bin/sync3`). Giving its right pass the whole constant block (as multiview's terrain fix) helped
  at two of four yaws at Lurelin; the rest is left: multiview replaces it.
- Not a bug: the **red lines over the far terrain** seen from Hebra Tower and the Great Plateau are the Divine Beasts'
  beams at Hyrule Castle (the test save is at 100%).
- **Performance** (`tools/vr/bench/bench.py`, fake_xr uncapped, Great Plateau, RTX 3090, Ryzen 9 9950X3D, 3 runs each):
  Stereo **95.9** headset fps (p95 pair 11.2 ms); Multiview **130.7** (pair p95 8.2 ms), **+36%**; Multiview without the
  union field (`SAVAGEWIND_VR_SYNC_UNION_FOV=0`) 136.0: the right eye's complete edge costs ~4%. GPU at 59-65%: the CPU
  (the game's thread) is the limit in both.
- **Multiview applies Video > Colour and Sharpening** (per eye: each eye's layer graded / sharpened and written back,
  as TAA per eye does; `exec.c mv_scene_post`). Automatic no longer falls back to Stereo for them; only the Upscaler
  (it changes the scene's size) still does. Kakariko with saturation 150, contrast 120, temperature 30 and sharpening
  60: eyes 0.05-0.21% apart, the picture graded as in Stereo. (A first try pushed 8 bytes of the grade's 64 - a
  pointer's `sizeof` - and the eyes came out grey.)
- `SAVAGEWIND_TEST_SETTINGS="key = value;..."` (tests): more settings lines for `test_vr_game.py`'s runs.

- `test_vr_eye_match.py --mode sync` (new); the test no longer turned multiview off (it set `SAVAGEWIND_VR_SYNC=0` for
  every mode for a while).

## 2026-11-25 (multiview in a Quest 3: the right eye that got the left eye's picture; the stretched HUD)

- **The player's report** (Quest 3 over Virtual Desktop, the Testing shortcut, Multiview): the left eye "full of
  movement", the eyes different, the HUD stretched. Measured in the real headset with the new
  `SAVAGEWIND_VR_DUMP_EYES=<s>` (every so many seconds, the pictures each eye is given for 4 presents in a row, as
  `vrdump_<burst>_<k>_eye<e>.png` in the working folder) and per-frame counters in its log line (camera blocks patched
  for the right eye, unpatched, reused). Three faults, one after another:
  1. **The present queue out of step**: a frame's two presents (left, right) were taken from the queue as two independent
     entries; a dropped entry put every later frame one entry off (the order seen: L L R L) and the eyes swapped poses.
     Now the right eye is taken only as the second present of its own pair (`vr_present_take_right`), orphans are
     dropped, and a full queue drops whole pairs.
  2. **Several head poses in one frame**: the game sets its cameras more than once a frame, each located again; the
     right eye's camera, made from one of them, missed the frame's constants. Now every camera of a frame uses the
     frame's first location (vr_camera.c).
  3. **A third of the frames drawn with a camera no record had** (pairs with the right eye exactly the left one: 0.0%
     difference, and 0 of ~485 camera blocks patched in those frames; fake_xr never shows it, even with
     `FAKE_XR_HEAD_SPIN`). The records are now one per camera the game makes (64 kept, the last 8 frames searched), and a
     camera block no record matches takes the right eye from **its own view** (three rows of a rotation followed by the
     view-projection): the eyes' offset V_R V_L^-1 is the same for any camera. Checked in fake_xr forcing that way for
     every block (`SAVAGEWIND_VR_SYNC_ADOPT_TEST=1`): the same picture as the matched way. `SAVAGEWIND_VR_SYNC_DIAG=1`
     logs a frame without its camera with its block and the records.
  Before: L vs R per pair 0.0% in ~1/3 of the pairs. After 1+2: still ~1/3. After 3: to confirm in the headset (it
  went to sleep during the test).
- **The HUD stretched up and down in multiview: found and fixed.** The HUD's draws read cbuf 3 the per-eye way
  (multiview's two copies of the block), which returned before `hud_patch` - the 16:9 layout on the eye's taller
  picture - ever ran. The per-eye block is now made from hud_patch's bytes. fake_xr: the HUD layer in multiview is now
  the same as in Stereo (hearts, items, minimap, clock in place).
- The right eye's HUD in the HUD-less path compares the right eye's own layer (vk_image_view already picks the eye's
  layer of a per-eye image).
- **Multiview / synchronous stereo: the right eye's outer edge complete.** One game frame draws both eyes and the game
  culls with its camera, the left eye's: the right eye's right edge, beyond the left eye's field, had holes (trees cut,
  sky through rock). Both eyes now take the field of both together (left eye's left edge, right eye's right edge),
  submitted as drawn: the game culls for both (`SAVAGEWIND_VR_SYNC_UNION_FOV=0`: each eye its own). Quest 3: ~16% wider
  picture for the same pixels. `test_vr_eye_match.py --mode multiview` (Kakariko, chimneys' smoke, eyes 0 m apart):
  0.00-0.18% differing, PASS; `test_vr_stereo_sync.py --mode multiview` PASS.
- **Third person in Stereo (25.7's tester: "the camera rotation is broken like before")**: a pair's left frame kept
  the heading of the frame before (for the hands, first person) but took the game camera's fresh place; in third
  person the game's camera orbits Link, so the view looked a game frame of the orbit off its own place (fake_xr: 1-2
  degrees each pair, more at a headset's game rate). The heading is kept in first person only; the left frame now
  matches the game's camera exactly (0.00 deg). New `test_vr_stereo_sync.py --view third` (PASS) and `--walk` (walking
  sideways with the hands held ahead, the hands compared between the eyes: dx 0 in Stereo, first and third person).
- Not reproduced in fake_xr, asked back to the tester: "hands and Link in third person out of proper scale" (the view
  is at the game's camera, Link in proportion; the controller markers are in the room, by design) and "hands don't
  keep up when moving" (walking sideways the hands are at one place in both eyes; turning, 0 frames apart).

- New `tools/vr/bench/eye_flicker.py` (per-eye change between consecutive frames, the far patch's shift) and
  `common.launch(ini=...)` / `--ini` (settings lines for a bench run).

## 2026-11-25 (the monitor window hidden in VR; the configuration open on Windows; the 100% save)

- **The game's window on the monitor is hidden while the headset session runs** (Options > VR > Hide the window on the
  monitor, on by default; back if the headset disconnects): it is not updated in play and the player did not want a
  stale picture on the desktop. Tried with the window visible: hidden as the session starts, the headset at 90 fps.
- **Savage Wind Configuration kept open while playing** (what the player calls "the Linux launcher") works on Windows
  too: PLAY leaves the configuration open (`--config`) and the game runs in its own process (`--play`), tried with
  fake_xr. It is `launcher_stays_open`, on by default.

## 2026-11-25 (multiview: the terrain back)

- Testing with the "BOTW VR Testing" shortcut (Multiview), the player saw things "lower than they should be" in both
  eyes. In fake_xr **much of the terrain was missing in multiview**, showing what is under it (water, tree bases; things
  floating or sunk). Cause: cbuf 3 was copied per eye cut at 512 rows, and dynamically indexed reads (the terrain's
  patches) ran past it into the other eye's copy. Now the block goes whole, as the game has it, then only the right
  eye's 64 camera rows (`MV_CAM_ROWS`): fixed reads of those rows pick the eye, everything else reads the real data.
  Multiview still 1.42x Stereo in fake_xr.
- Still in multiview: different brightness between the eyes up high (sky, far haze), the stretched HUD, snow in a
  different place in each eye (reported; not reproduced yet).
- The launcher keeps development builds' log (`savagewind.log`; Testing: `savagewind-testing.log`).

## 2026-11-25 (Experimental features: new work does not degrade the default game)

- **Options > VR > Experimental features** (off by default; `SAVAGEWIND_VR_EXPERIMENTAL=1`): experimental paths run only
  with it on. Today that is Rendering: Multiview; with it off a chosen Multiview plays in Stereo, the row says "(needs
  Experimental features)" and the log explains. fake_xr: Multiview without the switch 91 fps (Stereo), with it 141
  (Multiview). Multiview's tests turn it on. 13 languages.
- The rule is written in [TESTING.md](TESTING.md): a change that can make play worse goes in off, and every release says
  what to test and what to ignore.

## 2026-11-25 (the tester's report on 25.4; restart after changing Rendering; what to test in each build)

- amzukk1 on 25.4: with any Rendering choice the eyes come apart while turning, and the hands and Link look wrong. In
  fake_xr, Stereo in 25.4 and now is as in 25.2 (`test_vr_stereo_sync.py --compare`: the same smooth turn, 140 of 140
  pairs with the left eye's anchor, the same eye differences), and Stereo's code did not change beyond metrics. Most
  likely: Rendering applies only after a restart, and coming from Multiview (25.3's default) and switching in play kept
  Multiview. The row says "(after a restart)" now while the choice is not the one running; the log says `[vr]
  rendering: ...`. Still to confirm with the tester's log.
- Each release's notes and the testing guide ([CHECKLIST.md](CHECKLIST.md)) say what to test and what to ignore in that
  build (the tester's request).

## 2026-11-25 (the sun's flares in VR really off; multiview: the stretched HUD)

- **New `test_vr_eye_match.py`**: the eyes 0 m apart (FAKE_XR_IPD=0), so both pictures must match; what differs is
  marked red. At Kakariko at noon it showed **the sun's flare discs in both modes, in a different place in each eye**
  (with flares off): the game also measures the sun on the GPU (fs `6b2c95ce38cf7523` into a 1x1 target, from the
  depth), so answering its occlusion queries with 0 did not hide it all. Its glare (`9fa83457c0203b51`), nine discs
  (`a4484bb9bf4aa4e1`) and streak (`8bda266a8639cee3`) are skipped now with the flare off (VR's default, and Video >
  Lens flare off on the flat screen). Stereo's differing part at 180 degrees: 6.5% -> 2.9% (left: TAA's edges and fire
  flickering between the pair's two frames).
- **Multiview**: the HUD layer comes out stretched up and down (hearts at the very top, long items, the minimap cut, a
  place name twice) and the sky near the sun brighter in the right eye - what the player saw as stretched signs. In
  Stereo, the default, the HUD is right (the interface in its 16:9 band). Multiview stays optional, experimental.
- macOS: `vk_mv_on` without VR too (the link failed); a whole build without VR links.
- The desktop shortcut shows the start screen, as the Windows zip and the AppImage; the Linux branches and repository
  hold nothing that is not in main.

## 2026-11-25 (Automatic back to Stereo: multiview still differs between the eyes in a headset)

- **A headset report** (Quest 3, Windows, the build with Multiview by default): smoke in one eye and not the other, part
  of the ground in one eye only, an enemy's marker moved between the eyes, and item windows stretched up and down. The
  first ones fit what multiview does not do yet: passes mixing per-eye and single targets are drawn for the left eye only
  (`[vk-mv] single target in a per-eye pass` every frame), and effects whose targets the game makes again never become
  per-eye. **Automatic uses Stereo** until multiview passes an eye-equality check in scenes with smoke, particles and
  markers (`VR_AUTO_MULTIVIEW` in vr_camera.c); Multiview stays an explicit, experimental choice (13 languages). The
  stretched windows are still to reproduce (in Stereo too?).
- **macOS** did not build: multiview code (`mv_on`, `vr_sync_camera`) outside the `SW_VR` guard - every build without VR
  failed alike. Empty versions for those builds now (`make runtime-objs` without VR compiles).
- The desktop shortcut skipped the start screen (`--play`, copied from the old launcher): it shows it now, as the
  Windows zip and the Linux AppImage do.

## 2026-11-25 (Options > VR > Rendering: Multiview by default; Mono; multiview's turning fixed)

- **Options > VR > Rendering** (also on Savage Wind Configuration's VR tab; `SAVAGEWIND_VR_RENDER`; after a restart):
  **Automatic** (the default), Stereo, Multiview, Mono. Automatic picks Multiview when the driver has it and Video's
  Upscaler, Sharpening and Colour are off (multiview does not apply them yet), else Stereo. Mono is never picked by
  itself. The log says which ran (`[vr] rendering: ...`); the older variables still win. In all 13 languages.
- **Turning with the stick in multiview went in 0.35 rad (~20 degree) jumps**: stereo's "the left frame keeps the
  heading its skeleton was placed with, the right one takes the new" ran on every multiview frame, which has no right
  frame - the view stood still until 0.35 rad and jumped. Those were also the 18 of ~210 frames with the view against
  the hands' anchor. Now at most 1.9 degree steps and 0 of 219 frames apart; test_vr_stereo_sync.py checks it.
- **A player on 25.2**: flares fixed; arms "not correctly updated when moving". With multiview's variables the jumps
  above explain it; otherwise `vr lead` (new) in a headset says how far the hands trail (fake_xr gives 0 ms).
- Final build, 3 interleaved runs: **the default (Multiview) 144.3 headset fps against 94.5 in Stereo**, pair p95/p99
  7.6/8.1 ms against 11.6/12.2, no freezes. The whole VR suite in the default mode passes but `window`, `eye_res` and
  test_vr_game's `headtrack`, which fail alike on the previous build (78d98a5) and in Stereo. Automatic uses Stereo when
  the eyes' depth is asked for (`SAVAGEWIND_VR_DEPTH=1`: multiview does not attach it yet); `camera` reads the game's
  camera in multiview (TAA's stood still).
- macOS: the disk image workflow takes a vr-* tag to attach to; no OpenXR runtime on macOS, so it plays flat.

## 2026-11-25 (performance audit: the four modes measured; test hooks for what was left open)

- Windows, Ryzen 9 9950X3D (~5.3 GHz effective), RTX 3090 driver 616.92, fake_xr 500 Hz, eyes 1718x1800, dev build of
  78d98a5, Great Plateau, a scratch save, 5 interleaved rounds: **normal stereo 98.5 headset fps, multiview 147.5
  (1.50x), mono 178.6 (1.81x), synchronous stereo alone 79.6 (0.81x)**; GPU 64-69% (41% for the prototype); the
  translating thread busy in every mode: still CPU-bound. Not measured: PGO builds, a real headset, a slower CPU.
- **The numbers that compare between modes**: `state`'s frame counts presents, not game updates (multiview presents
  twice a pair), so the old p95 was bimodal there. New: `vr frametimes [s]` (the times between headset frames: a pair
  each) and bench.py's pair p95/p99, camera updates a pair (6 in normal stereo, 3 with multiview or mono: one game
  update a pair, measured), the mode, CPU and driver in each result. Pair p95/p99: normal stereo 10.4 / 11.0 ms (the
  edge of 90 Hz's 11.1), multiview 7.3 / 8.0, mono 5.8 / 6.1.
- **Fallback**: multiview asked for on a driver without it used to leave the synchronous stereo prototype on; now VR
  falls back to normal stereo (`SAVAGEWIND_VK_NO_MULTIVIEW=1` runs as on such a driver: normal stereo, 100 fps).
- **Mono** (`test_vr_mono.py --control`): both eyes the same bytes, both views submitted from the head's centre (0.0 mm;
  normal stereo ±31.5 mm), one symmetric field (±0.942 rad: ~20% fewer pixels a degree than an eye), one game update a
  pair. Comfort and its use for people with one working eye need a person in a headset.
- **Multiview still fails** `test_vr_stereo_sync.py --mode multiview`: turning with the stick, 18 of ~210 frames have
  the view turned against the hands' anchor (normal stereo 0 of 288) - three runs alike. `test_vr_taa.py --mode
  multiview` passes.
- **Sun flares** (a player's report on 2026-11-25.1: seen though off, flat): `test_vr_sun_flare.py` shows VR's default
  (flares off) with a milky veil over the picture and a thin red diagonal streak that `SAVAGEWIND_VR_LENS_FLARE=1` also
  has; what draws them is not found yet (next: the passes' shaders with `SAVAGEWIND_LOG_NEW_FS`). A lead, not a
  reproduction of the report.

## 2026-11-25 (multiview: TAA per eye; 145 fps against 100 with TAA)

- Each eye gets its own TAA at the scene's composite (its camera from vr_sync.c, its history, its output over its layer
  of the scene). Default settings: 144.9 headset fps against 100.2 in normal stereo, both with TAA; depth unchanged, no
  ghosting seen turning. Next: object motion vectors in multiview passes, the runtime's post effects per eye, a real
  headset. Details in [PERFORMANCE.md](PERFORMANCE.md).

## 2026-11-25 (multiview: the HUD apart per eye; 150 fps with the default settings)

- The HUD-less copy is made of each layer and kept for the right eye's present; multiview puts SMAA in place of TAA by
  itself. Default settings: 150.5 headset fps against 98.3 in normal stereo with TAA and 104.3 with SMAA, the depth and
  the HUD layer as normal stereo's. Next: TAA per layer, a real headset. Details in [PERFORMANCE.md](PERFORMANCE.md).

## 2026-11-25 (multiview working: 150 headset fps against 104)

- `SAVAGEWIND_VR_SYNC=1 SAVAGEWIND_VR_MV=1` (for now with `SAVAGEWIND_VR_TAA=0 SAVAGEWIND_VR_HUD=0`): both eyes drawn in
  one pass from one game frame, 150 headset fps against 104 in normal stereo (fake_xr, RTX 3090, dev builds), the depth
  of the hands and the far patch as normal stereo's. Fixed on the way: per-eye texture slots bound as 2D views of layer
  0 (both eyes the same), mixed passes with a 2D array (the right eye black), a 64 KB per-eye copy per draw, and a
  `getenv` per draw (40% of the translating thread). Next: the HUD apart and TAA per layer. Details in
  [PERFORMANCE.md](PERFORMANCE.md) and [DEVLOG.es.md](DEVLOG.es.md).

## 2026-11-25 (multiview: the ceiling measured, the shaders' multiview variant)

- Mono (one translation per headset frame) runs at 173 headset fps against 102 in stereo: what translating once per
  pair is worth. The shaders' multiview variant (cbuf 3 per eye, read at `gl_ViewIndex`) compiles for all ~400 shaders
  the game used (`SAVAGEWIND_VK_MV_TEST=1`). Details in [PERFORMANCE.md](PERFORMANCE.md).

## 2026-11-25 (why below BetterVR; the measuring tools in the repository)

- In stereo each headset frame is two whole game frames and every draw is translated twice on one thread (~4.9 ms of CPU
  a game frame): ~100 pairs a second at most, the GPU at 70%. BetterVR draws each thing once into two layers (Vulkan
  multiview), once per headset frame. The plan is multiview here; tools and method in [PERFORMANCE.md](PERFORMANCE.md).

## 2026-11-25 (synchronous stereo: the right eye's shadows)

- The shadow pass reads the cascade matrices from view space at rows 42-53 of the context block (S V^-1), the last
  frame's camera at rows 21-34. In the right pass both go to the right eye's view space (M D^-1, D V).
- With SMAA the right eye now matches normal stereo but for one black far tree; about one shot in six still has a
  darker right eye. Details in [DEVLOG.es.md](DEVLOG.es.md) and [SYNC_STEREO.md](SYNC_STEREO.md).

## 2026-11-25 (synchronous stereo: mono passes)

- The left pass marks the targets of draws that read the camera (the exact vec4 rows) or marked textures; the right
  pass runs only draws, clears and copies into marked targets. A texture read by a marked draw and written again later
  is marked too (the shadow map, drawn cascade by cascade): without it the right eye was all in shadow.
- The left eye is as in normal stereo, the hands' depth and the far patch match it; left in the right eye: the sun's
  shadows (the view-space shadow matrix is the left eye's) and one far tree. Headset 85-87 fps against 102. Details in
  [DEVLOG.es.md](DEVLOG.es.md) and [SYNC_STEREO.md](SYNC_STEREO.md).

## 2026-11-25 (synchronous stereo: both eyes from one game frame, a first prototype)

- BetterVR 1.0.1's way begun ([SYNC_STEREO.md](SYNC_STEREO.md)): a census of the camera in the constant buffers
  (cbuf 3: view, view-projection, projection, inverse view, as BetterVR's slots 0-3), and `SAVAGEWIND_VR_SYNC=1` (off
  by default): every game frame is the left eye; at its present the translator runs the frame's lists (copied as they
  ran) again with the right eye's camera patched into the constant buffers and presents that as the right eye.
- The right eye's picture is right in its geometry; the light is wrong in both eyes (the second run redraws passes that
  keep state or do not depend on the eye). Headset 103 -> 87 fps. Next: passes drawn once, per-eye state, the
  view-space shadow matrices and lights. Details in [DEVLOG.es.md](DEVLOG.es.md).

## 2026-11-25 (both eyes at the same game moment: tried, not possible yet)

- Each eye is a whole game frame and the right one is half a step later (5.6 ms of game time at 90 pairs; Link running
  moves ~2.8 cm between the eyes). The camera already looks from the same place in both.
- **No game time in the right frame** (`SAVAGEWIND_VR_PAIR_SECOND=0.000001`): the stick turn went wrong and the game
  crashed in its own code after ~20 s. Like the 5% / 0.001 tries of 2026-11-20: the game divides by the step and counts
  frames. Dropped.
- **The right frame only drawing:** needs the game loop's calc skipped in right frames and the right eye's camera
  matrices (and shadow cascades) rebuilt before the draw; where calc and draw split was not found without the Ghidra
  project. Not tried.
- **BetterVR 1.0.1's way:** one game frame, every draw repeated for both eyes with each eye's camera constants
  (~2200 lines of game hooks plus emulator changes). The right path here too (the translating thread drawing each scene
  pass twice), and half the simulation; weeks of work, not started. Details in [DEVLOG.es.md](DEVLOG.es.md).

## 2026-11-25 (a tester's report: the right eye's shadows, the hands crossed while turning)

- **Shadows once a pair (O13) off by default:** reproduced at Hebra (the right eye's dome dark, shadows moved): the game
  fits the cascades to each frame's camera, so the right eye read the left's maps through its own matrices. ~4-6%
  headset fps. `SAVAGEWIND_VR_SHADOWS_ONCE=1`: on.
- **Hands while turning (B11):** the right frame is drawn with the left's anchor, but the game sometimes calculates
  Link's skeleton after the frame's camera, with the right frame's fresh anchor: turning, the hands showed at ~0.7 m
  instead of 0.54 (2 degrees off in the right eye). `vr_tracking_to_world` now uses the pair's anchor in a right frame:
  0.51-0.54 m turning, the world unchanged. Details in [DEVLOG.es.md](DEVLOG.es.md).

## 2026-11-25 (VR performance, Windows: the HUD once a pair, fewer questions a draw)

Measured as the entry below, with development builds (no release PGO), 4 interleaved runs a case: **103.8 -> 108.0
headset fps (+4%)**, p95 5.65 -> 5.34 ms.
- **The game's HUD only in the right eye's frame (O16):** the left eye gets its frame's HUD-less copy and the HUD layer
  comes from the right frame, so the left frame's draws into the composite's image after that copy (~85) reached
  nothing; they now return at once. 103.8 -> 105.6; the HUD layer the same. `SAVAGEWIND_VR_HUD_ONCE=0`: as before.
- **Whether the HUD goes apart, asked once a frame** instead of twice a draw (`vr_world_view`, ~7000 times a frame), and
  the DOF draw's shader compared first: 105.3 -> 108.0.
- `test_vr_game.py` cinema, hud, menus, stereo, scope, exit pass; firstperson's crouch check fails with the 100% save
  with or without these changes. Details in [DEVLOG.es.md](DEVLOG.es.md).

## 2026-11-25 (Windows: VR performance measured)

The Windows zips of vr-2026.11.24.3 and vr-2026.11.24.6 against fake_xr (`FAKE_XR_HZ=500`, uncapped;
`SAVAGEWIND_VR_STEREO=1`; 1718x1800 eyes; RTX 3090, driver 616.92; the 100% save at the Great Plateau; ~12 s in the
world, 15 s measured). Median of 3 runs (5 for .6 and its variables, interleaved).

| Case | Headset fps | Game fps | p95 | GPU % | Freezes |
|---|---|---|---|---|---|
| .3, hidden window | 88.4 | 176.8 | 6.57 ms | 79 | 0 |
| .6, hidden window | **113.8** | 227.5 | 5.16 ms | 77 | 0 |
| .6 + `SAVAGEWIND_VR_SHADOWS_ONCE=0` | 109.5 | 219.0 | 5.19 ms | 75 | 0 |
| .6 + `SAVAGEWIND_VK_BARRIER_FRAG=0` | 112.6 | 225.2 | 5.18 ms | 77 | 0 |
| .6 + `SAVAGEWIND_VR_MIRROR=1` | 113.6 | 227.3 | 5.15 ms | 75 | 0 |
| .3, visible window | 95.7 | 191.4 | 6.12 ms | 78 | 0 |
| .6, visible window | 112.6 | 225.4 | 5.19 ms | 76 | 0 |

- **.3 -> .6: 88 -> 114 headset fps (+29%) hidden, 96 -> 113 (+18%) visible**, about Linux's gain even though Windows
  already had the geometry in video memory. Shadows once a pair (O13) is worth ~4%, fragment-only barriers (O12) ~1%
  (noise), the mirror (O11) nothing on Windows. No freeze over 100 ms in any run.
- .6's log: `presents on a thread of their own (second queue)` on the RTX 3090 (Ampere).
- Flicker (O13), Hebra tower, 3 pairs of `shot <tag> 2`: the left eye jumps to ~3.5% changed pixels with and without
  `SAVAGEWIND_VR_SHADOWS_ONCE=0` (edges: TAA jitter after each capture's ~7 s stall), the right eye 0.5-1.1%: no
  shadow flicker. Details in [DEVLOG.es.md](DEVLOG.es.md).

## 2026-11-24 (VR performance: the mirror window, the HUD, the pass barriers)

Measured in fake_xr with the player's settings (1718x1800 eyes, RTX 3090, the 100% save at the Great Plateau,
uncapped headset), median of 3 runs: **85 -> ~111 headset fps** (171 -> ~222 game frames a second, one per eye), and
no more 2 s freezes. Where a frame went first: the GPU 94-96% busy (5.7 ms an eye), the translating thread 100%; at
1080-line eyes only 14% faster, so most of the cost is per frame, not per pixel.
- **The mirror window held the headset up.** On X11 `vkQueuePresentKHR` for the window sometimes took 2 s (more often
  while the window is moved, or when it is not shown), and the game's submissions, the headset's included, waited
  behind it: 2 s freezes in half the runs. In play the headset takes the game's own image, so the window is no longer
  acquired nor presented then (`vr_headless_frame`); it is still on the virtual screen (menus, loading), where the
  headset needs it. `SAVAGEWIND_VR_MIRROR=1` shows it in play (at most at the monitor's rate, the left eye's frames left
  alone). Presenting it from a second queue and thread was tried (VR uses them now, not on NVIDIA before Turing): the
  driver still held the submissions. Window shown: 83.2 -> 86.7 fps with the mirror limited, no freezes without it.
- **The HUD alone** (`vr_hud.frag`) is made only from the right eye's frame, which builds the headset's frame: 86.7 ->
  88.8.
- **Pass barriers:** each pass began behind an all-commands barrier, so no pass overlapped the one before (~200 passes
  a frame, most tiny). In VR they now hold back only the fragment work, as on Mali: a pass whose draws' vertex stage
  reads textures or memory, and any pass after copies, dispatches or memory stores, still waits for everything
  (`SAVAGEWIND_VK_BARRIER_FRAG=0`: as before). 88.8 -> 96; captures of the Plateau and Hebra the same.
- **The guest heap's geometry in video memory on Linux.** The Vulkan backend keeps a copy of the heap's geometry
  pages in video memory and refreshes the ones the CPU wrote (its "heap copy"), but only Windows said which pages were
  written (MEM_WRITE_WATCH), so on Linux every vertex and index fetch read system memory across PCIe. Linux 6.7+ now
  tracks them as Wine's GetWriteWatch does: the guest window registered with a userfaultfd in asynchronous
  write-protect mode, PAGEMAP_SCAN listing the written pages and protecting them again (`runtime/platform/linux.c`;
  `SAVAGEWIND_NO_WRITE_WATCH=1` or an older kernel: as before). The copy turns itself on for discrete GPUs: **95.6 ->
  107 headset fps** (GPU 96% -> ~80% busy); flat at 1280x720 the same 225 fps. Captures of the Plateau and Hebra the
  same; `test_vr_game.py` cinema, hud, stereo, menus, firstperson, scope, weapon and exit pass.
- **The right eye's sun shadows taken from the left frame, now by default.** It was off for flickering. The cause: the
  frame's eye was asked of `vr_frame_eye` (the frame the game is setting up), while the passes are translated a frame
  behind, so it was the left eye's shadows that were left out, in every frame (checked: 42 of 42 frames wrong at the
  shadow passes, 0 with the new `vr_translating_eye`, the oldest frame marked for present and not taken yet; when not
  marked yet, the eye after the last presented). TAA's per-eye history used the same wrong eye (consistently, so
  harmless; now 2949 of 2949 right). Flicker measured with `shot <tag> <n>` (a new fake_xr command for frames in a
  row) at Hebra: 0.07-0.16% of pixels changing between frames with or without. Draws into a pass that is not begun now
  return at once. 108 -> ~111-114 fps. `SAVAGEWIND_VR_SHADOWS_ONCE=0`: both frames draw them.
- Tried and left: no barriers for the terrain's G-buffer reads (+2%).
- `test_vr_game.py stereo` now starts facing the sun (the start view changed with the UI cameras' fix): its image
  comparison sometimes finds no shift (dx 0) though the eyes differ (captures checked); hud, menus pass. The costly compute dispatch (16x1x1, 0.3 ms) is a long straight-line shader with few threads:
  the game's own.
- `tools`: none of these are in a test yet; `test_vr_game.py` cinema, hud, stereo, menus, scope and exit pass.

## 2026-11-24 (the item windows and the inventory in VR; a quick menu's stick turn)

- **I04, the item windows small and off to a side** (a chest's item box far up to the left, the inventory's item
  description small inside a slot, the hearts and page names squeezed to the right): two causes. The VR camera hook
  (`vr_camera_lookat`) took the UI layouts' cameras (ui2d: the eye on the z axis looking at the origin, PauseMenuInfo's at
  0, 0, 989; others at 0, 0, 10 in play) for the world's and gave them the head: PauseMenuInfo's root pane was seen at
  1040, -252, -1810 instead of 0, 0, -989 (read from the game's memory, flat against VR). They are left alone now, and
  no longer set the game's view between the world camera's updates. And a UI projection made in play with the tall eye
  picture's shape was drawn in a 16:9 menu: in VR the UI's projections stay 16:9 (`rt_persp`), hud_patch fits them to the
  picture. Checked in fake_xr: the inventory as in flat play; `test_vr_game.py` hud and menus pass. Validated in the
  headset.
- **C35, a quick menu turned the view on closing:** the right stick picks in it, and the game's camera turned with the
  push; the menu is on the virtual screen, where the camera hook returns early, so the whole turn came in the first
  update after it closed. A menu seen up is remembered there, and the camera's turns are kept from the view while it is
  up and for 0.5 s after (`[vr] quick menu: the camera's turn of N deg kept from the view`). Validated in the headset.
- `test_vr_game.py` firstperson: walking back with the head turned now goes the way the real view looks; at the test
  save's spot that is off a ledge, and the crouch check that follows fails (Link falling, not crouched). Crouching on
  flat ground: the eye 1.55 -> 0.87 m.
- **U07, bombs thrown with the right trigger fell at his feet** (round ones always, square ones often): a rune's bomb
  in hand does not go through the grab action, so the carrying flag the trigger's throw looks at (+ 0xc40 bit 17) stayed
  off and the trigger sent A, the game's "Drop". Found by diffing the player object with a bomb out (fake_xr): + 0xd44
  reads "Bomb" while one is held ("None" otherwise; bit 13 of + 0xc48 with it). `vr_player_carrying` counts it: the
  trigger's release throws (R), round and square, both left his hands with nothing at his feet. Back to untested in
  the headset.
- **Then thrown to a side (headset):** the game's own throw goes along Link's facing, and in first person his body is
  turned to the view only as drawn. Without a swing (the hand under 0.8 m/s) the throw's ground part is now turned to
  the view's heading, its speed and rise kept (`[vr] throw: the game's, turned to the view`). fake_xr, the head turned
  90 deg: both bombs turned -88 deg to the view. With a swing the hand's own velocity still decides (I02).

## 2026-11-24 (headset tests: the start screen's controllers, the eyes apart turning the head)

- **The start screen in the headset took no controller input:** the VR controllers only reached the game. The
  configuration now reads them itself (`vr_menu_pad`: its own action sync, none of the game's mapping or gestures, which
  read the game and crashed the screen when tried) and passes them as a gamepad: A activates, B goes back, either stick
  moves, the triggers change tabs. ImGui's SDL backend clears the gamepad flag each frame without an SDL gamepad, so the
  configuration sets it again after it. Checked against fake_xr: A on PLAY starts the game, kept open or not.
- **Turning the head fast, the eyes apart (WiVRn):** each eye's frame located the head again, a frame apart, and the
  display time it asked for could differ by a refresh; a runtime that reprojects the pair as one head pose showed the
  eyes turned apart. The pair's eyes now come from the left frame's one `xrLocateViews` (with its anchor; the same
  `SAVAGEWIND_VR_PAIR_ANCHOR=0` restores both). fake_xr has `FAKE_XR_HEAD_SPIN=<deg/s>` (the head's yaw at the time
  asked for); `test_vr_stereo_sync.py` at 180 deg/s with eyes 0 m apart: before 8 samples (about 2.3 deg) sideways,
  now 0.
- **Turning smoothly with the stick, crossed eyes on near things:** Link's arms and what they hold are placed before the
  frame's camera, with the anchor the last camera left; a left frame taking a fresh heading drew them a game frame of
  the turn off its own view, in that eye only (the right one draws with the left's anchor). A pair's left frame now
  keeps the heading its skeleton used; the right frame takes the fresh one for the next pair. The `vr` command counts
  `anchor_mismatch`: 0 of 249 frames turning, 240 of 250 with `SAVAGEWIND_VR_PAIR_ANCHOR=0`.
- **Charged attacks (Quest layout):** holding the right trigger opened the weapons' menu after 0.6 s, so no charged
  attack. With the weapon already out the trigger now holds Y as long as it is held; with the shield out the left
  trigger is a guard held as long as wanted. Their menus by trigger stay for empty hands; the shoulders' grips open them
  anytime (BetterVR's way). `test_vr_gestures` 168 checks.
- **Then BetterVR's triggers by default:** the triggers held never open a menu, empty hands too (the right one takes the
  weapon out and charges); the quick menus are the shoulders' grips only. `SAVAGEWIND_VR_TRIGGER_MENUS=1` brings the
  trigger menus back for empty hands. The controls guide and C09 / C11 say so, in every language. 171 checks.
- **The quick menus by the shoulders (headset report):** the left shoulder's grip held with no weapon out sent the
  d-pad's right alone, which the game takes as the weapons' menu (the bows' needs the bow drawn: ZR with it); it now
  goes as the bow grip's menu. The no-head-shake filter no longer drops a quick menu's ZR. With snap or head-only
  turning the right stick's sideways push was kept for turning, so nothing could be picked in a quick menu; while one
  is open the stick goes to the game. 173 checks.
- **The frame rate shown in VR:** the overlay counted game frames, one eye each, so it read twice what the headset
  shows. In VR it counts the headset's frames (one a stereo pair; fake_xr: overlay 100.3 fps, headset 100.0 frames/s),
  and the Dynamic resolution aims at the headset's refresh, not the monitor's. A no longer parries while the raised
  left hand guards (Quest layout).

## 2026-11-24 (the configuration kept open while playing)

- **Settings > Keep open while playing** (on by default; not on macOS nor in Steam's Gaming Mode): PLAY lets the
  start screen's headset session go, the program restarts as Savage Wind Configuration alone (`SAVAGEWIND_LIVE=1`, VR
  off; the same process on Linux, so an AppImage stays mounted) and starts the game in a process of its own. Closing the
  configuration leaves the game running (on Linux it waits for it, hidden).
- **Live settings:** the game reads `savagewind.ini` every half second (by its content) and applies each changed setting
  of `set`'s table, as `set` does (`control_settings.c` control_settings_live): the VR page, render scale, upscaler,
  overlay... Not the window's size or fullscreen, nor what needs a restart. The configuration also reads the file again
  when the game's own menu writes it. Its VR page shows the headset's rows while the game runs in VR.
- **A VR tab in Savage Wind Configuration's Settings** (between Video and Audio): the VR page's rows, so they can be
  set before playing or, the configuration kept open, while playing. What is changed there is saved at once (at most
  five times a second) for the game to pick up.
- The control and companion sockets are no longer inherited (a restarted start screen kept the game's port).
- **Checked:** `tools/vr/test_vr_live_launcher.py` (fake_xr): PLAY, the configuration restarted as `--config`, the game
  in its own process with the headset (343 world frames in 2 s), a change to the file applied live (eye separation 85,
  eye resolution 1080), the configuration still open after the game exits. Windows builds but is not run here.

## 2026-11-24 (Steam Frame report: one eye out of step, crossed eyes)

- **The report:** the right eye often looked out of step with the left, and near things gave a crossed-eyes effect.
- **The cause:** each eye is drawn in its own game frame, half a step apart, and each frame rebuilt the anchor (tracking
  space -> the game's world) from that frame's camera: the turn stick's turn, the game camera's swing, Link's step and
  the eye's place ahead of his head all moved between the eyes, while the headset is only told each eye's tracked
  pose. A turn showed as one eye turned against the other; a step as a false depth.
- **The fix** (`vr_camera.c`): the right frame draws with its left frame's anchor, so both eyes look from one place; the
  hands and roomscale keep the fresh anchor. The compositor now gets each eye's tracked pose, not the one moved by the
  Eye separation option. `SAVAGEWIND_VR_PAIR_ANCHOR=0`: as before, to compare. Things that move in the world (Link
  included) still show their half step.
- **Checked** with a new test, `tools/vr/test_vr_stereo_sync.py` (eyes 0 m apart, so both pictures must match): with the
  right stick held, before 2-3 samples (0.6-0.9 deg) sideways between the eyes, now 0; still, 0 both ways.
  `test_vr_eye_res.py` (1080 / 2160 / 1440 live) and `test_vr_fixed_window.py` (1280x720 window) pass; the stereo,
  first-person, HUD, snap, motion, walk and arms scenarios pass (the stereo pair count failed once during capture
  stalls and passed on a rerun). Not yet seen in a headset.

## 2026-11-23 (arm rigging report)

- The player reports that the wrists follow the controllers, but Link's arm poses look unnatural when moving or turning
  the hands (B01: partly implemented, failed in the headset). In `vr_skel.c::solve_arm`, the elbow pole follows hand
  orientation (`SAVAGEWIND_VR_ELBOW_FOLLOW`, default 3), and the wrist target has a 5 cm offset along the controller's
  back. Compare movement and rotation separately in the hand simulator and headset before changing either; this is a
  likely place to investigate, not a confirmed cause.

## 2026-11-23 (live performance on the VR page; ladders)

- **Eye resolution live (V08):** the game draws at the eyes' size whatever the window (the Steam Frame fix), so
  changing the size is enough: a change of Options > VR > Eye resolution (or `set vr_eye_resolution`) applies the
  next frame and the headset's swapchains follow (`tools/vr/test_vr_eye_res.py`: 1080, 2160 and back to 1440 in
  play, the eyes never stopping). The VR options' range for `set` is now 0-4096 (it stopped at 400).
- **Performance on the VR page (V18):** the FPS overlay, Render scale, Upscaler, its mode (Dynamic included: smaller
  when frames are slow) and Anti-aliasing, the Video pages' own rows, next to the eye resolution.
- **Ladders (C34):** on one (the move flags' bit 4 alone) the walk stick is turned from the view's way to Link's, as
  BetterVR's hook_FixLadder, so forward climbs whatever the player looks at. The turn's sign checked on flat ground
  (`tools/vr/test_vr_ladder.py`, `SAVAGEWIND_VR_LADDER_TEST=1`: forward walks along Link, cos 1.00, not the view;
  without it, toward the view, cos 1.00); not yet on a real ladder (none near the test save).
- **G14** is likely not needed: BetterVR sets the guard's direction from Link's facing, and here Link turns to the
  view to guard. To check in the headset.

## 2026-11-23 (B10: the arm rig)

- **The player's report:** in the headset the wrists followed the hands but the arms took unnatural poses. A view of
  Link from outside while the arms are solved in first person (`SAVAGEWIND_VR_DEBUG_CAM="<back> <right> <up>"`) and a
  pose test (`tools/vr/test_vr_arm_rig.py`: ten poses, the right wrist turned -150..150 deg) measured the first rig:
  the elbow's hint followed the controller's whole turn; the elbow was kept under the shoulder; the shoulders never
  moved; the forearm's roll was taken as solved each frame (no continuity, no limit).
- **The new rig** (`SAVAGEWIND_VR_ARM_RIG=0`: the first, to compare): the elbow's hint as BetterVR's (down, out, a
  little back with the body) plus where the controller points from - its direction only, never its roll - smoothed
  over 0.1 s; the elbow may rise over the shoulder with the hands overhead; the clavicles turn with a hand raised or
  reaching far from chest height up (at most 20 deg, never with the arms hanging); the forearm's roll kept continuous
  from frame to frame (a pause keeps it), eased into 110 deg either way and back to the principal angle past 210.
- In the simulator: every pose solved (0.000 m), the elbow within 5 cm over the whole wrist turn, the roll's steps
  under 40 deg (no flip), the clavicles 20 deg and the elbows over the shoulders overhead, no tunic in the view.
  Not yet seen in the headset.

## 2026-11-23 (the arms' reach; HUD markers and the stamina wheel on the floating HUD)

- **P11, swimming:** played at Zora's Domain (`tools/vr/play_water.py`, flags 0x410): the eye picture shows the water
  surface from just above it, Link's head followed down.
- **Left for later:** C34 (ladders: the move flags 0x10 / 0x12 tell a ladder, but the stick's turn on one can't be
  checked without placing Link on a ladder in the simulator) and G14 (the guard aimed by the hand: the game's guard
  direction is not found yet).
- **Arms:** the first-person eye 4 cm further ahead (22 cm) took the hands 4 cm further from Link's shoulders, past the
  12 cm the IK may stretch an arm at full reach (`test_vr_game.py` arms: 2.3 cm short). The stretch is now 16 cm:
  0.000 m short.
- **H10, markers on the floating HUD:** the UI's world-to-screen (1.9.0 main+0xe1dde0, found from sead's
  Projection::cameraPosToScreenPos at main+0xeb44f8, its only caller in play) is patched where it loads the result
  (site `ui_project`, main+0xe1de34). Labels and markers are drawn for the eye's whole field (45-50 degrees each
  side) but the HUD panel covers about 30: they went toward the centre (an enemy 30 degrees off showed at 17). Each
  now goes where the eye's line to it crosses the panel, as BetterVR's hook_PlaceScreenMarker (HUD following the
  gaze; `SAVAGEWIND_VR_UI_PROJECT=0` turns it off). A new site: the game code is built again on the first start.
- **H11, the stamina wheel:** its caller (main+0xe1ad80) asks for a spot 1.8 m above Link's feet, in his head in
  first person; there it stays under the hearts (layout -482, +170, as BetterVR). Checked against fake_xr by the
  counters (`vr`: ui_stamina, ui_projected); the wheel itself not yet seen in a capture (the test save's stamina full).

## 2026-11-22 (Steam Frame: the world pixelated and the eyes not fusing)

- A tester on Steam Frame standalone (the aarch64 AppImage): the world stayed coarse whatever the eye resolution or
  render scale (menus sharp), and the eyes did not fuse (eyestrain). The cause: the system keeps the game's window at
  its own size there, and the game drew the world at that size, with the camera's frustum given the window's shape
  instead of the eye picture's. Now the game draws at the eyes' size whatever the window (device.c, the window shows
  that image scaled to fit), the frustum takes the eye picture's shape (xr_vulkan.c), and with the HUD on the picture
  the eyes get a copy of the game's image, not the window (exec.c).
- Checked against fake_xr with the window held at 1280x720 (`tools/vr/test_vr_fixed_window.py`): the game draws
  1374x1440, the eyes' swapchains are 1374x1440 and the stereo shift is the same as with a headset-shaped window
  (dx -3); before, 1280x720 and the shift doubled (dx -6). Not yet seen on the Frame itself.
- The suite after merging the release's branch: 19 of 20 pass (crouch, the pause menus and `swing_hits` failed once
  and passed on a rerun). Left: `test_vr_game.py` arms, each wrist 2.1-2.3 cm from its controller against a 2 cm
  limit, the same without this change (it passed before the merge).
- The work left uncommitted (Snapdragon GSR, the overlay on a held menu button, 1440-line eyes) reviewed, its eye
  resolution option fixed (picking 1080 stored the 1440 default), translated into the 12 other languages, committed.

## 2026-11-22 (Savage Wind Beta 1 fixes, BetterVR 1.0.2, the PC Maker; release vr-2026.11.22)

- **Upstream:** Savage Wind's "Beta 1 fixes" (2ae4b39: lock-on and menu bindings, the ultrawide map, compute shaders
  reading copies of their constant buffers, the "Magnesis: pull closer" row, a crashed compile retried) merged.
- **BetterVR 1.0.2:** on a horse with nothing in hand the right trigger soothes it (L) instead of drawing a weapon
  (I08; `test_vr_gestures` 162 checks). Its other two changes are not needed here: the rune targets' flicker is a
  Cemu FPS++ patch, and the hair / headgear seen looking up cannot happen with the head hidden by its bones. Its
  material flags (view option bit 4, the selectable Z pre-pass) are the lead for B08, the head's shadow.
- **The PC Maker** (another agent's branch, 098e8ba) merged, with two fixes: under SAVAGEWIND_HIDDEN no error dialog
  holds a test run open (the runtime's and the AppImage launcher's), and the launcher passes TERM / INT / HUP on to
  the game and keeps the terminal's stdin (checked with a stand-in runtime).
- **The VR options in every language:** the 119 texts of Options > VR and its controls guide translated into the 12
  other menu languages; `tools/i18n_check.py` passes again (the Tests workflow had failed on main since 2026-11-21).
- **Release:** `vr-release.yml` also builds the Windows zip (make dist VR=1 on a Windows runner) and runs the x86_64
  AppImage from its FUSE mount before attaching it. Its first builds found three packaging bugs, all fixed: the
  OpenXR loader's libjsoncpp was never bundled (vr-2026.11.21 needs the system's), the Steam Frame AppImage carried
  an x86-64 loader, and the new launcher replaced the AppImage runtime's keepalive fd 3 (the AppImage unmounted
  under the game). The published x86_64 AppImage passes the 16 VR scenarios (82 checks).
- **Tests (Linux, RTX 3090, fake_xr):** every unit test (VR, Maker, bindings); `test_vr_game.py` 16 scenarios on the
  new build (two checks that failed while another game ran on the same GPU pass alone). The published
  vr-2026.11.21 AppImage passes the same 16 scenarios (83 checks) run through its own data folder.

## 2026-11-21 (the feature table as the control list; English and Spanish docs; the Linux build)

- [FEATURES.md](FEATURES.md) / [FEATURES.es.md](FEATURES.es.md) are generated from [features.py](features.py): each
  feature has three checks, implemented, validated by the AI's automated tests, validated by a human in a headset.
  The human column comes only from the player's reports.
- The docs are in English by default with Spanish next to them (`*.es.md`); the outdated ones were brought up to date
  (README, setup, the plan, the gap list, the checklist, now a short "how to test and report").
- Linux: `tools/linux/package.sh` builds the AppImage with VR (`make appimage VR=1`): the OpenXR loader bundled, it
  starts in VR. `.github/workflows/vr-release.yml` builds it and attaches it to a release.

## 2026-11-21 (BetterVR parity, first batch)

- **Throwing by hand:** the grab-throw action's throw (main+0xc76d60, called by its calc_ main+0xc76f54 at the
  animation's throw frame; vtable 0x1cd4e20, found through its ThrowSpeedF / ThrowSpeedY / SquatThrowSpeedF
  parameters) builds the velocity at sp + 4. The new patch site `grab_throw` (0xc76e20) hands it to `vr_grab_throw`:
  with the right trigger let go during a swing, the hand's velocity goes there (its fastest of the last 0.1 s, in the
  world, at most 1.2x the game's). "Carrying" is bit 17 of player + 0xc40 (set by the lift action, main+0xc7721c,
  animation GrabUp; cleared by the throw). Generated and built (233 sites); not run in the game: the test save has
  nothing to lift (`tools/vr/test_vr_throw.py` is ready for a save that does).
- **What you carry, in the hand(s):** in first person the model over his head is drawn at the right hand (small
  things, BetterVR's list) or between the hands, scaled down. Same test limit.
- **The bow's string** follows the drawing hand: the bow's String_L_2 / String_R_2 bones (5 and 9 on
  Weapon_Bow_001). `test_vr_bow` passes; in the eye's capture the string runs from the bow's tip to the hand.
- **No head shake:** Y or ZR with no weapon / bow on Link (the models vr_skel.c sees in his hands and on his back) are
  kept from the game.
- **Options:** comfort presets, stick dead zone (`test_vr_input_map`: 61), the controller rotation fix (BetterVR's,
  for the Oculus runtime), the body slots' guide (with Always, fake_xr gets 5 more discs a frame), the bow arc's modes,
  a Controls guide page. Steam Frame, Pico and Vive Cosmos bindings.
- **Climbing:** the eye sat ahead of Link's head, inside the rock; it now goes 0.3 m behind his head. Climbing the
  Plateau's big rock in the simulator (flags 0x90): `climb_eye` 0.96, the wall seen from outside.

## 2026-11-21 (whistle with both triggers; options that do nothing in VR)

- **Whistle:** both hands within 28 cm of the mouth and both triggers held. With both hands there the triggers do
  nothing else.
- **Options:** the Video rows that do nothing in VR are hidden; new Options > VR > Eye resolution (1080 to 2160, from
  the next start). Checked: it starts in VR and gets past the splash (the start crash fix, with VR really on).

## 2026-11-20 (parry with the trigger, bow and arrow menus, the arrow on the bow, slow events)

- **Slow events:** the event pacing check (`event_at_30`, framepace.c) read an environment variable on every draw
  during events (18.8 ms a frame). Read once now: the new game's wake-up went from 88 to 260-318 fps (fake_xr).
- Left trigger: guard and, at the press, a parry; A while guarding does nothing; B held no longer runs.
- Right grip held: the bows' menu; left grip held with the bow out: the arrows' menu; no arrow on letting go.
- The nocked arrow laid on the line between the hands (66° off before, 0° now in fake_xr).

## 2026-11-20 (Quest layout; the new item window; options in the game)

- The Quest layout became the default (A accept, B cancel, right stick up jump, triggers the hands' items, grips the
  bow / grab, Y rune, X map, menu pause). `SAVAGEWIND_VR_CONTROLS=bettervr` keeps BetterVR's.
- The new item window: not reproducible here; the log now says why an event goes to the virtual screen.

## 2026-11-20 (L3 to run, events at 30 fps, the bow, Quest icons)

- L3 held runs; the scope moved to R3 held. The virtual screen in stereo runs two game frames per headset frame
  (events shown flat went from 45 to 87-110 fps).
- A bow taken out by the gesture stays the bow while nothing else shows in the hands (the trigger had drawn the
  sword). Each right trigger press is logged.
- The game's button prompts drawn as the Quest controller's buttons.

## 2026-11-20 (Magnesis by hand, parry sensitivity)

- Magnesis follows the hand's travel since the grab (0.6 m sideways: a radian round Link; up: as high as it is far),
  the stick only near / far, the game camera's turns kept from the view. Checked in the simulator.
- Parry: a push of 10 cm in 0.2 s at 1 m/s (was never firing at 18 cm / 0.15 s / 1.6 m/s; before that, too eager).

## 2026-11-20 (lock-on turned the view 180°, Magnesis did not grab, things shaking)

- In first person the game camera's own fast turns (lock-on recentre) are kept from the view.
- Runes are aimed with the reticle (the head): Magnesis takes its target along the picture's centre and Link's hand.
- The stereo pair's game time split evenly (95/5 kicked physics constraints: chains and stacks shook).

## 2026-11-20 (flickering shadows in the left eye, attacks and crouching on their own)

- The right eye reusing the left one's shadow maps made the left flicker: off by default.
- An attack now also needs the hand to really travel (2 m/s slash, 1.5 m/s stab) and a melee weapon in hand.
- The eye follows Link's head only while crouched, swimming or riding (an attack's head dip looked like crouching).

## 2026-11-20 (Link did not turn with the view; the stick back walked forward)

- In stereo the right frame got 0.001 of a console frame: Link did not turn to the stick and things drifted. Fixed in
  vr_pair.h (later made 50/50).

## 2026-11-20 (Quest buttons in menus; Link walking on his own)

- In menus the buttons are the game's letters, as BetterVR's menu bindings; no gestures there.
- Roomscale only follows Link's step toward the head and gives up when he cannot get there.

## 2026-11-20 (played in the simulator: whistle, quick menu, throwing, Magnesis, swimming, gliding, riding)

- Swimming (flags 0x410), gliding (0x8002) and riding (0x100000) confirmed on the Switch game. Tools:
  `tools/vr/play_misc.py`, `play_magnesis.py`, `play_water.py`, `play_horse.py`.
- Review of another AI's (Codex) changes: correct.
- The `vr` command reports each hand's pose action active / valid / tracked.

## 2026-11-19 / 20 (first headset runs: Meta Quest 3 through Virtual Desktop, RTX 3090)

- The GPU "device lost" crash fixed (an OpenXR queue lock on every submitting call); FOCUSED, 90 stereo pairs a second.
- The hand simulator (`tools/vr/handsim.py`), the hybrid mode on the real headset, the player's movement flags
  (PlayerInfo + 0x60, + 0xcec).
- Forearm twist, the elbow following the hand, Link's body turned to the view, the eye following his head, the scope
  on the virtual screen, no depth of field or lens flare in VR.
