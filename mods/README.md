# Mods

Drop loose RomFS mod packs in `mods/` next to the game executable, or in
`<game>_data/mods/`. Each subfolder of `mods/` is one pack mirroring the romfs
root (e.g. `mods/mypack/gamedata_files/pc/HUD/somefile.tp` replaces that file;
files dropped directly in `mods/` apply as one pack, lowest priority). Packs
apply in folder-name order, later packs win on the same path. Requires your own
copy of the original files to modify — originals stay in `<game>_data/romfs`.

Set `mods=0` in `<game>.ini` [Mods] to disable.
