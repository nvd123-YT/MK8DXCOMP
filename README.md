# SWITCH-RECOMP — template for static Switch game recompilations

Turn a Nintendo Switch game you own into a native macOS / Windows / Linux build,
using [Switch2RECOMP](https://github.com/nvd123-YT/Switch2RECOMP) (branch
`feat/macos-remeat` of the MZ Labs SwitchRecomp fork, AGPLv3 — see `engine/NOTICE.txt`,
credit stays). This repo is the reusable template: copy it, point it at your
dump, ship per-OS releases. (For the ready-made Super Meat Boy build, see
[ReMeat](https://github.com/nvd123-YT/ReMeat) — this template's first instance.)

**You need your own dump of the game.** No game files, keys or firmware are in this
repo or its releases. Releases carry the recompiled code + runtime; your copy's
data (romfs) is extracted from your NSP at install time.

## Make it yours (5 minutes)

1. **Copy this repo** (GitHub "Use this template", or fork/clone) and rename it.
2. **Edit `game.config`**: `GAME_NAME`, `OUT_NAME` (exe/file prefix, no spaces),
   `TITLE_ID`, `LAUNCHER_NAME`, `LAUNCHER_REPO`.
3. **Edit `recomplauncher.json`**: name/repo and every `YourGame` placeholder
   (start programs, ini/data paths) to match `OUT_NAME` / `LAUNCHER_NAME`.
4. **Extract your dump**: `scripts/extract.sh <your.nsp> <prod.keys> [title.keys]`
   → `game/` (needs hactool, built from source by the script; openssl + python3).
5. **Optional game-specific defaults** in `scripts/build.sh`'s ini seeding block
   (control remaps like `arrows_stick=1` / `keymap=LShift:9`, `forced_vsync=1`
   for frame-timing-sensitive games). The runtime rewrites the ini on first
   start but preserves loaded values, so seeded defaults stick.
6. **Build + package**:
   ```sh
   scripts/build.sh macos     # or linux / win64
   scripts/package-mac.sh     # or package-linux.sh / package-win.sh
   # everything at once (maintainer machine with all toolchains):
   scripts/build-all.sh
   ```
   macOS needs SDL2 (`brew install sdl2`, or `SDL2_PREFIX=...`); Linux needs
   gcc + SDL2/X11 dev; Windows needs mingw-w64 (or a Windows box with gcc).

## Install (players) — RecompLauncher

1. Install [RecompLauncher](https://recomplauncher.com).
2. Add this repo, give it your game's `.nsp` and your `prod.keys` (shared).
   It extracts your dump into the game folder on first setup (Python 3 on PATH).
3. Play. Settings (resolution, aspect, VSync, mods, emulator saves, …) are in
   the launcher, or in the game's `.ini` / the bundled launcher's Options page.

Or manually: download a release, extract your `romfs/` (see above) into
`<Out>_data/romfs` next to the executable, run it.

## The bundled launcher

Every release also carries `SwitchRecomp-launcher-*` (macOS `.app`, Windows zip,
Linux tarball): the upstream SwitchRecomp GUI tool with its SDL libraries,
fonts, runtime and engine sources bundled, built by CI for all three OSes.
Its HOME menu lists every recompiled game in its `games/` folder; each game's
Options page exposes all runtime settings (console mode, resolution, VSync,
aspect, mods, emulator saves/mods, rewind, …) and can recompile games from
extracted dumps. Drop a finished game build into `games/` and it appears.

## CI & pre-building full packages

Public CI can never contain the dump, so hosted CI builds the engine runtimes,
the launcher bundles and hactool for every OS, and full game packages only
when a checkout has `game/`. To pre-build full packages in CI, point the repo
variables `SWITCHRECOMP_MACOS_RUNNER` / `SWITCHRECOMP_LINUX_RUNNER` at self-hosted runners
that have `game/` in the workspace (checkout keeps untracked files), then push
a `v*` tag — the release job attaches everything.

## Features (engine-level, every game built from this template)

- **macOS / Windows / Linux** builds; OpenGL (4.1 on macOS, 4.3+ elsewhere)
- **Upscaling**: `resolution=` 0.25x–8x internal scale (live), dynamic resolution
- **Widescreen**: `aspect=keep|fill|stretch`
- **Mods**: loose RomFS packs in `mods/` next to the game and in `<Out>_data/mods/`
- **Emulator saves & mods**: borrow your Eden/Ryujinx account save until the
  game has its own (`emu_saves`), and apply RomFS mods from your emulator mod
  folders (`emu_mods`)
- **Save states**: F9/F10 + rewind ring (Shift+F10), `states/` next to the game
- **Input remaps**: `arrows_stick`, `keymap=Name:bit,...` in the ini; gamepad + keyboard

## License

The engine is AGPLv3 with MZ Labs' additional terms (see `engine/LICENSE.txt` and
`engine/NOTICE.txt` — forks keep the credit and the startup screen). This repo's
own scripts/config are AGPLv3 too. The games built from this template belong to
their respective owners; this is an unofficial fan template for owners of the
originals, not affiliated with them.
