#!/usr/bin/env python3
"""Pawapuro 2026-2027 RDI/RDB reader & patcher (works directly on romfs.std)."""
import os
import struct
import zlib
from array import array

ROMFS_STD = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/romfs.std"
RDI_OFF = 0x1C36EE400
RDI_SIZE = 469504
RDB0_OFF = 0x200
RDB0_SIZE = 7573791232
RDB1_OFF = 0x1C3760E00
RDB1_SIZE = 178927104
RES10_SECTOR_BASE = 0x1000000  # 0x200000000 // 0x200


def generate_key(string: str) -> int:
    table = (5, 6, 4, 5, 6, 5, 4, 5, 5, 6, 6, 5, 6, 4, 6, 4)
    root = ("data:/cdvdroot/" + string).encode("ascii")
    x18 = 0x1A7B9611A7B9611B
    x8 = -1
    w16 = 0x5C
    w0 = 0x1D
    w10 = 0
    w9 = 0
    while True:
        w12 = root[x8]
        w11 = (w12 - 0x61) & 0xFF
        w11 = (w12 - 0x20) if w11 < 0x1A else w12
        if w12 == 0x2F:
            break
        w12 = w11 & 0xFF
        if w12 == 0x5C:
            break
        w10 += 1
        w9 = (w10 * w12) + w9
        x8 -= 1
        if abs(x8) == len(root):
            break
    it = w10
    root = ("/" + string).encode("ascii")
    w12 = root[1]
    w9 += w10
    w11 = 0
    w10 = 2
    w8 = w9
    for _ in range(it):
        w14 = (w12 - 0x61) & 0xFF
        w13 = w12 & 0xFF
        if w14 < 0x1A:
            w12 -= 0x20
        if w13 == 0x2F:
            w12 = w16
        w12 = ((w12 & 0xFF) - 0x30) << w11
        w8 = (w8 + w12) & 0xFFFFFFFF
        if w10 == len(root):
            break
        w12 = table[w9 & 0xF]
        w9 += 1
        w11 = (w11 + w12) & 0xFFFFFFFF
        w12 = (w11 * x18) >> 64
        w13 = w11 - w12
        w12 = ((w12 + (w13 >> 1)) >> 4) & 0xFFFFFFFF
        w11 = (w11 - (w12 * w0)) & 0xFFFFFFFF
        w12 = root[w10]
        w10 += 1
    return w8


def keygen(key: int) -> list[int]:
    t = [0] * 64
    w27 = 0xB1AEF645
    for itr1 in range(32):
        w13 = 0
        for itr2 in range(64):
            w14 = (key + (key << 2)) & 0xFFFFFFFF
            flag = w13 == 0
            w15 = w13 - 1
            w14 = ((w14 + w27) & 0xFFFFFFFF) >> 1
            if flag:
                key = w14
                w12 = w14
            t[itr2] = (t[itr2] | (((w12 & 1) << itr1) & 0xFFFFFFFF)) & 0xFFFFFFFF
            w12 //= 2
            w13 = 30 if flag else w15
    return t


def crypt_bytes(data: bytes, key: int) -> bytes:
    """Symmetric XOR stream cipher (encrypt == decrypt). Length must be multiple of 4."""
    assert len(data) % 4 == 0, f"data len {len(data)} not multiple of 4"
    kt = keygen(key)
    arr = array("I")
    arr.frombytes(data)
    for i in range(len(arr)):
        i63 = i & 63
        kt[i63] ^= kt[(i + 3) & 63]
        arr[i] ^= kt[(i + 1) & 63]
    return arr.tobytes()


RDI_KEY = generate_key("RES00.RDI")


class RdiIndex:
    def __init__(self, romfs_path: str = ROMFS_STD):
        self.romfs_path = romfs_path
        with open(romfs_path, "rb") as f:
            f.seek(RDI_OFF)
            self.raw_enc = f.read(RDI_SIZE)
        self.dec = bytearray(crypt_bytes(self.raw_enc, RDI_KEY))
        assert self.dec[:4] == b"RDI2"
        self.flag1, self.flag2 = struct.unpack_from("<HH", self.dec, 4)
        self.fsize, self.flag3, self.fcnt, self.fcnt2 = struct.unpack_from("<4I", self.dec, 8)
        self.t2cnt = struct.unpack_from("<I", self.dec, 36)[0]
        off = 48 + (16 if self.flag3 == 2 else 8)
        self.name_offs_off = off
        self.name_offs = struct.unpack_from(f"<{self.fcnt}I", self.dec, off)
        off += self.fcnt * 4
        self.entries_off = off
        self.entries = []
        for i in range(self.fcnt):
            val, dsz, flg = struct.unpack_from("<IIB", self.dec, off + i * 9)
            self.entries.append([val, dsz, flg])
        off += self.fcnt * 9
        self.t2_off = off
        self.t2 = [struct.unpack_from("<II", self.dec, off + i * 8) for i in range(self.t2cnt)]
        off += self.t2cnt * 8
        self.names_base = off
        self.names = []
        self.name_to_idx = {}
        for i, no in enumerate(self.name_offs):
            s = self.names_base + no
            e = self.dec.index(b"\x00", s)
            nm = self.dec[s:e].decode("ascii")
            self.names.append(nm)
            self.name_to_idx[nm] = i

    def read_chk(self, name: str) -> tuple[bytes, bytes]:
        idx = self.name_to_idx[name]
        val, dsz, flg = self.entries[idx]
        assert flg in (0x00, 0x20), f"{name}: unsupported flag {hex(flg)}"
        if val >= RES10_SECTOR_BASE:
            rdb_off = RDB1_OFF + (val - RES10_SECTOR_BASE) * 0x200
        else:
            rdb_off = RDB0_OFF + val * 0x200
        with open(self.romfs_path, "rb") as f:
            f.seek(rdb_off)
            raw = f.read(dsz)
        d = crypt_bytes(raw, RDI_KEY ^ generate_key(name))
        hdr = d[:32]
        body = zlib.decompress(d[32:]) if (flg & 0x20) else d[32:]
        return hdr, body

    def build_patched_rdb1_and_rdi(self, patched_files: dict[str, bytes], out_dir: str):
        """
        Append patched CHK bodies to a copy of RES10.RDB and write updated RES00.RDI + RES10.RDB
        into out_dir (e.g. <Mod>/romfs/cdvdroot).
        """
        os.makedirs(out_dir, exist_ok=True)
        rdb1_out = os.path.join(out_dir, "RES10.RDB")
        rdi_out = os.path.join(out_dir, "RES00.RDI")

        # Copy original RES10.RDB from romfs.std
        with open(self.romfs_path, "rb") as fin, open(rdb1_out, "wb") as fout:
            fin.seek(RDB1_OFF)
            rem = RDB1_SIZE
            while rem > 0:
                chunk = fin.read(min(rem, 4 * 1024 * 1024))
                fout.write(chunk)
                rem -= len(chunk)

        new_dec = bytearray(self.dec)
        with open(rdb1_out, "r+b") as frdb:
            frdb.seek(0, os.SEEK_END)
            for name, new_body in patched_files.items():
                idx = self.name_to_idx[name]
                old_val, old_dsz, flg = self.entries[idx]
                assert flg in (0x00, 0x20), f"{name}: unsupported flag {hex(flg)}"
                # Align to 0x200 sector boundary
                cur = frdb.tell()
                pad = (0x200 - (cur % 0x200)) % 0x200
                if pad:
                    frdb.write(b"\x00" * pad)
                    cur += pad
                local_sector = cur // 0x200
                global_sector = RES10_SECTOR_BASE + local_sector

                # Read original 32-byte header
                orig_hdr, _ = self.read_chk(name)
                hdr = bytearray(orig_hdr)
                if flg == 0x20:
                    comp = zlib.compress(new_body, 9)
                    struct.pack_into("<I", hdr, 0x18, len(comp))
                    struct.pack_into("<I", hdr, 0x1C, local_sector)
                    slot = bytes(hdr) + comp
                    if len(slot) % 4:
                        slot += b"\x00" * (4 - len(slot) % 4)
                    # DEC_SIZE in RDI for flag 0x20 is decompressed body size (4-byte aligned)
                    dec_size = (len(new_body) + 3) & ~3
                else:
                    struct.pack_into("<I", hdr, 0x18, len(new_body))
                    struct.pack_into("<I", hdr, 0x1C, local_sector)
                    slot = bytes(hdr) + new_body
                    if len(slot) % 4:
                        slot += b"\x00" * (4 - len(slot) % 4)
                    # DEC_SIZE in RDI for flag 0x00 includes 32B header
                    dec_size = (len(slot) + 3) & ~3

                enc_slot = crypt_bytes(slot, RDI_KEY ^ generate_key(name))
                frdb.write(enc_slot)
                # Pad to 0x200
                rem_pad = (0x200 - (len(enc_slot) % 0x200)) % 0x200
                if rem_pad:
                    frdb.write(b"\x00" * rem_pad)

                # Update RDI entry
                ent_off = self.entries_off + idx * 9
                struct.pack_into("<IIB", new_dec, ent_off, global_sector, dec_size, flg)
                print(f"  Patched {name} -> RES10.RDB sector={hex(local_sector)} (RDI val={hex(global_sector)}) dec_size={dec_size:,d}")

        enc_rdi = crypt_bytes(bytes(new_dec), RDI_KEY)
        with open(rdi_out, "wb") as f:
            f.write(enc_rdi)
        print(f"Wrote {rdi_out} ({len(enc_rdi):,d} B) and {rdb1_out} ({os.path.getsize(rdb1_out):,d} B)")


if __name__ == "__main__":
    rdi = RdiIndex()
    in_rdb1 = [(rdi.names[i], e) for i, e in enumerate(rdi.entries) if e[2] in (0, 0x20) and e[0] >= RES10_SECTOR_BASE]
    print(f"Total entries: {rdi.fcnt}, entries in RES10.RDB (val >= 0x1000000): {len(in_rdb1)}")
    for nm, e in in_rdb1[:10]:
        print(" ", nm, hex(e[0]), e[1], hex(e[2]))
    # Verify round-trip DEC_SIZE and header fields on an existing RES10 entry and COMMON_FONT.CHK
    for nm in [in_rdb1[0][0] if in_rdb1 else "TEXT_COMMON.CHK", "COMMON_FONT.CHK", "COMMON_2D.CHK"]:
        idx = rdi.name_to_idx[nm]
        val, dsz, flg = rdi.entries[idx]
        hdr, body = rdi.read_chk(nm)
        csize, hsec = struct.unpack_from("<II", hdr, 0x18)
        comp = zlib.compress(body, 9)
        print(f"Verify {nm}: val={hex(val)} hsec={hex(hsec)} dsz={dsz} hdr_csize={csize} recomp_len={len(comp)} diff={dsz - (32 + csize)} UNCDFONT={body.count(b'UNCDFONT')}")
