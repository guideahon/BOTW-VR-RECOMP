# Upstreams to watch

*En español: [UPSTREAMS.es.md](UPSTREAMS.es.md)*

BOTW VR is built on other people's projects. This page lists each one, the last version of it reviewed here, how to
check it for news, and what was taken from it or deliberately left out. Review it after each upstream release, and at
least once a week while the upstreams release often. Update the "Last reviewed" line and the tables every time.

| Upstream | What it is to BOTW VR | Last reviewed |
|---|---|---|
| [Savage Wind](https://github.com/Revivedx/SavageWindRecomp) | the recomp this fork is built on (git remote `upstream`) | **0.7.0-beta.1** (tag `v0.7.0-beta.1`, 9e6b1d6, 2026-11-28), reviewed 2026-11-29, **merged** on branch `merge-beta1` (2026-11-29) |
| [BetterVR](https://github.com/Crementif/BotW-BetterVR) | Cemu's Wii U VR mod; the reference for the VR behaviour ([BETTERVR-GAP.md](BETTERVR-GAP.md)) | **1.0.2** (07abe22, 2026-11-21) |
| [SWMM+](https://github.com/Revivedx/SWMMPlus) | Savage Wind's mod manager (BNP, Wii U to Switch and 1.6.0 to 1.9.0 ports) | **v1.0.1** (0d55f84, 2026-11-28), not integrated |

## How to check

```bash
# Savage Wind: new tags and what the test branch holds for the next release
git fetch upstream --tags
git tag -l 'v*' | sort -V | tail -3
git log --oneline --no-merges <last reviewed tag>..upstream/test
gh release view -R Revivedx/SavageWindRecomp            # the release notes; CHANGELOG.md has the full list
# BetterVR
gh release list -R Crementif/BotW-BetterVR -L 3
gh api 'repos/Crementif/BotW-BetterVR/commits?per_page=10' -q '.[]|.sha[0:7]+" "+(.commit.message|split("\n")[0])'
# SWMM+
gh release list -R Revivedx/SWMMPlus -L 3
```

Where this fork stands against Savage Wind: `git merge-base HEAD upstream/test`. On 2026-11-29 that is **2ae4b39**
(`test`, 2026-11-21, "Beta 1 fixes: lock-on and menu bindings..."): past 0.6.0-alpha.6, so part of the Beta 1 work
(lower requirements, Vulkan 1.2, macOS, the Mods tab, XeSS, the companion socket) is already here. What is missing
is the 10 commits from d8c7197 to 8d5ea67 (about 40,000 lines in 277 files).

Ideas from the announcements (r/decomps, the Discord) go here too, with the post's date.

## Savage Wind 0.7.0-beta.1 (2026-11-27), triage

Source: the release's notes and `CHANGELOG.md` at `v0.7.0-beta.1`, and the diff 2ae4b39..v0.7.0-beta.1.
Classes: **A** worth bringing to VR, **B** irrelevant or harmful in VR, **C** to evaluate (in a headset, or how it
fits the VR code). **Here** = already in this fork from the base.

### Performance, memory, stutters

| Item | Class | Note for VR |
|---|---|---|
| Profile-guided build retrained, game code at `-O2`, faster constant buffer copies and vertex binds, an upload counter that does not drain the copies (2a51d02, d8c7197) | **A** | 142 -> 182 fps flat; VR draws each frame twice (Stereo), so the CPU and copy savings count double. The PGO profile was trained flat: retrain on a VR route afterwards (PERFORMANCE-PLAN.md) |
| CPU option mask for the render thread (#989) | **A** | |
| No hitch every half second (achievements' save scan) | **A** | only matters once achievements come; comes with them |
| Precompile shaders when missing or out of date (`--precompile-shaders-if-needed`) | **A** | fewer stutters in the headset, where a stutter is worst. Check it with the VR shader variants (stereo/multiview) |
| ~2.5 GB less memory, no growth while travelling; 8 GB RAM | **Here** (e795eba) | |
| Vulkan 1.2 drivers | **Here** | VR needs more than 1.2 anyway (multiview, OpenXR's Vulkan); harmless |
| Fast file listing from a hard disk on Windows (#1224) | **A** | Windows only; 108 s -> seconds on an HDD |
| Cucco freeze: the game's spin loops give their core up (game code rebuilt) | **A** | a freeze at high frame rates; VR runs at 72-120 Hz |
| Potato preset: every effect off, dynamic resolution, CAS 80 % | **C** | the switches (grass, lens flare, light shafts, lamps, AO, ground cover) are useful for VR speed. Dynamic resolution per eye and CAS must be checked against the eye resolution code and the stereo copies |
| VRAM estimate in the graphics options, higher levels (#1006) | **C** | the estimate is for one view: it must count two eyes at the eye resolution |
| Dithered sun shadow cascades | **C** | dithering can shimmer differently in each eye; look in a headset |
| Fixed high LOD (#1197) | **C** | pop-in is more visible in VR; costs CPU and GPU |

### Mods and HD textures

| Item | Class | Note for VR |
|---|---|---|
| Mod loader: `mods/`, on/off, load order, conflicts | **Here** (partly) / **A** | the Mods tab is here; Beta 1 adds the conflicts view and SWMM+'s deployed mods. Add a note that mods changing the camera, the HUD or the player's model may break VR |
| SWMM+ install from Configuration, its log, "the title screen names the mods" | **A** | the data folder and the binary name differ in BOTW VR: SWMM+ must find BOTW VR's install (check its settings for the path and the exe name) |
| HD texture packs: 6 GB of game memory (#1135, #1177, #1188) | **A** | off by default; with VR's own memory it needs 16 GB+. The NVIDIA particle "long lines" fix matters too |

### Rendering and image

| Item | Class | Note for VR |
|---|---|---|
| Intel XeSS | **Here** | temporal upscalers are untested in VR (VR.md); stays a C for stereo |
| DLSS DLAA, render scale up to 100 % with every upscaler | **C** | DLAA per eye may be the best AA for VR; test |
| DLSS frame generation, FSR 3 FG with HDR | **B** | VR runtimes do their own reprojection; generated frames add latency and break in stereo. Keep frame generation off in VR |
| Ray tracing (sun shadows, reflections, indirect light) and the RT presets | **B** for now | 94 -> 38 fps flat at 1440p; VR cannot afford it. Merge the code (off by default) but hide the presets in VR |
| Sharper text from the glyphs' outlines | **A** | text on the HUD panel and menus in the headset; probably helps |
| World map and minimap at screen resolution (#1137, #1142), map zoom blur switch | **A** | sharper map on the VR panel; check the size it uses (the panel, not the window) |
| Texture filtering fix (#1118), vertex data / new image / half-size buffers / constant buffer table fixes | **A** | correctness fixes in the renderer |
| Collectible hints on light ground (#1131) | **A** | |
| Video > Advanced options switches (grass, lens flare, light shafts, lamps, tone mapper, stars, scene copies, ground cover, AO) | **A** | lens flare and light shafts are often wrong in one eye: switches to turn them off are welcome |
| `haze_low` below 75 % | **A** | |

### HUD, menus, ultrawide

| Item | Class | Note for VR |
|---|---|---|
| The game's Options opens the F1 menu | **B** | BOTW VR's VR page lives in the game's own Options screen (System > Options > VR, runtime/vr/vr_options.c). In VR the game's own screen must stay: keep `SAVAGEWIND_GAME_OPTIONS_SCREEN=1` behaviour as the default when VR is on, or move the VR page to the F1 menu (which is not drawn in the headset yet) |
| New Configuration and F1 menu look | **C** | the start screen and Configuration carry BOTW VR's changes (version, VR rows, the AppImage banner); conflicts in launcher.mm and menu.mm |
| Ultrawide HUD fixes, HUD at edges on every wide window, scope at 16:9 on taller screens, Cutscenes at 16:9 | **B** | the HUD is a panel in VR; these must not apply to the eyes' picture. Harmless if they stay off |
| Dynamic HUD, Hide HUD elements, HUD options on the Gameplay page | **A** | a clean view is valued in VR (BetterVR has a HUD toggle); check the VR HUD panel follows them |
| Dialogue text size 85-150 % (#1206) | **A** | text readability in the headset |
| Text speed that works (#921) | **A** | |
| Show the map completion rate, music slider, day/night length | **A** | game-side, VR-neutral |

### Controls

| Item | Class | Note for VR |
|---|---|---|
| Second binding per action, prompts follow the bindings, keyboard icons | **C** | VR's motion controls go through runtime/vr/vr_input.c onto the gamepad state; the new binding layer must not eat or double them. Conflicts in hle/input.c |
| Toggle ZL/ZR, toggle sprint, Swap A/B, Crouch/Scope while guarding (#1208) | **C** | VR has its own sprint and guard gestures; check they compose |
| Tilt shrines with the mouse | **B** | VR tilts with the controller (motion); harmless |
| Console on the key below Esc | **A** | |
| F5 caps at 30 fps | **B** | 30 fps in a headset is sickening; disable F5 in VR (the physics puzzles need another answer there) |
| Lock-on follows Guard rebound, custom keyboard bindings | **A** | |

### Gameplay, achievements, assists

| Item | Class | Note for VR |
|---|---|---|
| 85 achievements with amiibo rewards | **A** | VR-neutral; the notice must show on the HUD panel, not only the flat window |
| Accessibility assists for every player (god mode, no fall damage, game speed...) | **A** | game speed below 100 % may be a comfort aid; above it, check the VR camera |
| Windbomb gliding at high frame rates, Stasis crash, Sharo Lun crash, video decoder crash, stale actors, incomplete DLC | **A** | crash and frame rate fixes; VR runs above 30 fps all the time |
| Improved horse controls cheat, rupee cheat fix, pinyin search, `take` | **A** | |

### Platforms and tools

| Item | Class | Note for VR |
|---|---|---|
| Linux AppImage CPU check reads CPUID itself (the "needs SSE4.2" refusal) | **A, first** | BOTW VR's AppImage has the same `__builtin_cpu_supports` code (runtime/gamelib.c) |
| Damaged game code library rebuilt (#1084), compile retried (#1023), upscaler hangs (#952, #953) | **A** | |
| Steam Deck 60 fps | **B** | flat handheld; the Steam Frame (aarch64) build is the VR one |
| macOS through MoltenVK | **Here** / **B** | no OpenXR on macOS |
| F1 > Benchmark, free-camera keyframes | **C** | the benchmark routes could drive VR performance runs (tools/vr has its own routes) |
| `savagewind <command>` CLI | **A** | check it names BOTW VR's binary |
| Read-only companion socket | **Here** | |
| Hybrid CPU detection (#883, #891) | **A** | |

## Beta 1 merged (2026-11-29, branch `merge-beta1`)

The owner approved the plan on 2026-11-29. Done as planned: a real merge of `v0.7.0-beta.1`, no cherry-picks.

- **Base:** the other sessions' uncommitted work, saved untouched on the branch `wip-sessions-2026-11-29`, then
  `merge-beta1` from it in its own worktree (`botwvr-linux/merge-beta1`); `main` and the shared checkout were not
  touched.
- **36 files with conflicts.** Where both sides added, both were kept. Upstream moved the render pass, draw and
  barrier state of `exec.c` into structs (`ps`, `drw`, `barr`, `dmemo`; `exec/internal.h`): the VR code now uses them
  (multiview's `pass_mv` stays its own). The texture copies moved to `exec_copy.c`: multiview's per-eye layers are
  carried there. Frame generation now makes up to 3 frames (`gens[]`): the VR headless frame checks `ngen`, and the
  right eye's HUD-less copy is `fg_image(5)`.
- **The new Configuration and F1 menu** (SWMM+'s look, a sidebar): the VR page is a sidebar page on the start
  screen (id 16: Achievements took 13); in game it stays the game's Options > VR. The name and version are BOTW VR's
  (`ui_wordmark` draws `APP_NAME` in text in VR builds), Help opens docs/vr/SETUP.md, "Keep open while playing"
  works with the new Play button, the no-Vulkan banner is drawn over the new layout. Long option values still shrink
  and are cut instead of covering the label (ported to the new row drawing).
- **Turned off in VR** (the classes B above), each with a switch for testing:
  - the game's Options and Achievements open the game's own screen (its VR page), not the F1 menu
    (`SAVAGEWIND_GAME_OPTIONS_SCREEN=0`: the F1 menu);
  - frame generation (`SAVAGEWIND_VR_FG=1`: as Video says);
  - ray tracing and its presets: not offered (`SAVAGEWIND_RT=1`: on); its rows say why ("off in VR", in the 13
    languages) instead of "your graphics card doesn't support ray tracing";
  - F5's 30 fps cap: F5 does nothing in the headset.
- **Added:** a "Mods in VR" row on the Mods page (in the 13 menu languages), and the README's bug section asks to
  turn mods off first.
- **The F1 menu's VRAM estimate counts the headset:** the scene at the eye pictures' size for two eyes, the
  swapchains' images, no frame generation, and VR Performance mode's draw distance and SMAA.
- `runtime/launch_flags_table.c` regenerated (`tools/gen_launch_flags.py`: it was already stale on `main`).

Validation (2026-11-29, this PC: RTX 3090, fake_xr):
- x86_64 build (runtime and the game code generated again with Beta 1's generator) and the x86_64 AppImage; the
  runtime's C sources compile for aarch64 (zig); the Windows build is CI's only (windows.yml, vr-release.yml).
- Unit tests: 40 of 49 groups pass; the other 9 fail the same way on the tree before the merge (libraries, game files
  or Windows headers this PC lacks). `test_bind_capture` fixed for Beta 1's console key (upstream's test still said F12).
- Regression suite, every mode: 24 of 25 passed at first, **25 of 25** after the two test fixes below (headset fps
  then Stereo 132, Multiview 170, Mono 255); headset fps Stereo 126 (main 122), Multiview 169 (169), Mono 258 (246).
  `body-walk-stereo` failed 2 times in 3 full suites (one capture at 13.5 and 15.2 %, limit 12). Not a regression:
  6 alternating runs each, main failed too (12.7 %), worst captures ~9.6 % on main and ~10.2 % on the merge. What
  differs between the eyes is the tall grass in front of Link, bending around him half a step apart; his body
  matches. The test now holds the walking captures' median to 12 % and a single capture to 18 % (the bug it guards,
  Link posed in each eye, is 19-34 % on every capture: median 22 %, still caught), checks that Link walked, and holds
  the hour at noon (two runs in 14 walked into the evening's shade, 0.6 % everywhere, and passed). Then 8 runs of 8
  passed, medians 4-8.8 %; Link posed in each eye failed, median 20.8 %.
  `stamina-wheel` failed once on sunlit grass counted as the wheel's green: it now takes the pictures' median box.
- Found: a completed save's achievement rewards (~17 chests in front of Link) came every test run, as each copies its
  save afresh, and took Multiview from 167 to 122 headset fps. The test harnesses now set
  `SAVAGEWIND_NO_ACH_REWARDS=1` (new, achievements_rewards.c). A player gets them once per save: with the 100% save,
  ~17 chests in front of Link the first time it loads.

Left for the owner: a play test in the Quest 3, and the Windows and Steam Frame builds (CI).

Still to look at from the C list: Potato's dynamic resolution per eye, dithered
cascades in stereo, DLAA per eye, the second bindings with the motion controls, SWMM+ finding BOTW VR's folder.

## BetterVR

Last reviewed: 1.0.2 (07abe22, 2026-11-21). What is ported and what is still missing is kept in
[BETTERVR-GAP.md](BETTERVR-GAP.md) and the BVR rows of [FEATURES.md](FEATURES.md); this page only records the version.
Nothing newer than 1.0.2 on 2026-11-29.

## SWMM+

Last reviewed: v1.0.1 (2026-11-28). Not integrated: Savage Wind's Configuration installs it from Beta 1 on. To check
once Beta 1 is merged: that it finds BOTW VR's folder and binary, that the mods it deploys load in VR, and which mods
are known to break VR (camera, HUD and player model mods). Its issues are where mod bugs go; BOTW VR's own issues get
VR bugs only.
