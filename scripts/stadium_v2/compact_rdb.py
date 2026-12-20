# 壓縮 mod 的 RES10.RDB：只保留 RDI 仍指向的資料（RDB 超過 8 GiB 遊戲會去找 RES20 而當機）
import os, sys, struct, shutil, time
sys.path.insert(0, "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/libs")
import rdblib
D = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
HERE = os.path.dirname(os.path.abspath(__file__))
rdi_p, rdb_p, new_p = (os.path.join(D, x) for x in ("RES00.RDI", "RES10.RDB", "RES10.RDB.new"))
bk = os.path.join(HERE, "backup_mod_" + time.strftime("%Y%m%d_%H%M%S") + "_precompact"); os.makedirs(bk); shutil.copy2(rdi_p, bk)
import glob
PREFIX = 846125056  # base_mod RES10.RDB（原版＋先前 mod），原樣保留
SRC_RDI = sys.argv[1] if len(sys.argv) > 1 else rdi_p
SRC_RDB = sys.argv[2] if len(sys.argv) > 2 else rdb_p
dec = bytearray(rdblib.crypt_bytes(open(SRC_RDI, "rb").read(), rdblib.RDI_KEY))
flag3, fcnt = struct.unpack_from("<II", dec, 12); t2 = struct.unpack_from("<I", dec, 36)[0]
noo = 48 + (16 if flag3 == 2 else 8); no = struct.unpack_from(f"<{fcnt}I", dec, noo)
eo = noo + fcnt * 4; nb = eo + fcnt * 9 + t2 * 8
names = [dec[nb + o:dec.index(b"\0", nb + o)].decode() for o in no]
B = rdblib.RES10_SECTOR_BASE
ents = [(i, *struct.unpack_from("<IIB", dec, eo + i * 9)) for i in range(fcnt)]
live = sorted([e for e in ents if e[1] >= B + PREFIX // 0x200], key=lambda e: e[1])
print("live RES10 entries", len(live), "flags", set(e[3] for e in live))
moved = {}
with open(SRC_RDB, "rb") as f, open(new_p, "wb") as g:
    with open(SRC_RDB, "rb") as h:
        left = PREFIX
        while left:
            b = h.read(min(left, 64 << 20)); g.write(b); left -= len(b)
    for i, val, dsz, flg in live:
        if val in moved:
            struct.pack_into("<I", dec, eo + i * 9, moved[val]); continue
        k = rdblib.RDI_KEY ^ rdblib.generate_key(names[i])
        f.seek((val - B) * 0x200); raw = f.read(32)
        csz = struct.unpack_from("<I", rdblib.crypt_bytes(raw, k), 0x18)[0]
        tot = 32 + csz; tot += (-tot) % 4
        f.seek((val - B) * 0x200); blob = f.read(tot)
        cur = g.tell(); assert cur % 0x200 == 0
        ls = cur // 0x200
        # header 內的 local sector 欄位也要改（在加密的 header 0x1C）
        dh = bytearray(rdblib.crypt_bytes(blob[:32], k))
        hdr_ls = struct.unpack_from("<I", dh, 0x1C)[0]
        if hdr_ls == val - B:
            struct.pack_into("<I", dh, 0x1C, ls)
            # 加密是逐位元組 XOR 流？重新加密整個 slot 以保險
            plain = bytearray(rdblib.crypt_bytes(blob, k)); plain[:32] = dh
            blob = rdblib.crypt_bytes(bytes(plain), k)
        g.write(blob); g.write(b"\0" * ((-len(blob)) % 0x200))
        moved[val] = B + ls
        struct.pack_into("<I", dec, eo + i * 9, B + ls)
    size = g.tell()
assert size < 0x1000000 * 0x200
print("new RDB", size / 1e9, "GB")
open(rdi_p + ".tmp", "wb").write(rdblib.crypt_bytes(bytes(dec), rdblib.RDI_KEY))
if SRC_RDB == rdb_p: os.replace(rdb_p, os.path.join(D, "RES10.RDB.old_uncompacted"))
os.replace(new_p, rdb_p); os.replace(rdi_p + ".tmp", rdi_p)
# 回讀驗證：每個 live 條目可解並解壓
import zlib
dec2 = rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY); bad = 0
with open(rdb_p, "rb") as f:
    for i, *_ in live:
        val, dsz, flg = struct.unpack_from("<IIB", dec2, eo + i * 9)
        k = rdblib.RDI_KEY ^ rdblib.generate_key(names[i]); f.seek((val - B) * 0x200)
        csz = struct.unpack_from("<I", rdblib.crypt_bytes(f.read(32), k), 0x18)[0]
        f.seek((val - B) * 0x200); tot = 32 + csz; tot += (-tot) % 4
        s = rdblib.crypt_bytes(f.read(tot), k)[32:32 + csz]
        body = zlib.decompress(s) if flg == 0x20 else s
        if len(body) != dsz and ((len(body) + 3) & ~3) != dsz: bad += 1
print("verify bad", bad, "of", len(live))
