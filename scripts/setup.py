#!/usr/bin/env python3
"""SwitchRecomp setup: extract your own Switch dump (NSP + prod.keys) into the game folder.

Run by RecompLauncher as the prepare step (see recomplauncher.json), or by hand:
  python3 setup.py --game=game.nsp --keys=prod.keys [--titlekeys=title.keys] --dest=<install dir>

Uses the hactool binary sitting next to this file (tools/hactool[.exe]). Nothing is
downloaded; your dump never leaves your machine."""
import argparse, glob, os, struct, subprocess, sys

def _out_name():
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, "..", "game.config"), os.path.join(os.getcwd(), "game.config")):
        try:
            for ln in open(cand):
                if ln.startswith("OUT_NAME="):
                    return ln.strip().split("=", 1)[1].strip().strip('"')
        except OSError:
            pass
    return "YourGame"   # edit game.config (OUT_NAME) for your game

OUT_NAME = _out_name()

def load_keys(path):
    keys = {}
    for ln in open(path):
        ln = ln.strip()
        if "=" in ln:
            k, v = [x.strip() for x in ln.split("=", 1)]
            keys[k] = v
    return keys

def aes_ecb_dec(key_hex, data):
    r = subprocess.run(["openssl", "enc", "-aes-128-ecb", "-d", "-K", key_hex[:32], "-nopad"],
                       input=data, capture_output=True)
    return r.stdout if r.returncode == 0 else None

def pfs0_files(nsp):
    d = open(nsp, "rb").read(0x10000)
    magic, count, strsz, _ = struct.unpack("<4sIII", d[:16])
    if magic != b"PFS0":
        raise SystemExit("not an NSP (PFS0): %s" % nsp)
    hdr = 16 + count * 24 + strsz
    out = []
    for i in range(count):
        off, size, noff, _r = struct.unpack_from("<QQII", d, 16 + i * 24)
        name = d[16 + count * 24 + noff:d.index(b"\0", 16 + count * 24 + noff)].decode()
        out.append((name, hdr + off, size))
    return out

def content_candidates(nsp, prodkeys, titlekeys):
    keys = load_keys(prodkeys)
    files = pfs0_files(nsp)
    tiks = [(n, o, s) for (n, o, s) in files if n.endswith(".tik")]
    if not tiks:
        return []
    raw = open(nsp, "rb"); raw.seek(tiks[0][1]); tik = raw.read(tiks[0][2]); raw.close()
    rights = tik[0x2A0:0x2B0]
    if titlekeys and os.path.isfile(titlekeys):
        for ln in open(titlekeys):
            ln = ln.strip()
            if "=" in ln:
                k, v = [x.strip() for x in ln.split("=", 1)]
                if k.lower() == rights.hex():
                    return [v.lower()]
    if tik[4:20] != b"\xff" * 16:
        return []
    block = tik[0x180:0x190]
    gen = rights[15]
    revs = ([gen - 1] if gen >= 1 else []) + list(range(16))
    out, seen = [], set()
    for rev in revs:
        if rev in seen: continue
        seen.add(rev)
        tk = keys.get("titlekek_%02x" % rev)
        if not tk: continue
        dec = aes_ecb_dec(tk, block)
        if dec and len(dec) == 16:
            out.append(dec.hex())
    return out

def find_data_dir(dest):
    cands = []
    for pat in ("*.app/Contents/MacOS/" + OUT_NAME, OUT_NAME + ".exe", OUT_NAME):
        cands += glob.glob(os.path.join(dest, pat))
    for exe in cands:
        if os.path.isfile(exe):
            return os.path.join(os.path.dirname(exe), OUT_NAME + "_data")
    return os.path.join(dest, OUT_NAME + "_data")

def run(cmd):
    print("+ " + " ".join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stdout[-2000:] + r.stderr[-2000:])
        raise SystemExit("command failed: %s" % cmd[0])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True, help="your .nsp dump")
    ap.add_argument("--keys", required=True, help="your prod.keys")
    ap.add_argument("--titlekeys")
    ap.add_argument("--dest", required=True, help="install dir (where the game exe is)")
    ap.add_argument("--progress-lines", action="store_true", help="accepted for RecompLauncher, progress is printed either way")
    a = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    hactool = None
    for cand in ("hactool.exe", "hactool"):
        p = os.path.join(here, cand)
        if os.path.isfile(p):
            hactool = p; break
    if not hactool:
        raise SystemExit("hactool not found next to setup.py (tools/)")

    work = os.path.join(a.dest, ".setup-work")
    os.makedirs(work, exist_ok=True)
    # filtered keys for old hactool (drop over-long entries)
    keys_f = os.path.join(work, "prod.keys")
    out = []
    for ln in open(a.keys):
        ln = ln.strip()
        if "=" in ln:
            k, v = [x.strip() for x in ln.split("=", 1)]
            if len(v) in (32, 64): out.append("%s = %s" % (k, v))
    open(keys_f, "w").write("\n".join(out) + "\n")

    print("unpacking NSP...", flush=True)
    run([hactool, "-t", "pfs0", "-k", keys_f, "-x", "--pfs0dir=" + work, a.game])
    ncas = sorted(glob.glob(os.path.join(work, "*.nca")), key=os.path.getsize, reverse=True)
    if not ncas:
        raise SystemExit("no NCA found in the NSP")
    prog = ncas[0]
    ctrl = None
    for f in ncas:
        r = subprocess.run([hactool, "-k", keys_f, "-i", f], capture_output=True, text=True)
        if "Content Type:" in r.stdout and "Control" in r.stdout.split("Content Type:")[1].splitlines()[0]:
            ctrl = f

    datadir = find_data_dir(a.dest)
    os.makedirs(datadir, exist_ok=True)   # hactool creates leaf dirs but not missing parents
    exefs = os.path.join(datadir, "exefs")
    romfs = os.path.join(datadir, "romfs")
    cands = content_candidates(a.game, a.keys, a.titlekeys)
    if not cands:
        raise SystemExit("could not derive the content key (need prod.keys with titlekek entries, or a title.keys with this game's rights id)")
    ok = False
    for cand in cands:
        print("extracting your game (this takes a moment)...", flush=True)
        r = subprocess.run([hactool, "-k", keys_f, "--contentkey=" + cand,
                            "--exefsdir=" + exefs, "--romfsdir=" + romfs, prog],
                           capture_output=True, text=True)
        if os.path.isfile(os.path.join(exefs, "main")):
            ok = True; break
    if not ok:
        raise SystemExit("extraction failed (wrong keys? not this game's NSP?)")
    if ctrl:
        r = subprocess.run([hactool, "-k", keys_f, "--romfsdir=" + os.path.join(datadir, "control"), ctrl],
                           capture_output=True, text=True)
        for name in ("control.nacp", "icon_AmericanEnglish.dat"):
            src = os.path.join(datadir, "control", name)
            if os.path.isfile(src):
                os.replace(src, os.path.join(datadir, name))
    import shutil
    shutil.rmtree(work, ignore_errors=True)   # the unpacked NCAs are ~200 MB; the game data stays
    print("done: your game is in %s" % datadir, flush=True)

if __name__ == "__main__":
    main()
