# ReMeat — Super Meat Boy (Switch) recompiled

A static recompilation of Super Meat Boy for macOS, Windows and Linux, built on
[Switch2RECOMP](https://github.com/nvd123-YT/Switch2RECOMP) (branch `feat/macos-remeat`
of the MZ Labs SwitchRecomp fork, AGPLv3 — see `engine/NOTICE.txt`, credit stays).

**You need your own dump of the game.** No game files, keys or firmware are in this
repo or its releases. The releases carry the recompiled code + runtime; your copy's
data (romfs) is extracted from your NSP at install time.

## Install (RecompLauncher, recommended)

1. Install [RecompLauncher](https://recomplauncher.com).
2. Add ReMeat, give it your `Super Meat Boy [01004F8006A78000] [v0].nsp` and your
   `prod.keys` (shared). It extracts your dump into the game folder on first setup.
   Python 3 must be on PATH for the setup step.
3. Play.

Or manually: download a release zip/tarball, put your extracted `romfs/` (see below)
next to the executable in `<Out>_data/romfs`, run it.

## Build it yourself

```sh
git clone --recurse-submodules https://github.com/nvd123-YT/ReMeat.git
cd ReMeat
scripts/extract.sh ~/ROMS/switch/"Super Meat Boy [01004F8006A78000] [v0].nsp" ~/ROMS/switch/prod.keys
scripts/build.sh macos     # or linux / win64
scripts/package-mac.sh     # or package-linux.sh / package-win.sh
```

`extract.sh` builds hactool from source, unpacks the NSP and derives the content
key from its (scene) ticket. Requirements: macOS needs SDL2 (`brew install sdl2`
or `SDL2_PREFIX=...`); Linux needs gcc + SDL2/X11 dev (`sudo apt install
build-essential libsdl2-dev libx11-dev libgl-dev`); Windows needs mingw-w64.

## Controls

| Game | Keyboard | Controller |
|---|---|---|
| Left stick | Arrows (or WASD) | Left stick |
| Jump (A) | Space or X | A (bottom) |
| Run / slide (RT=ZR) | Left Shift (or 3) | RT/ZR |
| Dash etc. (B) | Z | B (right) |
| Menu (+) | Enter | + |

Full map in the in-game `SuperMeatBoy.ini` (rewritten on every start). Remappable
there: `arrows_stick=1` and `keymap=LShift:9` (Name:bit) ship enabled for Meat Boy.

Keys in game: F1 help, F3 screenshot, F4 FPS limit, F5 trace, F9 save state,
F10 load state, Shift+F10 rewind step, F11 fullscreen, Esc quit.

## Features

- **macOS / Windows / Linux** builds; OpenGL (4.1 on macOS, 4.3+ elsewhere)
- **Upscaling**: `resolution=` 0.25x–8x internal scale (live), dynamic resolution
- **Widescreen**: `aspect=keep|fill|stretch` (fill covers ultrawide, crops edges)
- **Mods**: loose RomFS packs in `mods/` next to the game and in `<Out>_data/mods/`
  (each subfolder mirrors the romfs root, later packs win; `mods=0` disables)
- **Emulator saves & mods**: with `emu_saves=1`, if the game has no save yet it uses your
  Eden/Ryujinx account save for this title (Ryujinx is found through its
  `bis/system/save/.../imkvdb.arc` index; same files, progress carries over both ways).
  With `emu_mods=1`, RomFS mods from your Ryujinx (`mods/contents/<title id>/<mod>/romfs`
  and sdcard atmosphere mods) and Eden (`load/<title id>/<mod>/romfs`) folders apply too,
  below the `mods/` folders in priority. `emu_saves=eden|ryujinx|0` forces one or disables.
- **Save states**: F9/F10 states in `states/` next to the game, plus a rewind ring
  (Shift+F10 steps back). See the runtime's own notes in `engine/runtime/savestate.c`
  for the v1 limits (handles/sessions aren't part of a state).
- **Launchers**: `recomplauncher.json` at the release root for RecompLauncher, and the
  bundled SwitchRecomp tool (`SwitchRecomp-launcher-*` in releases: tool binary + its SDL
  libraries + fonts + runtime + engine sources, so its per-game Options page — console
  mode, resolution, VSync, aspect, mods, emulator saves/mods, rewind — and its Recompile
  button all work out of the box). CI packages it for all three OSes.

## Template: make another Switch recomp

1. Copy this repo (or use it as a GitHub template), rename the remote.
2. Edit `game.config` (`OUT_NAME`, `TITLE_ID`, `EXTRACTED_DIR`).
3. `git submodule update --remote engine` to pin the engine fork branch you want.
4. `scripts/extract.sh <your.nsp> <prod.keys>`, adjust control keys in
   `SuperMeatBoy.ini`-equivalent defaults (the runtime rewrites the .ini on first
   run; bake your choices into `scripts/build.sh` post-step or ship a starter .ini).
5. Update `recomplauncher.json` (name/repo/inputs) and the README. CI builds the
   runtime for all three OSes; full game packages build when `game/` is present
   (locally via `scripts/build-all.sh`, or from a private workflow artifact).

**Pre-building full game packages in CI**: public CI can never hold the dump, so
point the repo vars `REMEAT_MACOS_RUNNER` / `REMEAT_LINUX_RUNNER` at self-hosted
runners (labels) that have `game/` in the workspace (checkout keeps untracked
files). Push a `v*` tag and the release job attaches the full packages plus the
launcher bundles. Without them, hosted CI builds runtimes + launchers only.

## License

The engine is AGPLv3 with MZ Labs' additional terms (see `engine/LICENSE.txt` and
`engine/NOTICE.txt` — forks keep the credit and the startup screen). This repo's
own scripts/config are AGPLv3 too. Super Meat Boy is © Team Meat / Blitworks;
this is a fan recompilation for owners of the original, not affiliated with them.
