# BOTW VR: where it stands

*En español: [STATUS.es.md](STATUS.es.md)*

A short summary of what is done and what is missing, as of **2026-12-10** (code to `main` 1a9c9ed, 2026-12-10; latest
release [alpha 2026.12.10.2](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.10.2), on Savage Wind 0.7.1 / 0.7.2). Every
feature, with its three checks (implemented, AI validated, validated in the headset): [FEATURES.md](FEATURES.md). What
was done day by day: [DEVLOG.md](DEVLOG.md). The upstreams and what is pending from them: [UPSTREAMS.md](UPSTREAMS.md).

**Numbers:** 203 features; 183 implemented, 160 validated by the automated tests (fake_xr, the hand simulator), 4
validated in the headset, 1 failing in the headset (O18, Multiview). The regression suite
(`tools/vr/regress.py`, [TESTING.md](TESTING.md)) has 27 cases, all passing for 2026.12.10.2 (2026-12-10, every mode).

## Where the code is

| Where | What it has | Released |
|---|---|---|
| tag `vr-2026.12.10.2` = `main` (1a9c9ed, 2026-12-10) | Savage Wind 0.7.1 / 0.7.2 underneath, the occlusion fix (frozen animals, likely), Colour vision in the headset, signed AppImages and updates installed in place, Turkish | yes: Windows, x86_64 (signed), Steam Frame aarch64 (signed) |
| tag `vr-2026.12.10.1` | 28.4 + gear while running, no mouth disc, VR loading tips, stamina wheel beside the champions, the Update fix (issue #2) | yes |
| `merge-beta1` | the branch the Savage Wind merges went through; now the same as `main` | - |

## Done 2026-11-25 to 2026-11-30

| ID | What | Checked how |
|---|---|---|
| O24 | Options > VR > Performance (on by default): Potato draw distance and SMAA in the headset only, +25-31% fps | fake_xr, every rendering mode |
| O25 | BOTW VR's own version, alpha-YYYY.MM.DD.N, on the start screen and the release files | release workflow refuses a tag that does not match |
| B12 | Stereo: moving hands at the same place in both eyes (26.2's tester: crossed hands) | `test_vr_hands_moving.py`: 3-12 samples apart -> 0 |
| P16 | Third person with the head turned: the view turned once, not twice | the view off "game + head" in 22.3% of camera updates -> 0 |
| P10 | Climbing: the eye from Link's head bone, 0.12 m off the wall (it was 0.38 m above his head) | `test_vr_climb.py` (now steers to the wall) |
| C36 | Climbing, Quest layout: A stays A, B lets go | `test_vr_gestures` |
| R08 | Multi-shot bows: every arrow along the bow | `test_vr_bow.py --others 2`; suite `bow-multishot` |
| A07 | Swings no longer play Link's attack by default ("four arms") | `test_vr_attack_arms.py`; suite `attack-no-anim` |
| B13 | Stereo: Link's body posed once a pair (walking flicker) | `test_vr_body_walk.py`: 19-34% -> 2-9%; suite `body-walk-stereo` |
| V19 | Stereo: torch light at the same place in both eyes | Kakariko at night 2.2-7.6% -> 0.5-1.2%; suite `fire-light-stereo` |
| H11 | The stamina wheel right of the champions' abilities (it covered Mipha's Grace) | `test_vr_stamina.py`; suite `stamina-wheel` |
| B14 | Worn weapons and shield no longer flicker while running | `test_vr_body_run.py`: 856-1289 frames unturned -> 0; suite `body-run-gear` |
| G13 | No guide disc at the mouth (the whistle still works) | `test_vr_slot_guide.py`; suite `no-mouth-disc` |
| H13 | VR loading tips: 16 control tips in the game's language | `test_vr_tips.py`; suite `vr-loading-tips` |
| O26 | x86_64 AppImage: software Vulkan (lavapipe) with no driver, AppImageUpdate `.zsync`, names without "Linux" | `tools/linux/test_catalog_window.sh`, `catalog-test.yml` |
| - | The regression suite: every check that ever found a bug, run before each release | `tools/vr/regress.py` (`make vr-regress`) |
| - | Savage Wind 0.7.0-beta.1 merged (branch only): frame generation, ray tracing, F5's 30 fps off in VR; VRAM estimate counts both eyes | 40 of 49 unit test groups (the 9 others fail the same before the merge), suite 25/25 |

## Performance (measured on Windows, 2026-11-25)

Ryzen 9 9950X3D, RTX 3090, fake_xr, eyes 1718x1800, 5 interleaved runs: **Stereo 98.5 headset fps, Multiview 147.5,
Mono 178.6**, all three limited by the translating thread (GPU 64-69%). Options > VR > Performance adds 25-31%.
Automatic = Stereo. Details: [PERFORMANCE.md](PERFORMANCE.md), [PERFORMANCE-PLAN.md](PERFORMANCE-PLAN.md).

## Left to fix

Bugs and pending work on what exists, in order. Each item says how to tell it is done.

### 1. Before the next release

| # | What | Why | Done when |
|---|---|---|---|
| 1.1 | ~~The in-app Update installs Savage Wind over BOTW VR~~ ([issue #2](https://github.com/guideahon/BOTW-VR-RECOMP/issues/2)): **fixed and released in [2026.12.10.1](https://github.com/guideahon/BOTW-VR-RECOMP/releases/tag/vr-2026.12.10.1), issue closed 2026-12-10.** The AppImage checks `guideahon/BOTW-VR-RECOMP` only (tags `vr-*`, its own version compared, its platform's file), and UPDATE opens the new release's page: nothing is installed. Builds up to 28.4 still have the bug: the release notes tell them not to use their Update | it broke the install (a Steam Frame tester rebuilt for ~20 min) | released; then close issue #2. Windows VR builds ship no SW Update, so they never had it |
| 1.2 | ~~`main` has unreleased work (caf6d4a)~~: **released as 2026.12.10.1** (regress 25/25, three assets) | testers are on 28.4 | `regress.py` passes, `BOTWVR_RELEASE` bumped, three assets on the release ([checklist](CHECKLIST.md)) |
| 1.3 | ~~Decide how Beta 1 reaches `main`~~: **done 2026-12-10.** Beta 1 and `upstream/test` (0.7.1, 0.7.2's batches 1-5) merged through `merge-beta1` into `main` ([UPSTREAMS.md](UPSTREAMS.md)); the nightly channel kept out of VR. Regression suite 27 of 27 on the merged build (every mode), VR unit tests pass, updater 27 of 27 | testers are still on 0.7.0-alpha's base | a release with the three builds (CI: Windows and Steam Frame not built here), a route in the Quest 3 |
| 1.4 | ~~Carry `main`'s 2026-11-30 commit into `merge-beta1`~~: **done 2026-12-10** (`main` merged into it, everything up to b56fe7a) | - | - |

### 2. Known bugs

| ID | What | State | Next step |
|---|---|---|---|
| O18 | Multiview: smoke, part of the ground and an enemy marker in one eye only; item windows stretched (headset, 2026-11-25) | experimental, off by default; fake_xr shows the eyes matching at seven places | a headset report on the current build; capture both eyes where it differs |
| B14 | Gear flickering while running: fixed and tested at fake_xr's ~200 fps, but with the 100% save's own gear the old code held at that rate: the tester's case needs the headset's rate | fix unconfirmed in the headset | headset report; or a fake_xr run capped at 90 Hz |
| H10 | Markers over enemies sit on the HUD panel, not at the enemy's depth | known, "ignore for now" in the checklist | place them in the world per eye |
| - | Animals and enemies freeze a few metres away and move only up close (headset, 2026-11-24) | **likely fixed on `merge-beta1` (2026-12-10):** VR zeroed every occlusion query to hide the sun's flare, and Savage Wind found (#1361) that a sun counted as unseen kept enemies from chasing; now only the sun's query, reported as 1, as upstream | confirm in the headset: a save in front of animals and enemies |
| - | `test_vr_climb.py`: Link's heading drifts tens of degrees between `goto`s, by a different amount each run (likely the frame rate) | the test steers around it now; cause not measured | measure the drift against the frame rate |
| - | 9 of 49 unit test groups fail on this Linux PC (libraries or files missing) | same before and after Beta 1 | run them in CI or install what they need |

### 3. To check after merging upstream ([UPSTREAMS.md](UPSTREAMS.md), class C)

- Steam Input / Steam Controller motion (hle/motion.c) does not fight the headset's controllers; the right stick menu
  debounce does not eat VR menu input.
- Regenerated game patches (6a26579) may move the sites BOTW VR hooks: `regress.py` after the merge.
- Setup's "skip the pipeline a driver died in" also covers the stereo and multiview pipelines (precompile.c).
- CI: docker/setup-qemu-action v4, if the aarch64 build uses qemu.
- SWMM+ from Beta 1's Configuration: finds BOTW VR's folder and binary; which mods break VR (camera, HUD, player
  model); issue forms send mod-only problems to SWMM+.

### 4. Waiting for the headset

199 rows have never been seen in a headset. The ones changed most recently, to try first: **B12, B13, B14, V19, P16,
P10, C36, R08, A07, H11, H13, G13, O24**, then the older list (B10, B01, V08, V18, H10, C34, G14, O10, K07). Report
by ID with `savagewind.log`. Also open: the AppImage catalog ([PR 12743](https://github.com/AppImage/appimage.github.io/pull/12743)),
its test passing since 28.3, waits for the catalog's maintainers.

## Left to implement

What is not built yet, by size. A row with an ID is in [FEATURES.md](FEATURES.md); BetterVR's are also in
[BETTERVR-GAP.md](BETTERVR-GAP.md).

### Small (days; no reverse engineering)

| ID | What | How |
|---|---|---|
| - | ~~Update installed in place, as Savage Wind does~~: **built 2026-12-10; the secret set 2026-12-10.** BOTW VR's own key (public half in `runtime/vr/botwvr_update_key.h`, private one kept by the maintainer), `vr-release.yml` signs each AppImage when the `BOTWVR_UPDATE_KEY` secret is set (and checks it is the built-in key); a release with the `.sig` is installed in place, one without opens its page | a release and an update from it in a real AppImage. Windows: SW Update in the VR zip with the same key (not done) |
| O08 | Spectator / recording view for the monitor (wider, without the HUD) | a third view (the left eye widened) drawn into the window when Options > VR > Hide the window is off. Note (2026-12-10): in play the window is not presented at all by default (`SAVAGEWIND_VR_MIRROR`, a present held by the system froze the headset), so this needs that solved first: closer to medium |
| H10 | Markers over enemies at the enemy's depth, not on the HUD panel | project each marker per eye from its world position (today: placed where the eyes' line crosses the panel, as BetterVR). Note (2026-12-10): the markers are drawn into the HUD's flat layer, so a marker at depth has to leave it (a layer or quad of its own per marker): closer to medium |
| - | Frame generation, ray tracing and F5's cap in VR (off since Beta 1) | measure each per eye; turn on only what keeps both eyes alike and gains frames |
| - | SWMM+ for BOTW VR (Beta 1's Configuration installs it) | point it at BOTW VR's folder and binary; a list of mods that break VR (camera, HUD, player model) |

### Medium (weeks; the renderer or the tests)

| ID | What | How |
|---|---|---|
| O18 | Multiview finished, then the default (Automatic) | the differences between the eyes in a headset (smoke, ground, markers, item windows), per-object motion vectors, the mixed 64x64 reflection passes; +50% fps over Stereo |
| O13 | The sun's shadows once a stereo pair (off: the right eye's came out wrong) | find what the right eye reads from the shadow pass a frame off; +3-6% fps |
| - | More speed: the translating thread is the limit in every mode (GPU 64-69%) | per-draw costs (descriptor sets 1.2 ms, prep 1.1 ms a frame); PGO against PGO; measure a slower CPU |
| O17 | Synchronous stereo (one game frame a pair, translated twice) | prototype at 79.6 fps; [SYNC_STEREO.md](SYNC_STEREO.md); only worth it if Multiview cannot be finished |
| V15 | Depth for reprojection (on by default) | retry with the OpenXR queue lock (Virtual Desktop lost the GPU with it) |
| O07 | Foveated rendering | variable rate shading inside the game's own passes (VDXR offers no `XR_FB_foveation`); only useful once GPU-bound (standalone, Steam Frame) |
| - | Automated checks for the 28 rows with no AI check yet (B07, A10, R05, I01-I03, I05, I07, H09, E05, S01-S16...; S07, V09, V17 and S02 done 2026-12-10) | fake_xr scenarios like the regression cases: throw an object, ride a horse, cook, light grass with a torch |

### Large (game code to find: reverse engineering)

| ID | What | Game code to find |
|---|---|---|
| U08 | Magnesis: spin the held object with the wrist | where the Magnesis manager (main+0x1e15f18) pushes the held body; `RigidBody::setAngularVelocity` |
| P14 | Third-person camera without collision where it gets in the way | the camera's collision step |
| P15 | The camera riding a sand seal | the sand seal riding state |
| B08 | Link's head keeps its shadow in first person | the model unit's material view flags (BetterVR 1.0.2: view option bit 4, material state 0x8000) |
| K09 | Full roomscale: Link's body moved to where you walk, with its own casts | the player's position update and a shape cast (K07, the walk stick toward the head, is the partial version) |
| C34 | Ladders exactly as BetterVR (the ladder state) | implemented by the turn's sign; check on a real ladder before going further |
| G14 | The guard aimed by the hand | probably not needed (Link turns to the view): decide after a headset check |

### Partly done, to finish

| ID | What is missing |
|---|---|
| K07 | Simple roomscale: a headset test walking into a wall; Link follows and the view comes back |
| C32, I06, O06, S12 | Validation only: Meta's Oculus runtime, gliding / climbing / swimming in a headset, Linux runtimes (SteamVR, Monado, WiVRn), the teleport |
| V18, H10, U07, C35 | the AI check covers part (see their rows) |

## Known test caveats

- VR tests need `build/vr/fake_xr.json` (`make fake-xr B=build`), or they silently run flat.
- Never run two game tests at once (they share the GPU; an orphan keeps the control port): `pgrep -af 'savagewind extracted'` first.
- Captures go under `build/vr/` on the HDD, not /tmp; tests use the 100% save `vrtest_save100`, with
  `SAVAGEWIND_NO_ACH_REWARDS=1` (otherwise ~17 achievement chests appear every run).
- After a Linux build, `build/vr/fake_xr.json` points at the `.so`: regenerate it with `make VR=1 fake-xr` on Windows.
