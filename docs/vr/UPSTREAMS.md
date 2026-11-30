# Upstreams to watch

*En español: [UPSTREAMS.es.md](UPSTREAMS.es.md)*

BOTW VR is built on other people's projects. This page lists each one, the last version of it reviewed here, how to
check it for news, and what was taken from it or deliberately left out. Review it after each upstream release, and at
least once a week while the upstreams release often. Update the "Last reviewed" line and the tables every time.

| Upstream | What it is to BOTW VR | Last reviewed |
|---|---|---|
| [Savage Wind](https://github.com/Revivedx/SavageWindRecomp) | the recomp this fork is built on (git remote `upstream`) | **0.7.0-beta.1** (tag `v0.7.0-beta.1`, 9e6b1d6, 2026-11-28), plus `test` to 6a26579 (2026-11-30), reviewed 2026-11-30; Beta 1 merged on branch `merge-beta1`, **not on `main` yet** |
| [BetterVR](https://github.com/Crementif/BotW-BetterVR) | Cemu's Wii U VR mod; the reference for the VR behaviour ([BETTERVR-GAP.md](BETTERVR-GAP.md)) | **1.0.2** (07abe22, 2026-11-21), checked 2026-11-30 |
| [SWMM+](https://github.com/Revivedx/SWMMPlus) | Savage Wind's mod manager (BNP, Wii U to Switch and 1.6.0 to 1.9.0 ports) | **v1.0.3** (1f9be6f, 2026-11-29), not integrated |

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

## Merge plan for Beta 1 (proposed, waiting for the owner's OK)

A trial merge of `v0.7.0-beta.1` into `main` (488913e) in a throwaway worktree (2026-11-29) gave **34 files with
conflicts, about 70 blocks**:

- `runtime/nvn/vulkan/exec.c`: 19 blocks, two big ones where both sides added code at the same place (synchronous
  stereo vs. the ray tracing spike: ~215 vs ~230 lines; the texture copies: ~257 lines on our side). Mostly "keep both".
- `runtime/ui/launcher.mm` (10), `menu.mm` (3), `game_options.mm` (3): the start screen, F1 and Options, where BOTW VR
  has its version line, its VR rows and the AppImage banner.
- `hle/input.c`, `hle/framepace.c`, `main.c`, `settings.c/.h`, `device.c`, `platform/linux.c`, `control_*.c`,
  `problem_report.c`, `Makefile`, `README.md`, `docs/third-party.md`, the test of the PC settings.
- one block in each of the 13 `runtime/ui/i18n/*.inc` (both sides added strings).

**Recommendation: a real upstream merge, not cherry-picks.** Beta 1 is two weeks of changes across the renderer, the
game code build (PGO, `-O2`, the spin loop fix that rebuilds the game code) and the UI; cherry-picking the
performance alone would still conflict in the same files, and the next upstream release would conflict again. Steps:

1. Commit (or set aside on a branch) the uncommitted work in the checkout first: it touches the same files
   (game_options.mm, launcher.mm, the i18n files, device.c). The merge waits for that.
2. On a branch `merge-beta1` in its own worktree: `git merge v0.7.0-beta.1`, resolve; keep every `SW_VR` block.
3. VR-specific changes in the same branch: in VR, the game's Options keeps its own screen (the VR page), F5's 30 fps
   cap and frame generation are off, the ray tracing presets are hidden; the Mods page notes VR risks.
4. Build (x86_64, Windows, Steam Frame aarch64), run `tools/vr/regress.py`, play a route in the Quest 3, compare
   frame times with docs/vr/PERFORMANCE.md.
5. Release as the next alpha, and record here what was merged and what was turned off.

If the full merge is turned down, the cherry-pick order would be: the AppImage CPU check (gamelib.c, game_cpu.c/h),
2a51d02 (performance), the shader precompile on stale caches, the crash fixes, the Windows HDD listing, then the HD
texture memory.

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

## BetterVR

Last reviewed: 1.0.2 (07abe22, 2026-11-21). What is ported and what is still missing is kept in
[BETTERVR-GAP.md](BETTERVR-GAP.md) and the BVR rows of [FEATURES.md](FEATURES.md); this page only records the version.
Nothing newer than 1.0.2 on 2026-11-30 (latest commit 07abe22); no candidate rows for BETTERVR-GAP.md.

## SWMM+

Last reviewed: v1.0.3 (2026-11-29). v1.0.2: mods of plain game files install again, packaged mods over 4 GiB open,
File > Install mod folder… (Steam Deck), `swmm maphd` (a sharper world map from the player's own files, command line).
v1.0.3: packages of ~20 GB open on Windows (HD texture packs), the mod browser lists alternate download sources, File >
Install from link…. All on SWMM+'s side: nothing to change in BOTW VR (**C** until integrated; `maphd` may help the map
on the VR panel). Not integrated: Savage Wind's Configuration installs it from Beta 1 on. To check
once Beta 1 is merged: that it finds BOTW VR's folder and binary, that the mods it deploys load in VR, and which mods
are known to break VR (camera, HUD and player model mods). Its issues are where mod bugs go; BOTW VR's own issues get
VR bugs only.
