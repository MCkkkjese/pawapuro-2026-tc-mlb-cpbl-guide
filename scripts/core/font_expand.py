"""UNCDFONT 正確擴充（實況野球 2026）

UNCDFONT 結構（payload 從 'UNCDFONT' 起算，位移皆相對於它）：
  +0   'UNCDFONT'
  +8   u32=1,  +12 u32=0xFFFFFFFF
  +16  cnt（記錄數）   +20 w   +24 h   +28 u32(0xC04，不隨字數變，原樣保留)
  +32  records[cnt] × 12B： (cp, bitmap_off, mode)        ← 依 cp 遞增
  之後 extra 區塊：
        u32 n, u32 8, n 筆 (sjis, unicode)×8B，再接 k 筆 IVS (type=2, base_cp, vs_cp)×12B
  之後才是位圖（每字 w*h/2 bytes，4bpp）

關鍵規則（逆向 2024 中文版字庫 + 原版得到）：
  * 「特殊記錄」cp = 0x80000000 | (該 IVS 條目在 payload 內的位移)。它排在其基底字（IVS 條目的 base_cp）那筆之後。
    → 記錄表變長 (delta = 新增數 × 12) 時，IVS 條目整體後移 delta，特殊記錄的 cp 必須 += delta，
      且它們必須留在「基底字之後」的位置，不能照 cp 數值排到最後。
  * 所有非 0 的 bitmap_off 都要 += delta；新字位圖附在最後。
"""
import struct


def expand_payload(uf: bytes, add_chars, render):
    """uf = 'UNCDFONT' payload；render(ch)->bytes(slot)；回傳新 payload"""
    cnt, w, h = struct.unpack_from("<III", uf, 16)
    slot = (w * h) // 2
    recs = [list(struct.unpack_from("<III", uf, 32 + k * 12)) for k in range(cnt)]
    tbl_end = 32 + cnt * 12
    n_sjis, stride = struct.unpack_from("<II", uf, tbl_end)
    assert stride == 8
    ivs_off = tbl_end + 8 + n_sjis * 8
    first_bmp = min(r[1] for r in recs if r[1])
    k_ivs = (first_bmp - ivs_off) // 12
    assert ivs_off + k_ivs * 12 == first_bmp, "IVS 區塊大小不吻合"
    ivs = [struct.unpack_from("<III", uf, ivs_off + i * 12) for i in range(k_ivs)]

    delta = len(add_chars) * 12
    # 1) 區分一般記錄 / 特殊記錄；特殊記錄記住它的基底字
    normal, specials = [], {}
    for r in recs:
        if r[0] & 0x80000000:
            idx = ((r[0] & 0x7FFFFFFF) - ivs_off)
            assert idx % 12 == 0 and 0 <= idx // 12 < k_ivs, f"特殊記錄指標不在 IVS 區: {hex(r[0])}"
            base = ivs[idx // 12][1]
            specials.setdefault(base, []).append([r[0] + delta, r[1], r[2]])
        else:
            normal.append(r)
    # 2) bitmap 位移 += delta
    for r in normal:
        if r[1]:
            r[1] += delta
    for lst in specials.values():
        for r in lst:
            if r[1]:
                r[1] += delta
    # 3) 新字：位圖附在尾端
    old_bmp = uf[first_bmp:]
    base_new = first_bmp + delta + len(old_bmp)
    new_bmps = bytearray()
    have = {r[0] for r in normal}
    for i, ch in enumerate(add_chars):
        assert ord(ch) not in have
        new_bmps += render(ch)
        normal.append([ord(ch), base_new + i * slot, w << 8])
    normal.sort(key=lambda r: r[0])
    # 4) 特殊記錄放回基底字之後
    out = []
    for r in normal:
        out.append(r)
        for sp in specials.pop(r[0], []):
            out.append(sp)
    assert not specials, f"特殊記錄找不到基底字: {list(specials)}"
    assert len(out) == cnt + len(add_chars)
    hdr = bytearray(uf[:32])
    struct.pack_into("<I", hdr, 16, len(out))
    tbl = bytearray()
    for cp, o, m in out:
        tbl += struct.pack("<III", cp, o, m)
    extra = uf[tbl_end:first_bmp]          # sjis 表 + IVS 條目（內容不變，只是整體後移 delta）
    return bytes(hdr) + bytes(tbl) + extra + old_bmp + bytes(new_bmps)


def selfcheck(old: bytes, new: bytes, add_chars):
    """驗證：舊字位圖逐字不變、特殊記錄指標指到正確的 IVS 條目、記錄表依 base 排序"""
    cnt0, w, h = struct.unpack_from("<III", old, 16)
    cnt1 = struct.unpack_from("<I", new, 16)[0]
    slot = (w * h) // 2
    assert cnt1 == cnt0 + len(add_chars)
    r0 = {struct.unpack_from("<III", old, 32 + k * 12)[0]: struct.unpack_from("<III", old, 32 + k * 12) for k in range(cnt0)}
    r1 = [struct.unpack_from("<III", new, 32 + k * 12) for k in range(cnt1)]
    tbl_end1 = 32 + cnt1 * 12
    n, _ = struct.unpack_from("<II", new, tbl_end1)
    ivs_off1 = tbl_end1 + 8 + n * 8
    for cp, o, m in r1:
        if cp & 0x80000000:
            i = ((cp & 0x7FFFFFFF) - ivs_off1) // 12
            assert 0 <= i < 4 and ((cp & 0x7FFFFFFF) - ivs_off1) % 12 == 0, f"bad special {hex(cp)}"
        elif cp in r0 and r0[cp][1]:
            assert old[r0[cp][1]:r0[cp][1] + slot] == new[o:o + slot], f"glyph {cp:#x} changed"
    reg = [c for c, _, _ in r1 if not c & 0x80000000]
    assert reg == sorted(reg), "一般記錄未遞增"
    return True


# ---------------------------------------------------------------------------
# CHK 容器（FNTL / FNTS / FNTM … 串成的 chunk 鏈）重組
#   chunk 結構： [0x20 header] [payload]，header +0x10 名稱(8B) +0x18 next_rel +0x1C payload_end
#   payload_end = 0x20 + len(payload) + 1，next_rel = align16(payload_end) + 16
#   （next chunk 的 header 前 16 byte 是填充 'ff cc…'，包含在 next_rel 內）
#   CHK 總長在第 0 個 header 的 +0x0C
def _walk(body):
    chunks = []
    pos = 0
    while True:
        hdr = bytearray(body[pos:pos + 0x20])
        nxt, pe = struct.unpack_from("<II", hdr, 0x18)
        if nxt == 0:
            chunks.append(dict(hdr=hdr, payload=body[pos + 0x20:], fill=b"", last=True))
            return chunks
        plen = pe - 0x20 - 1
        payload = body[pos + 0x20: pos + 0x20 + plen]
        fill = body[pos + 0x20 + plen: pos + nxt]       # payload 之後到下一個 chunk 之前（含下個 header 的前 16B）
        chunks.append(dict(hdr=hdr, payload=payload, fill=fill, last=False))
        pos += nxt


def rebuild(body, add_by_width=None, render=None):
    """add_by_width: {w: [chars]}；render(ch, w, h)->bytes。add 為空 → 必須與原檔逐位元組相同（自我檢查用）"""
    chunks = _walk(body)
    out = bytearray()
    for i, c in enumerate(chunks):
        pay = c["payload"]
        if not c["last"] and pay.startswith(b"UNCDFONT") and add_by_width:
            cnt, w, h = struct.unpack_from("<III", pay, 16)
            chars = add_by_width.get(w, [])
            if chars:
                pay = expand_payload(pay, chars, lambda ch, w=w, h=h: render(ch, w, h))
        hdr = c["hdr"]
        if c["last"]:
            out += hdr + pay
            continue
        pe = 0x20 + len(pay) + 1
        nxt = ((pe + 15) // 16) * 16 + 16
        struct.pack_into("<II", hdr, 0x18, nxt, pe)
        fill_len = nxt - 0x20 - len(pay)
        fill = c["fill"]
        # 原填充通常是 0x00 + 末尾 16B 的 'ff cc…'；長度改變時保留「末 16B」樣式，其餘補 0
        tail = fill[-16:] if len(fill) >= 16 else b"\xff" + b"\xcc" * 15
        new_fill = b"\x00" * (fill_len - 16) + tail if fill_len >= 16 else fill[:fill_len]
        out += hdr + pay + new_fill
    struct.pack_into("<I", out, 0x0C, len(out))
    return bytes(out)
