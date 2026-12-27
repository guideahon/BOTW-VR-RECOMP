# Upstreams to watch

*En español: [UPSTREAMS.es.md](UPSTREAMS.es.md)*

BOTW VR is built on other people's projects. This page lists each one, the last version of it reviewed here, how to
check it for news, and what was taken from it or deliberately left out. Review it after each upstream release, and at
least once a week while the upstreams release often. Update the "Last reviewed" line and the tables every time.

| Upstream | What it is to BOTW VR | Last reviewed |
|---|---|---|
| [Savage Wind](https://github.com/Revivedx/SavageWindRecomp) | the recomp this fork is built on (git remote `upstream`) | **0.7.0-beta.1** (tag `v0.7.0-beta.1`, 9e6b1d6, 2026-11-28), and **0.7.1** (tag `v0.7.1-beta.1`, 28ddccb, 2026-12-09), plus `test` to **3bdeeaa** (2026-12-14), reviewed 2026-12-14; **merged into `main` to 3bdeeaa on 2026-12-15** (branch `merge-sw-3bdeeaa`), then to **5ea9bbe** the same day (12 more commits, branch `try-upstream-test`); **0.7.2** (tag `v0.7.2-beta.1`, a1dbf05, 2026-12-21) and `test` to **a50cc99** (2026-12-23) reviewed 2026-12-23, not merged |
| [BetterVR](https://github.com/Crementif/BotW-BetterVR) | Cemu's Wii U VR mod; the reference for the VR behaviour ([BETTERVR-GAP.md](BETTERVR-GAP.md)) | **1.0.3** (59f6193, 2026-12-19), reviewed 2026-12-23 |
| [SWMM+](https://github.com/Revivedx/SWMMPlus) | Savage Wind's mod manager (BNP, Wii U to Switch and 1.6.0 to 1.9.0 ports) | **v1.4.1** (2026-12-23), reviewed 2026-12-23, not integrated |

## How to check

```bash
# Savage Wind: new tags and what the test branch holds for the next release
git fetch upstream --tags
git tag -l 'v*' | sort -V | tail -3
git log --oneline --no-merges <last reviewed tag>..upstream/test
gh release view -R Revivedx/SavageWindRecomp            # the release notes; CHANGELOG.md has the full list
git merge-tree --write-tree --name-only main upstream/test   # trial merge with no worktree: the files with conflicts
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

## Savage Wind test merged (0.7.1 and 0.7.2's batches 1-5, 2026-12-10, branch `merge-beta1`)

`upstream/test` at 1a7f10e (89 commits after Beta 1) merged into `merge-beta1`, after `main` (2026.12.10.1 and what
came after it) was merged into it. 37 files with conflicts:
- **Versions:** Savage Wind's `SW_VERSION` (with its nightly suffix) beside BOTW VR's `APP_VERSION`; the logs' product
  line names both.
- **Updates:** BOTW VR keeps its own releases (`uc_pick_vr_release`, its own key): Savage Wind's Stable / Nightly
  channel row is not drawn in VR builds, and `nightly.yml` runs only in Savage Wind's repository (its own guard).
- **The VR page** on the start screen moved from id 16 to 40 (16 is Save History now).
- **Post images:** GTAO took 36-37; VR's are now 38 (the HUD apart), 39-46 (TAA's right eye), 47 (the eye with the HUD
  on it), 48-50 (Colour vision).
- **Use old UI** (Savage Wind's setting) joined with VR's: the game's own Options screen in the headset, as before.
- **Ray tracing's rows** keep saying it is off in VR (the start screen's and the F1 menu's new rows).
- **The present** takes NVIDIA Reflex's frame id (`backend_present_frame`); VR's eye replays pass 0.
- **Occlusion queries (found here):** Savage Wind 0.7.1 reports the sun as seen (1) with Lens flare off, since 0 kept
  enemies from chasing (#1361). VR hid the flare by zeroing every query, which is very likely the "animals and enemies
  freeze a few metres away" report (2026-11-24): now only the sun's, reported as 1.
- Kept from both: the debug frame (`dframe`) and upstream's `dumpframe`; the fragment shader logs; the HUD crops
  through `hud_out`; GTAO (`finer_ao`) in the post passes next to Snapdragon GSR; the software Vulkan retry and the
  video driver's log line.

## Savage Wind test after Beta 1 (to 6a26579, 2026-11-30), triage

Source: `git log v0.7.0-beta.1..upstream/test` (9 commits, 2026-11-29/30; the rolling `nightly` tag is 6a26579, no
new release tag). Beta 1 itself is merged on branch `merge-beta1` (3df2cd8, built on the checkout's work at the
time), not on `main` and not released. A trial merge of `upstream/test` into `merge-beta1` (throwaway worktree under
build/vr, 2026-11-30) gave **25 files with conflicts**: Makefile, README.md, main.c, control_settings.c,
launch_flags_table.c, device.c, game_options.mm, launcher.mm, menu.mm, the 13 `i18n/*.inc`, tools/game_sites.py and
tools/linux/appimage.sh, package.sh (the last two from the nightly / update channel work).

| Item | Class | Note for VR |
|---|---|---|
| Sun shadow cascades are the game's own again: Beta 1's dither left a grid of dots (fd3665d, #1246 #1253 #1267 #1282) | **A** | settles Beta 1's "dithered cascades" C row: the dither is gone |
| Old options screen crash scrolling Video > Advanced (f82879c, #1299) | **A** | the VR page lives in the game's own Options screen, which BOTW VR keeps; this is that screen |
| Intel: shader global memory by address past the storage buffer limit (a64ddaf, #1307) | **A** | sand, pinwheels and waterfalls broken on Intel's Windows driver |
| Savage presets no longer turn on Fixed high LOD; Savage actors at High's 1.15 (a64ddaf, e6c051f, #1311) | **A** | the actor pop-in it caused is worse in VR; settles Beta 1's Fixed high LOD C row (off) |
| Setup records the pipeline a driver died in and skips it next time (6a26579) | **A** | check it also covers the VR stereo/multiview pipelines in precompile.c |
| Master Mode New Game starts again (#1259); Korok seed hints from TitleBG.pack (#1248 #1292); LDC.64 Korok pinwheels (#1245) | **A** | game-side, VR-neutral |
| Achievements: off by default (settings v6), rewards follow IsGet, wait 10 s and for cutscenes/loading (#1272 #1323 #1336) | **A** | brings achievements' risk down; nothing VR-specific |
| CJK glyph eviction (#1264), Fast/Instant text speed (#1234), runes without cooldown (#1225), Discord place names at runtime (#1328) | **A** | |
| Log names who closed the game and the start step before a window (#1271 #1281) | **A** | useful for VR start failures (OpenXR runtime missing) |
| Issue forms send mod-only problems to SWMM+ | **A** | copy the idea into BOTW VR's issue forms, with our own wording |
| CI: docker/setup-qemu-action v4 (#1310) | **A** | if BOTW VR's aarch64 (Steam Frame) CI uses qemu-user-static, it has the same breakage on newer runners |
| Nightly builds and a Stable / Nightly update channel, `SAVAGEWIND_UPDATE_CHANNEL` (d6a33ae, daa08dd) | **B, harmful** | BOTW VR has its own releases (alpha-YYYY.MM.DD.N) and its own updater: SW Update must never offer Savage Wind's nightly or keys to a BOTW VR build. Keep the channel row hidden or pointed at BOTW VR's releases; conflicts in appimage.sh, package.sh, launcher.mm |
| Right stick menu debounce (#1235), Controls page rows (#1221), Steam Controller 2026 motion (#1273), Steam Deck motion under Steam Input (#1289) | **C** | hle/input.c and hle/motion.c are where VR's controllers feed the gamepad state: check motion from a Steam Input pad does not fight the headset's controllers, and the debounce does not eat VR menu input |
| The nine PRs of 6a26579 (game patches regenerated) | **C** | regenerated patches can move the sites BOTW VR hooks (tools/patches.py, game_sites.py conflict): run tools/vr/regress.py after merging |
| Configuration: Use old UI switch, folding sections, action buttons (#1252) | **C** | conflicts with BOTW VR's start screen and Configuration changes (VR rows, version, AppImage banner) |
| Linux DLSS, Wayland HDR10, NixOS package (#1191) | **C** / **B** | Linux DLSS: test per eye like DLAA; HDR10 on the desktop is B (the headset has its own swapchain); NixOS neutral |
| Ray tracing on AMD: push ranges, late reflections' sets, arena holes, fault naming (fd3665d, 92b2c7a, 25ea15f, 6a26579, f82879c) | **B** | ray tracing is off in VR (3df2cd8); take it along with the merge for the flat mode |
| Doubled rune wheel background on windows wider than 16:9 (#1305) | **B** | flat ultrawide only |
| macOS in RecompLauncher (#1265) | **B** | no OpenXR on macOS |

**Recommendation (waiting for the owner's OK):** these are fixes on top of Beta 1 that `merge-beta1` does not have
yet, and some (options crash, Intel memory, shadow dots, LOD pop-in) matter in VR. Merge `upstream/test` (or the next
tag, if Savage Wind cuts a Beta 2 soon) into `merge-beta1` before that branch goes to `main`, so the first BOTW VR
release on Beta 1 does not ship known Beta 1 bugs; in the same branch, keep the update channel away from Savage
Wind's nightly. Then the steps of the Beta 1 plan (builds on three platforms, regress.py, a route in the Quest 3).

## Savage Wind test after the 2026-12-10 merge (to 3bdeeaa, 2026-12-14), triage

Source: `git log 1a7f10e..upstream/test` (34 commits, 2026-12-10/14, 201 files, about +39,000 lines), reviewed
2026-12-14. Savage Wind cut **0.7.1 (`v0.7.1-beta.1`, 2026-12-09)** on its `main`; its changes are already in
`merge-beta1` through `test` (1a7f10e), only the two FAQ commits on `main` are not. No new tag since; the rolling
`nightly` is 0.7.1-beta.1-nightly.202612141149 (the local `nightly` tag is stale: `git fetch` refuses to move it, harmless).
A trial merge of `upstream/test` into `merge-beta1` (throwaway worktree under build/vr, removed) gives **24 files with
conflicts**: README.md, docs/third-party.md, the two issue templates, runtime/main.c, settings.c, fnprof.c,
launch_flags_table.c, nvn/output_scale.c, nvn/vulkan/exec.c and the 14 `i18n/*.inc`.

| Item | Class | Note for VR |
|---|---|---|
| Event and dialogue frame drops: the CPU no longer waits for exposure reads (29442f9, #1595) | **A, first** | a drop when a dialogue opens or the camera turns is worst in a headset; check the VR eye passes do not read exposure on their own |
| Hard drives: no stop while a file is read, game code read ahead at start (29442f9, #1580) | **A** | stutters in VR |
| Intel: the pipeline cache is never copied while a pipeline is made, setup retries (358de91, #1502); footprints no longer black (f321846) | **A** | |
| Shrines with an HD pack no longer load forever (3bdeeaa, SWMMPlus #16); a mod's pack entry left behind no longer crashes the start (d33d94c, SWMMPlus #20) | **A** | |
| Setup: lists damaged and extra files (29442f9), takes the game from a NUP file (238b029), Place for the game files on another disk with links in extracted/ (81022c3, e61fad0) | **A** | the game folder now comes from `rt_game_dir`: every VR path that builds "extracted" itself must use it too (grep runtime/vr, tools/vr, the AppImage scripts); check SWMM+ still finds BOTW VR's install through the links |
| Gameplay > Skip fast travel animation (9843a3c, #1263) | **A** | a comfort win in VR (no long fade in the headset); check the VR loading view |
| No Master Mode regeneration, Bloom strength 0-200 %, Master Mode emblem with its HUD option, quick replace fixes, game options set in F1 survive a load (#1652) | **A** | Bloom strength: lower bloom may read better per eye; game-side otherwise |
| Achievement notices show with no overlay open (d8b4cff) | **A** | the notice must reach the VR HUD panel |
| FSR 3 pyramids in 32-bit floats (d3d8dbf), FSR keeps its context for a smaller scene (092208e) | **A** | upscalers in VR are still a C per eye; harmless fixes |
| Windows: controllers without DirectInput (04550f4) | **A** | |
| Issue forms send enhancement requests to Discussions (ca8e8e6) | **A** (idea) | conflicts in our issue templates: keep BOTW VR's, copy the idea with our wording |
| Pipeline seed records for MoltenVK and Mali (9492b3e) | **A** | check the stereo/multiview variants are seeded the same way |
| **Mirrored world** (57e2900, #1459): the finished scene flipped after TAA/upscalers/FG, sticks, motion and stereo sound swapped | **B, harmful** | flipping each eye's picture swaps the parallax (the world goes inside out) and fights the head pose and the VR controllers. Must not be offered in VR (hide the row, force off, like ray tracing) |
| Tilink Beats radio (f81fc13, experimental, Windows media session) | **B** | off by default; VR-neutral, not worth testing |
| 32:9 window presets, TAA/FSR3/DLSS/XeSS world camera at 32:9 (3bdeeaa, #1244), 16:10/4:3 flicker, wide windows' speech bubbles, HUD at edges shops, Windows monitor HDR profile, Steam Deck driver calls | **B** | flat window shapes; check the TAA camera change does not touch VR's per-eye TAA (`fg`/TAA right eye post images 39-46) |
| Sharper text: layout text captures at the window's resolution (eedd053, 358de91) | **C** | in VR the scale must follow the HUD panel's size, not the flat window's height (RS_MAP's scale) |
| Code mods: `exefs/subsdk*` modules translated and hooked into the game (d33d94c), `SAVAGEWIND_NO_CODE_MODS` | **C** | a code mod can hook the same sites as the VR code; consider forcing it off in VR or a warning on the Mods page; the regression suite should run with it off |
| Draw distance: room for every placed object, Savage at 1.5x (3bdeeaa, #1556) | **C** | costs CPU/GPU twice in Stereo; measure with regress.py, VR Performance mode may need its own factor |
| Simple buttons page (9843a3c), Controls page marks, motion aim tilt drift (d62450f), shrine sticks off the gyro (358de91) | **C** | hle/input.c and hle/motion.c again: the VR controllers must not be remapped or fought by them |
| exec.c split: descriptor sets to exec_desc.c (09f6e40), guest memory to exec_memory.c (a1c9dc7) | **C** | refactors under the VR render code: the conflict in exec.c; rerun every mode of regress.py |
| Ray tracing image lifetime (29442f9, #1686) | **B** | RT is off in VR; take it for the flat mode |

**Done 2026-12-15, later:** `upstream/test` to 5ea9bbe (12 more commits: crashes on AMD, Intel and fast travel, shader
precompiling without stutter, Steam Deck optimisations - render thread, dispatcher, game code generator -, code
patches .pchtxt/.ips, settings search, Equip Set) merged, 9 conflicts: our VR flags beside `-DSW_RUNTIME`, the
fnprof dispatch hook beside the dispatcher's tail calls, the VR instance and device creation with RADV's forced shading
rate dropped and `scalar_block`, foveated rendering beside the cascade clears, the multiview program keys beside
`lean`, Snapdragon GSR beside FSR 1's single sharpening, the live launcher's loop with the precompile timing, the VR
page beside Search (the VR page's rows searchable on the start screen). The game code regenerated (clang crashed at
-j32 on three generated files: memory; -j12 built them).

**Done 2026-12-15 (the owner's OK):** `upstream/test` to 3bdeeaa merged (branch `merge-sw-3bdeeaa`, into `main`).
The 25 conflicted files: BOTW VR's issue templates and README kept; settings and the 14 translations take both sides;
fnprof's VR probes moved onto the new profile/hooks flags; main.c takes `rt_game_dir`; device.c's foveation with the
new pipeline gate; exec.c: `cbuf_info` moved to exec_desc.c, the eyes' constant buffers are now a hook it asks first
(`vk_exec_cbuf_vr`), Mirrored world's post images moved from 38-44 to 51-57 (VR uses 38-50) and its frame generation
images to 6/7. In VR: **Mirrored world off and its row hidden** (`rt_mirror()` false in VR; every reader of the setting
asks it; `test_vr_mirror_off.py`, in the suite: without the block both eyes came out flipped); Configuration's live
play passes `rt_game_dir`; a code mod loaded in VR gets a note in the log (they stay allowed), and the suite runs with
`SAVAGEWIND_NO_CODE_MODS=1`. The sharper text captures are at the window's size, which in VR is the eye's (1374x1440):
`menu-text` checks it. The flat build linked again (a VR call without its `#ifdef`, since 2026-12-11). Unit tests: the
same 47 of 58 Makefile targets pass before and after (the other 11 fail to link on `main` too).

## Savage Wind 0.7.2 and test after the 2026-12-15 merge (to a50cc99, 2026-12-23), triage

Source: `git log 5ea9bbe..upstream/test` (25 commits, 2026-12-15/23, 340 files, about +49,600 / -4,000 lines), the
notes of **0.7.2 (`v0.7.2-beta.1`, a1dbf05 on upstream's `main`, 2026-12-21)** and its CHANGELOG.md, reviewed
2026-12-23. Most of 0.7.2's list (Mirrored world, Tilink Beats, settings search, code mods, save history, Reflex, draw
distance...) was already in `main` through the 2026-12-15 merges and is triaged above. This table covers only what came
after 5ea9bbe: 0.7.2's last batches (to c03c909) and two big commits for 0.7.3 (6c34eec, a50cc99, 2026-12-23).
A trial merge (`git merge-tree main upstream/test`, no worktree) gives **30 files with conflicts**: README.md,
docs/third-party.md, the bug report template, Makefile, runtime/main.c, settings.h, control_settings.c, hle/input.c,
pc_cursor.c, services/fs.c, launch_flags_table.c, nvn/glyphs.c, nvn/vulkan/device.c, nvn/vulkan/exec.c,
ui/launcher.mm, tools/gen_collectibles.py, tools/patches.py and the 13 `i18n/*.inc`. The rolling `nightly` is
0.7.2-beta.1-nightly.202612231220 (the local `nightly` tag is still stale, harmless).

| Item | Class | Note for VR |
|---|---|---|
| The frame rate lost since 0.7.2 with DLSS, FSR 3, XeSS and TAA, back (6c34eec, #1859) | **A, first** | if the loss came in before 5ea9bbe it is in `main` now, and VR's per-eye TAA pays it twice: compare regress.py's headset fps before and after |
| The game's memory shared with the GPU before the game writes there (f2ae7b4, #1644): on Windows the import lost writes made at that moment | **A, first** | a random corruption on Windows, the main VR platform |
| Game code build on Apple Silicon and **ARM Linux** (a50cc99, #1867, #1878); Steam Deck build 26 to 15 min (d4b1a22, #1771); faster "Reading the game code"; the build leaves more of the PC to other programs | **A, first for ARM** | the Steam Frame build is aarch64 Linux: check the fix against our zig/aarch64 build |
| Crashes: Linux at start (a50cc99, #1865), Magnesis (#1829), Intel HD/UHD and AMD shader setup (cbe2bba, d4b1a22), XeSS/FSR device loss (#1749, #1763), threads that cannot start (a4500b8), quitting with DLSS on Linux and through Steam's fossilize layer (70af4ba, 007696b, #1808) | **A** | the Linux start crash and the clean quit matter for the AppImage and the Steam Frame |
| PCs with 8 GB of RAM, long loading at high frame rates (#1812), one logical processor per core on Windows (#1803), shader caches read in one pass from a hard drive | **A** | VR always runs at 72-120 fps: the high frame rate loading fix applies |
| Water reflections of thin lights, sharpening dots, render scale over 100 % averaged per pixel (#1765, #1720); motion vectors: still trees keep their own (#1785), distant trees' motion (a50cc99) | **A** | shimmer and pop-in show more in each eye; the motion vectors feed VR's per-eye TAA too |
| Motion aiming at any frame rate (#1856), DualSense gyro over a stalling Bluetooth link (f85d3e2), small right-stick tilts aim again (#1772) | **C** | hle/motion.c and input.c: must not touch the VR controllers' path; run `test_gyro` and the VR input tests |
| **Buttons moved to an Xbox layout** and its fixes (a50cc99, #1874 #1829 #1868), face buttons (#1835), Back + Start (#1831), Durability button (#1838), adaptive triggers, DualSense haptics (#1676) | **C, risk** | bindings.c and input.c again (conflict): VR's motion controls write the gamepad state; a moved layout must not swap the VR gestures' buttons (A/B, X/Y). If it does, force the Nintendo layout in VR, like Mirrored world |
| **Play straight from a NUP file** (6c34eec, #424 #1165 #1557); extracted files to a NUP and back in Configuration (a50cc99); SWMM+ 1.4.0 follows it | **C, risk** | services/fs.c conflicts with VR; any path in runtime/vr, tools/vr or the AppImage scripts that reads `extracted/` itself breaks with a NUP game: it must go through the game file layer (`rt_game_dir`). Test with the 100 % save |
| Volumetric fog, Debanding (6c34eec) | **C** | fog: cost per eye, and whether it is screen-space (may differ between eyes); Debanding probably helps the headset's dark scenes |
| 40 fps, custom window size, fourteen screen filters in place of CRT screen (6c34eec, a50cc99) | **B** | 40 fps in a headset sickens (hide it in VR, like F5's cap); window size and screen filters are for the flat window and must not reach the eyes |
| Outlines around enemies and items (#1379), up to 200 light beacons (#1729), interactive map (#1308), the compendium's pictures (#638), shrines with any sensor target (#1669), enemies that chase farther (#1374), Armor look, **Skip cutscenes**, accessibility, cheats, map hints, achievements, Voice and Sound effects volumes | **A** | game-side, all off by default; outlines are a post pass: check both eyes match. Skip cutscenes is a comfort win in VR |
| Sun contact shadows fix (#1840), warp effect (#1850), Death Mountain (#1852), Dako Tah's chains at 75-110 fps (#1864) | **A** | contact shadows are screen-space: look per eye |
| Frame generation's pace and Link's box in the motion vectors (f85d3e2, `SAVAGEWIND_VK_FG_GATE`) | **B** | frame generation is off in VR; only an exec.c conflict |
| Screens taller than 16:9 (#1839), window changes (#1849), Steam Deck stutters | **B** | flat window only |
| My Music radio station (#1842), achievements reported to RecompLauncher | **B** | VR-neutral, off by default |
| A `[perf]` line in the log every 10 s: loads, clocks, temperatures, memory, frame time split (ddda5d0, 70af4ba) | **A** | useful in VR players' logs |
| Some ideas from TotK Recomp (MIT), written anew | note | docs/third-party.md conflict: keep both lists |

**Merged 2026-12-24** to **8ddd0b7** (`upstream/test` that day: also "Broken shapes in the sky on AMD Linux, arrows at
high frame rates, faster champion recharge and quick menus"), branch `merge-sw-8ddd0b7`. The 30 conflicts kept both
sides; the points worth knowing:
- Post images: Savage Wind's new 45-60 (surroundings cube, debanding, volumetric fog, screen filters, outlines) moved to
  58-73, past VR's 38-57 (`POST_IMAGES` 74, runtime/nvn/vulkan/exec.c).
- The HUD-less copy is now a draw (Savage Wind's sRGB rounding fix) for a one-layer image; Multiview's two-layer image
  is still blitted, both eyes alike.
- `vkCreateDevice` stays VR's `vr_vk_create_device` (a second plain one, left by the merge, made the runtime refuse
  the session: `launcher-first` caught it), with Savage Wind's exit hook after it.
- The live configuration's game process starts at normal priority (`plat_spawn`'s new `background` argument false).
- Unit tests: all 77 targets pass. regress.py `--quick`: 37 of 40 on the first run; `colour-in-headset` and
  `eyes-stereo` passed on a rerun (a world change between shots, one capture missed); `improvised-weapons` (the Torch)
  failed on both, a fault of the test: the grip of each 40 s round takes the weapon out or puts it away, and the boot's
  length chose which round was measured (the Torch read -1, put away). test_vr_swing_hits.py now measures a round that
  leaves the weapon in the hand; it passes on the merged build and on `main` before it.

**Merged 2026-12-27** to **bcb17bc** (0.7.3), branch `merge-sw-073`: see [DEVLOG.md](DEVLOG.md).

**Merged 2026-12-25** to **b418bd1** (FSR 4, quick menus with the mouse, thin lines in TAA), same branch. One conflict, the
generated launch options table. Its light TAA's image of the last 8 lumas: one per eye (74 the right eye's, `POST_IMAGES`
75). Unit tests 77 of 77; the whole suite 69 of 69 (2026-12-26).

## BetterVR

Last reviewed: 1.0.2 (07abe22, 2026-11-21). What is ported and what is still missing is kept in
[BETTERVR-GAP.md](BETTERVR-GAP.md) and the BVR rows of [FEATURES.md](FEATURES.md); this page only records the version.
Nothing newer than 1.0.2 on 2026-11-30 nor on 2026-12-14 (latest commit still 07abe22); no candidate rows for BETTERVR-GAP.md.

Reviewed 2026-12-23: **1.0.3** (59f6193, released 2026-12-19, "Fog, flurry rushes and fire"). Candidate rows for
BETTERVR-GAP.md (not added yet: each needs a look at FEATURES.md and the headset first, as several may not happen in the
native build):
- **Particles and far fog face the player's position in the world**, not the head's rotation (every particle gets a new
  shader). Here: a fire's flames stay upright with the head tilted 45 degrees (fake_xr, 2026-12-26), and at dawn in four places the picture tilted 45 degrees is as near the level one as two level ones are to each other; the far fog does not go by the head's turn either (one frame's two eyes turned 20 degrees apart, 2026-12-27, case `canted-stereo`).
- ~~**Cel-shading differs between the eyes** because exposure is measured per eye~~: not in Multiview, the default (one game
  frame a pair, each exposure target read back once for both eyes, `SAVAGEWIND_LOG_EXPOSURE=1`, 2026-12-25). In
  Stereo the eyes' light is within 0.4% of each other in still scenes at 6 and 12 h (case `canted-stereo`, 2026-12-27); not measured as the light changes.
- ~~Crash in Magnesis or Stasis when the aimed object goes away~~: Savage Wind's fix (#1829) is in since b418bd1; an iron box
  taken away while Magnesis held it, aimed at it, or Stasis had it stopped: the game plays on (2026-12-27, cases `rune-gone-*`).
- ~~The world moving with the head inside a Divine Beast~~: done 2026-12-26, our own: the land outside's cameras left alone, the eye still as the head turns (case `world-still`).
- ~~**Flurry rush by swinging the sword** (a gesture)~~: done 2026-12-25, our own implementation (A11).
- ~~Shadow cascades blended, so the line between them stays put when the head tilts~~: Savage Wind's own blend (#1282), on by
  default, is in the shaders Stereo and Multiview draw with (the log says so in both, 2026-12-26); not looked at tilting.
- ~~The (X) 3D guide shows held items and a long-held equipment slot~~ (2026-12-27: the item's picture, with a hand over its slot; X stays the map); ~~a new bow crosshair~~ (ours has its own arc, or one dot, and no cross of the game's) and ~~a **3D arrow counter** by the
  bow hand~~ (2026-12-26, H15).
- ~~The weapon/rune quick selection shows the 3D world (time still frozen) and the HUD stays put while looking around~~
  (2026-12-26, H14: a still of it, as the game draws none).
- ~~Bow back on the shoulder brings back the sword and shield~~ (2026-12-25, G15); parry a bit more forgiving in first person
  (2026-12-26: the raised hand's guard parries too, which it never did; the shove's own thresholds as they were).
- ~~Scope and Camera rune open where you look~~ (2026-12-26, P12), ~~and the inventory and map open from them~~ (the game
  already did; the Camera's X is its album, a page from the map; case `camera-rune`, P17).
- ~~Horse: the camera turns again while sitting in first person~~ (it does here, standing and walking, case `ride-swim`); climbing: ~~Link's body lower and further back~~ (not needed: the eye is at
  his own, and ahead, up and along the wall nothing of him is in view, `test_vr_climb.py --shots`, 2026-12-27).
- ~~Shop menus no longer freeze the world~~ (ours are on the virtual screen, case `shop`); ~~movies and subtitles no longer
  cut off~~ (whole here: a memory matches its file edge to edge, 2026-12-27, case `memory`); ~~a smoothing option for recording~~
  (O27, 2026-12-27).
Not for VR: the multiplayer mod and MK8DX VR announced in the same notes.

## SWMM+

Last reviewed: v1.0.3 (2026-11-29). v1.0.2: mods of plain game files install again, packaged mods over 4 GiB open,
File > Install mod folder… (Steam Deck), `swmm maphd` (a sharper world map from the player's own files, command line).
v1.0.3: packages of ~20 GB open on Windows (HD texture packs), the mod browser lists alternate download sources, File >
Install from link…. All on SWMM+'s side: nothing to change in BOTW VR (**C** until integrated; `maphd` may help the map
on the VR panel). Not integrated: Savage Wind's Configuration installs it from Beta 1 on. To check
once Beta 1 is merged: that it finds BOTW VR's folder and binary, that the mods it deploys load in VR, and which mods
are known to break VR (camera, HUD and player model mods). Its issues are where mod bugs go; BOTW VR's own issues get
VR bugs only.

Reviewed 2026-12-14 up to **v1.2.0** (2026-12-13):

| Version | What | Class | Note for VR |
|---|---|---|---|
| v1.0.4 | keeps Savage Wind's button icons over a mod's; updates itself | **C** | the button icons are drawn on the VR HUD panel too |
| v1.0.5 | LUTs page; **game data folder in Settings** (finds a portable AppImage's `.AppImage.home`); notice for mods with code patches | **A** (folder) | the folder setting is how SWMM+ can find BOTW VR's data: check it with BOTW VR's AppImage (its own home name) |
| v1.1.0 | SWMM 0.2.6's Wii U converter (models, animations, sounds, Havok, effects...); LUT folders, own LUTs; load order numbers shared with the Configuration | **C** | converted models and physics are where VR bodies/hands may break: in the "Mods in VR" note |
| v1.1.1 | no temp leftovers, faster texture conversion, `swmm controllers` (button UI mods), clashes view, modpacks, **crash helper** (reads the game's log), save backups, compatibility page | **C** | the crash helper reads Savage Wind's log name and path: check it for BOTW VR's |
| v1.1.2 | 1.6.0 mods' effect and sound link tables brought to 1.9.0 (Navi crash, #17) | **A** | fewer start crashes with mods; nothing to change here |
| v1.1.3 | uninstalling no longer closes SWMM+ | **B** | SWMM+ only |
| v1.1.4 | **mods with code** (`exefs/subsdk9`, needs Savage Wind's code mods, d33d94c); fix for the size table entry crash (#20) | **C** | see the code mods row above: a code mod in VR is untested and may hook VR's sites |
| v1.2.0 | Character editor: own hero, seven races, custom hair models, as a mod | **C** | changes the player's model: in VR the body/hands and first-person hiding (head, hair) must be checked; list it under mods that may break VR |

Reviewed 2026-12-23 up to **v1.4.1** (2026-12-23):

| Version | What | Class | Note for VR |
|---|---|---|---|
| v1.3.0 | mods with `.pchtxt` / `.ips` code patches install with them (needs Savage Wind's 0.7.1 nightly of 2026-12-15 or newer); compatibility page, Switch / Wii U filter; custom character neck gap | **C** | code patches change the game's code like code mods: same note (untested in VR, may hit VR's hook sites) |
| v1.3.1 | removed mods no longer leave their memory sizes behind (#26) | **A** | ~300 MB back; VR needs the memory |
| v1.3.2 | the custom character wears other mods' outfits; long hair in one piece | **C** | player model: the first-person hiding (head, hair) in VR |
| v1.3.3 | the same merge whatever the mod order (#30); Wii U effects copied under a new name (#29); profile change errors (#26) | **B** | SWMM+ only |
| v1.4.0 | **reads the game from a NUP file** like Savage Wind after 0.7.2 | **C** | only matters once BOTW VR takes the NUP code (see the row above) |
| v1.4.1 | a mod's items get at least the game's own memory size (#33) | **A** | fewer loading screen crashes with mods; nothing to change here |
