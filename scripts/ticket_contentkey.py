#!/usr/bin/env python3
"""Derive the content key for a titlekey-crypto program NCA from its .tik in an NSP.

Scene NSPs carry fake-signed tickets (signature all 0xFF...): the title key block
(0x180, 16 bytes) is AES-128-ECB encrypted with titlekek[rev], and for those tickets
the decrypted title key is used directly as the NCA content key.
rev comes from the rights id's last byte (key generation g -> master rev g-1, the
same workaround nstool uses). For real (signed) tickets this needs a title.keys entry:
pass --titlekeys; the decrypted title key there is then used as the content key too
(hactool wants the pre-decryption value with --titlekey, we use --contentkey).

Usage: ticket_contentkey.py NSP prod.keys [title.keys]  -> prints hex content key
"""
import subprocess, sys, struct, os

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
        raise SystemExit("not a PFS0/NSP: %s" % nsp)
    hdr = 16 + count * 24 + strsz
    out = []
    for i in range(count):
        off, size, noff, _r = struct.unpack_from("<QQII", d, 16 + i * 24)
        name = d[16 + count * 24 + noff:d.index(b"\0", 16 + count * 24 + noff)].decode()
        out.append((name, hdr + off, size))
    return out

def main():
    nsp, prodkeys = sys.argv[1], sys.argv[2]
    titlekeys = sys.argv[3] if len(sys.argv) > 3 else None
    keys = load_keys(prodkeys)
    files = pfs0_files(nsp)
    tiks = [(n, o, s) for (n, o, s) in files if n.endswith(".tik")]
    if not tiks:
        raise SystemExit("no .tik in NSP")
    raw = open(nsp, "rb"); raw.seek(tiks[0][1]); tik = raw.read(tiks[0][2]); raw.close()
    rights = tik[0x2A0:0x2B0]
    fake = tik[4:20] == b"\xff" * 16
    if titlekeys and os.path.isfile(titlekeys):
        for ln in open(titlekeys):
            ln = ln.strip()
            if "=" in ln:
                k, v = [x.strip() for x in ln.split("=", 1)]
                if k.lower() == rights.hex():
                    print(v.lower())
                    return
    if not fake:
        raise SystemExit("real signed ticket: provide a title.keys with rights id %s" % rights.hex())
    block = tik[0x180:0x190]
    gen = rights[15]
    rev_candidates = []
    if gen >= 1:
        rev_candidates.append(gen - 1)
    rev_candidates += list(range(16))
    seen = set()
    for rev in rev_candidates:
        if rev in seen:
            continue
        seen.add(rev)
        tk = keys.get("titlekek_%02x" % rev)
        if not tk:
            continue
        dec = aes_ecb_dec(tk, block)
        if dec and len(dec) == 16:
            print(dec.hex())   # gen-derived candidate first; extract.sh tries them in order

if __name__ == "__main__":
    main()
