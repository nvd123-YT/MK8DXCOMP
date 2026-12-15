# MK8DXCOMP — Mario Kart 8 Deluxe (Switch) recompiled

A static recompilation of Mario Kart 8 Deluxe **including the update (v4.0.1)
and Booster Course Pass content**, for macOS, Windows and Linux, built on
[Switch2RECOMP](https://github.com/nvd123-YT/Switch2RECOMP) (branch
`feat/macos-remeat` of the MZ Labs SwitchRecomp fork, AGPLv3 — see
`engine/NOTICE.txt`, credit stays). This is the MK8D instance of the
[SWITCH-RECOMP template](https://github.com/nvd123-YT/SWITCH-RECOMP)
(sibling: [ReMeat](https://github.com/nvd123-YT/ReMeat) for Super Meat Boy).

**You need your own dumps.** No game files, keys or firmware are in this repo
or its releases. You need three dumps: the base game, the update, and
(optionally) the Booster/Wave DLC unlocker.

## Important: use the update's code

MK8D's base (v1.0) NSOs were built with a 2017 SDK and carry no usable
`.eh_frame` headers, so the recompiler's function analyzer finds almost no
functions in them. The **update's** NSOs (v4.0.1, rebuilt with a newer SDK)
have full `.eh_frame` info (56k+ functions in `main` alone). So: extract the
base game, then **layer the update over it** (and the DLC unlocker after that).
The update exefs wins; booster tracks come from the update romfs.

## Build it yourself

```sh
git clone --recurse-submodules https://github.com/nvd123-YT/MK8DXCOMP.git
cd MK8DXCOMP
# 1. base game
scripts/extract.sh "~/ROMS/switch/Mario Kart 8 Deluxe [0100152000022000][v0].nsp" ~/ROMS/switch/prod.keys
# 2. layer the update (v4.0.1) and the Wave DLC unlocker on top
scripts/layer-update.sh "~/updates/Mario Kart 8 Deluxe [0100152000022800][v1507328][US][Up v4.0.1].nsp" ~/ROMS/switch/prod.keys
scripts/layer-update.sh "~/dlc/Mario Kart 8 Deluxe [Wave 1-6 DLC Unlocker][010015200002300x][USA][v1114112].nsp" ~/ROMS/switch/prod.keys
# 3. build + package
scripts/build.sh macos     # or linux / win64
scripts/package-mac.sh     # or package-linux.sh / package-win.sh
```

Requirements: macOS needs SDL2 (`brew install sdl2` or `SDL2_PREFIX=...`);
Linux needs gcc + SDL2/X11 dev packages; Windows needs mingw-w64.
Expect a long first compile (MK8's code is several times Meat Boy's); the
launcher's Recompile button does the same build from the extracted +
layered folder.

## Install (players) — RecompLauncher

1. Install [RecompLauncher](https://recomplauncher.com).
2. Add MK8DXCOMP, give it your **base** `.nsp` and your `prod.keys`. It
   extracts the base game on first setup. (Update/DLC layering is a build-time
   step for now — see above; the release packages ship the layered build.)

Or manually: download a release, extract your base+update romfs (above) into
`<Out>_data/romfs` next to the executable, run it.

## Features

- **macOS / Windows / Linux** builds; OpenGL (4.1 fallback path on macOS)
- **Upscaling** 0.25×–8×, dynamic resolution, **VSync on by default** (60 locked)
- **Widescreen**: `aspect=keep|fill|stretch`
- **Mods**: loose RomFS packs in `mods/`; **emulator mods** from Ryujinx/Eden
- **Emulator saves**: borrow your Ryujinx/Eden MK8D save until you have your own
- **Save states**: F9/F10 + rewind ring (Shift+F10)
- **Controls**: keyboard (WASD/arrows stick, remappable per button in the
  launcher Options or `keys=` in the ini) and any SDL gamepad
- **Launchers**: `recomplauncher.json` for RecompLauncher, and the bundled
  SwitchRecomp tool in every release (`SwitchRecomp-launcher-*`) whose
  per-game Options expose all of the above

## CI & pre-building

Hosted CI builds runtimes + launcher bundles only (it legally cannot hold the
dump). To pre-build full packages in CI, point repo vars
`REMEAT_MACOS_RUNNER` / `REMEAT_LINUX_RUNNER` at self-hosted runners with the
extracted+layered `game/` in the workspace, then tag `v*`.

## License

AGPLv3 with MZ Labs' additional terms (see `engine/LICENSE.txt` /
`engine/NOTICE.txt`). Mario Kart 8 Deluxe is © Nintendo. Unofficial fan
recompilation template for owners of the original, not affiliated with Nintendo.
