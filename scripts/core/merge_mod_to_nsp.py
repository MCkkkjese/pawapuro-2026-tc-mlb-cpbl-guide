#!/usr/bin/env python3
"""
Merge the verified CPBL_6Teams_Mod (2026 CPBL 6 teams + flags + 3D uniforms + buffed WBC Chinese Taipei
+ 陳威中 #27 175km Ω轟鳴下墜球 in Hanshin/WBC/Eikan + official CPBL 6 team names in exefs/main)
directly into ONE standalone Traditional Chinese NSP, keeping the original NSP intact as backup!
"""
import json
import os
import shutil
import struct
import subprocess
import sys

BASE_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026"
WORK_DIR = os.path.join(BASE_DIR, "work")
REPACK_EXEFS = os.path.join(BASE_DIR, "repack_exefs")
REPACK_ROMFS = os.path.join(BASE_DIR, "repack_romfs")
MOD_DIR = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/CPBL_6Teams_Mod"

HACPACK = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/tools/hacPack/hacpack"
HPKEYS = os.path.join(WORK_DIR, "hacpack.keys")
ORIG_KEYS = "/Volumes/威中Mac/Switch模擬器相關/ProdKeys資料夾/ProdKeys.-v22.5.0龍神模擬器/prod.keys"
NX_UNPACK = "/Applications/S2Arm.app/Contents/Resources/Engine/Binaries/Reader/nx_unpack"
OUT_NSP = "/Volumes/威中Mac/Switch模擬器相關/漢化遊戲/實況野球2026-2027_繁中_中職MLB30隊_真應援最終版.nsp"


def patch_exefs_with_cpbl_names(out_exefs: str):
    shutil.rmtree(out_exefs, ignore_errors=True)
    shutil.copytree(REPACK_EXEFS, out_exefs)

    main_path = os.path.join(out_exefs, "main")
    with open(main_path, "rb") as f:
        mb = bytearray(f.read())

    text_fo, text_va, _ = struct.unpack_from("<III", mb, 0x10)
    rodata_fo, rodata_va, _ = struct.unpack_from("<III", mb, 0x20)
    data_fo, data_va, _ = struct.unpack_from("<III", mb, 0x30)

    pchtxt = os.path.join(MOD_DIR, "exefs", "cpbl_teams.pchtxt")
    applied = 0
    with open(pchtxt, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("@") or line.startswith("#") or line.startswith("//"):
                continue
            parts = line.split()
            if len(parts) != 2:
                continue
            va = int(parts[0], 16)
            patch_bytes = bytes.fromhex(parts[1])
            if va >= data_va:
                fo = data_fo + (va - data_va)
            elif va >= rodata_va:
                fo = rodata_fo + (va - rodata_va)
            else:
                fo = text_fo + (va - text_va)
            mb[fo : fo + len(patch_bytes)] = patch_bytes
            applied += 1

    with open(main_path, "wb") as f:
        f.write(mb)
    print(f"Applied {applied} CPBL team-name patches directly into {main_path}!", flush=True)


def run_hacpack(exefs_dir: str, romfs_dir: str):
    pkg_dir = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/tmp_pack"
    ctl_in = os.path.join(pkg_dir, "ctl_in")
    nca_dir = os.path.join(pkg_dir, "nca")
    nsp_dir = os.path.join(pkg_dir, "nsp")
    tmp_dir = os.path.join(pkg_dir, "tmp")
    shutil.rmtree(pkg_dir, ignore_errors=True)
    for d in (ctl_in, nca_dir, nsp_dir, tmp_dir):
        os.makedirs(d, exist_ok=True)

    shutil.copy2(os.path.join(BASE_DIR, "ctl", "control.nacp"), os.path.join(ctl_in, "control.nacp"))
    shutil.copy2(os.path.join(BASE_DIR, "icon.jpg"), os.path.join(ctl_in, "icon_Japanese.dat"))

    print("Running hacPack: Control NCA...", flush=True)
    subprocess.check_call([
        HACPACK, "-k", HPKEYS, "--type", "nca", "--ncatype", "control",
        "--titleid", "01007e8023f36000", "--romfsdir", ctl_in,
        "--outdir", nca_dir, "--tempdir", tmp_dir, "--keygeneration", "1",
    ])
    ctl_nca = [os.path.join(nca_dir, x) for x in os.listdir(nca_dir) if x.endswith(".nca")][0]

    print("Running hacPack: Program NCA (10.5 GB, ~2-3 min)...", flush=True)
    subprocess.check_call([
        HACPACK, "-k", HPKEYS, "--type", "nca", "--ncatype", "program",
        "--titleid", "01007e8023f36000", "--exefsdir", exefs_dir, "--romfsdir", romfs_dir,
        "--outdir", nca_dir, "--tempdir", tmp_dir, "--keygeneration", "1",
    ])
    prog_nca = [os.path.join(nca_dir, x) for x in os.listdir(nca_dir) if x.endswith(".nca") and os.path.join(nca_dir, x) != ctl_nca][0]

    print("Running hacPack: Meta NCA...", flush=True)
    subprocess.check_call([
        HACPACK, "-k", HPKEYS, "--type", "nca", "--ncatype", "meta",
        "--titleid", "01007e8023f36000", "--titletype", "application",
        "--programnca", prog_nca, "--controlnca", ctl_nca,
        "--outdir", nca_dir, "--tempdir", tmp_dir, "--keygeneration", "1",
    ])

    print("Running hacPack: Final Standalone NSP...", flush=True)
    subprocess.check_call([
        HACPACK, "-k", HPKEYS, "--type", "nsp",
        "--titleid", "01007e8023f36000", "--ncadir", nca_dir,
        "--outdir", nsp_dir, "--tempdir", tmp_dir,
    ])

    built_nsp = os.path.join(nsp_dir, "01007e8023f36000.nsp")
    os.makedirs(os.path.dirname(OUT_NSP), exist_ok=True)
    if os.path.exists(OUT_NSP):
        os.remove(OUT_NSP)
    shutil.move(built_nsp, OUT_NSP)
    shutil.rmtree(pkg_dir, ignore_errors=True)
    print(f"FINAL INTEGRATED NSP READY: {OUT_NSP} ({os.path.getsize(OUT_NSP):,d} bytes)", flush=True)


def verify_nsp():
    vdir = os.path.join(BASE_DIR, "tmp_verify_merged")
    shutil.rmtree(vdir, ignore_errors=True)
    print("Verifying final NSP with S2Arm nx_unpack...", flush=True)
    subprocess.check_call([NX_UNPACK, ORIG_KEYS, vdir, OUT_NSP])
    print("S2Arm nx_unpack verification PASSED!", flush=True)
    with open(os.path.join(vdir, "unpack.tsv")) as f:
        print(f.read(), flush=True)
    shutil.rmtree(vdir, ignore_errors=True)


def main():
    merged_exefs = os.path.join(BASE_DIR, "tmp_merged_exefs")
    patch_exefs_with_cpbl_names(merged_exefs)

    # Temporarily swap Mod's RES00.RDI, RES10.RDB, and sound/Music_Ouen.{bnk,pck} into repack_romfs/cdvdroot, restore cleanly in finally!
    cdvd = os.path.join(REPACK_ROMFS, "cdvdroot")
    swaps = [
        (os.path.join(MOD_DIR, "romfs", "cdvdroot", "RES00.RDI"), os.path.join(cdvd, "RES00.RDI")),
        (os.path.join(MOD_DIR, "romfs", "cdvdroot", "RES10.RDB"), os.path.join(cdvd, "RES10.RDB")),
        (os.path.join(MOD_DIR, "romfs", "cdvdroot", "sound", "Music_Ouen.bnk"), os.path.join(cdvd, "sound", "Music_Ouen.bnk")),
        (os.path.join(MOD_DIR, "romfs", "cdvdroot", "sound", "Music_Ouen.pck"), os.path.join(cdvd, "sound", "Music_Ouen.pck")),
    ]
    backups = []
    for src, dst in swaps:
        if os.path.exists(src):
            bak = dst + ".pre_cpbl_bak"
            if os.path.exists(dst) and not os.path.exists(bak):
                shutil.move(dst, bak)
            backups.append((bak, dst))

    try:
        for src, dst in swaps:
            if os.path.exists(src):
                shutil.copy2(src, dst)
        print("Swapped Mod RES00.RDI, RES10.RDB, Music_Ouen.bnk & Music_Ouen.pck into repack_romfs/cdvdroot.", flush=True)
        run_hacpack(merged_exefs, REPACK_ROMFS)
    finally:
        for bak, dst in backups:
            if os.path.exists(bak):
                shutil.move(bak, dst)
        shutil.rmtree(merged_exefs, ignore_errors=True)
        print("Restored base repack_romfs/cdvdroot cleanly.", flush=True)

    verify_nsp()


if __name__ == "__main__":
    main()
