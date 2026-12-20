#!/usr/bin/env python3
"""
fetch_mlb_2026_midseason.py
從 MLB 官方 Stats API (statsapi.mlb.com) 抓取全部 30 支大聯盟球隊
2026-08-31（季中交易大限後）的正式 Active 26人 + 40人名單與 2026 賽季實績數據，
自動更新 mlb_rosters.py 並輸出 mlb_birth_countries.json 供膚色分類使用。
"""
import concurrent.futures
import json
import os
import pprint
import subprocess
import sys
import unicodedata

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)
import mlb_rosters

DATE = "2026-08-31"
SEASON = "2026"

# MLB Stats API teamId -> our abbr
API_ID_TO_ABBR = {
    119: "lad", 147: "nyy", 111: "bos", 117: "hou", 135: "sd",
    121: "nym", 143: "phi", 144: "atl", 110: "bal", 112: "chc",
    140: "tex", 136: "sea", 141: "tor", 114: "cle", 158: "mil",
    109: "ari", 142: "min", 118: "kc",  116: "det", 137: "sf",
    139: "tb",  113: "cin", 138: "stl", 134: "pit", 108: "laa",
    146: "mia", 120: "wsh", 133: "oak", 115: "col", 145: "chw",
}
ABBR_TO_API_ID = {v: k for k, v in API_ID_TO_ABBR.items()}

# 常見日/韓/台球員漢字顯示名對照
ASIAN_DISPLAY_NAMES = {
    "Shohei Ohtani": "大谷翔平",
    "Yoshinobu Yamamoto": "山本由伸",
    "Roki Sasaki": "佐佐木朗希",
    "Hyeseong Kim": "金慧成",
    "Seiya Suzuki": "鈴木誠也",
    "Shota Imanaga": "今永昇太",
    "Yu Darvish": "達比修有",
    "Yuki Matsui": "松井裕樹",
    "Masataka Yoshida": "吉田正尚",
    "Kodai Senga": "千賀滉大",
    "Yusei Kikuchi": "菊池雄星",
    "Jung Hoo Lee": "李政厚",
    "Ha-Seong Kim": "金河成",
    "Lars Nootbaar": "Nootbaar",
    "Tatsuya Imai": "今井達也",
    "Munetaka Murakami": "村上宗隆",
    "Kazuma Okamoto": "岡本和真",
    "Tomoyuki Sugano": "菅野智之",
    "Shinnosuke Ogasawara": "小笠原慎之介",
    "Kenta Maeda": "前田健太",
    "Koyo Aoyagi": "青柳晃洋",
    "Kai-Wei Teng": "鄧愷威",
    "Tsung-Che Cheng": "鄭宗哲",
    "Yu-Min Lin": "林昱珉",
    "Hao-Yu Lee": "李灝宇",
    "Po-Yu Chen": "陳柏毓",
    "Chuang Chen Zhong-Ao": "莊陳仲敖",
    "Yi-Lei Sun": "孫易磊",
    "Ji Hwan Bae": "裴智桓",
    "Woo-Suk Go": "高祐錫",
    "Sung-Mun Song": "宋成文",
    "Kona Takahashi": "高橋光成",
}

POS_NORM = {
    "P": "P", "C": "C", "1B": "1B", "2B": "2B", "3B": "3B", "SS": "SS",
    "LF": "OF", "CF": "OF", "RF": "OF", "OF": "OF", "DH": "DH", "TWP": "SP",
}


def curl_json(url: str) -> dict:
    out = subprocess.check_output(["curl", "-sS", "--max-time", "20", url])
    return json.loads(out.decode("utf-8"))


def parse_ip(ip_str) -> float:
    if not ip_str:
        return 0.0
    s = str(ip_str)
    if "." in s:
        a, b = s.split(".", 1)
        return int(a) + int(b) / 3.0
    return float(s)


def get_season_stat(person: dict, group: str) -> dict:
    for st in person.get("stats", []):
        if st.get("group", {}).get("displayName") == group:
            splits = st.get("splits", [])
            if splits:
                # Prefer combined season stat (last split or one without team if traded)
                for sp in splits:
                    if "team" not in sp:
                        return sp.get("stat", {})
                return splits[-1].get("stat", {})
    return {}


def strip_diacritics_keep_cjk(s: str) -> str:
    out = []
    for ch in s:
        if ord(ch) > 0x2E80:
            out.append(ch)
        else:
            d = unicodedata.normalize("NFKD", ch)
            out.append("".join(c for c in d if not unicodedata.combining(c)))
    return "".join(out)


def format_display_name(person: dict, last_counts: dict) -> str:
    full = person.get("fullName", "")
    if full in ASIAN_DISPLAY_NAMES:
        return ASIAN_DISPLAY_NAMES[full]
    last = strip_diacritics_keep_cjk(person.get("lastName", full.split()[-1] if full else "Player"))
    first = strip_diacritics_keep_cjk(person.get("firstName", ""))
    # Disambiguate duplicate last names on same team
    if last_counts.get(last, 0) > 1 and first:
        cand = f"{first[0]}.{last}"
        if len(cand) <= 12:
            return cand
    return last[:12]


def rate_pitcher(stat: dict, is_twp: bool = False) -> tuple[str, str, str]:
    gs = int(stat.get("gamesStarted", 0) or 0)
    g = int(stat.get("gamesPlayed", 0) or 0)
    sv = int(stat.get("saves", 0) or 0)
    ip = parse_ip(stat.get("inningsPitched", "0"))
    try:
        era = float(stat.get("era", 4.50))
    except Exception:
        era = 4.50
    try:
        so9 = float(stat.get("strikeoutsPer9Inn", 8.0))
    except Exception:
        so9 = 8.0
    try:
        bb9 = float(stat.get("walksPer9Inn", 3.2))
    except Exception:
        bb9 = 3.2

    if is_twp:
        return "SP", "S", "2WF"

    if gs >= max(3, g * 0.4):
        role = "SP"
    elif sv >= 5:
        role = "CP"
    else:
        role = "RP"

    if ip >= 40 and era <= 2.95:
        tier = "S"
    elif ip >= 25 and era <= 3.70:
        tier = "A"
    elif ip >= 10 and era <= 4.60:
        tier = "B"
    else:
        tier = "C"

    tags = ""
    if so9 >= 9.5:
        tags += "F"
    if bb9 <= 2.4 and ip >= 20:
        tags += "C"
    return role, tier, tags


def rate_fielder(stat: dict, pos: str) -> tuple[str, str]:
    pa = int(stat.get("plateAppearances", 0) or 0)
    hr = int(stat.get("homeRuns", 0) or 0)
    sb = int(stat.get("stolenBases", 0) or 0)
    try:
        ops = float(stat.get("ops", 0.700))
    except Exception:
        ops = 0.700

    if pa >= 200 and ops >= 0.840:
        tier = "S"
    elif pa >= 120 and ops >= 0.755:
        tier = "A"
    elif pa >= 40 and ops >= 0.660:
        tier = "B"
    else:
        tier = "C"

    tags = ""
    if hr >= 18:
        tags += "P"
    if sb >= 12:
        tags += "S"
    if pos in ("C", "SS", "CF", "2B") and tier in ("S", "A"):
        tags += "G"
    return tier, tags


def fetch_team(abbr: str) -> tuple[str, list, list, dict]:
    tid = ABBR_TO_API_ID[abbr]
    u_act = f"https://statsapi.mlb.com/api/v1/teams/{tid}/roster?rosterType=active&date={DATE}&hydrate=person(stats(type=season,season={SEASON}))"
    u_40 = f"https://statsapi.mlb.com/api/v1/teams/{tid}/roster?rosterType=40Man&date={DATE}&hydrate=person(stats(type=season,season={SEASON}))"
    act = curl_json(u_act).get("roster", [])
    r40 = curl_json(u_40).get("roster", [])

    act_ids = {x["person"]["id"] for x in act}
    merged = {}
    for x in act + r40:
        pid = x["person"]["id"]
        if pid not in merged:
            merged[pid] = x

    # Separate pitchers & fielders (Ohtani = TWP goes into pitchers with 2WF!)
    p_rows, f_rows = [], []
    for pid, x in merged.items():
        person = x["person"]
        is_act = pid in act_ids
        pos_abbr = x["position"]["abbreviation"]
        pos_type = x["position"]["type"]
        is_twp = (person.get("fullName") == "Shohei Ohtani") or (pos_abbr == "TWP")
        if is_twp or pos_type == "Pitcher":
            st = get_season_stat(person, "pitching")
            ip = parse_ip(st.get("inningsPitched", "0"))
            gs = int(st.get("gamesStarted", 0) or 0)
            sv = int(st.get("saves", 0) or 0)
            # Score: prioritize active players + injured aces with high 2026 IP
            score = (1000 if is_twp else 0) + (60 if is_act else 0) + ip + gs * 3 + sv * 4
            p_rows.append((score, is_twp, x, st))
        else:
            st = get_season_stat(person, "hitting")
            pa = int(st.get("plateAppearances", 0) or 0)
            ops = 0.0
            try:
                ops = float(st.get("ops", 0.0))
            except Exception:
                pass
            score = (80 if is_act else 0) + pa + ops * 100
            f_rows.append((score, x, st))

    p_rows.sort(key=lambda t: t[0], reverse=True)
    f_rows.sort(key=lambda t: t[0], reverse=True)

    # Select 13 pitchers + 16 fielders = 29 players (matching SEN_SCS/SEN_OB/SEN_JPN 29 slots!)
    p_sel = p_rows[:13]
    f_sel = f_rows[:16]

    # Count last names for disambiguation
    last_counts = {}
    for _, _, x, _ in p_sel:
        ln = strip_diacritics_keep_cjk(x["person"].get("lastName", ""))
        last_counts[ln] = last_counts.get(ln, 0) + 1
    for _, x, _ in f_sel:
        ln = strip_diacritics_keep_cjk(x["person"].get("lastName", ""))
        last_counts[ln] = last_counts.get(ln, 0) + 1

    birth_map = {}
    pitchers = []
    for _, is_twp, x, st in p_sel:
        person = x["person"]
        nm = format_display_name(person, last_counts)
        jn = int(x["jerseyNumber"]) if str(x.get("jerseyNumber", "")).isdigit() else 99
        ph = person.get("pitchHand", {}).get("code", "R")
        bh = person.get("batSide", {}).get("code", "R")
        bt = f"{ph}{bh}"
        role, tier, tags = rate_pitcher(st, is_twp=is_twp)
        pitchers.append((nm, jn, role, bt, tier, tags))
        birth_map[nm] = person.get("birthCountry", "USA")

    # Sort pitchers: SP first, then CP, then RP (so rotation & closer are clean!)
    role_ord = {"SP": 0, "CP": 1, "RP": 2}
    pitchers.sort(key=lambda t: (role_ord.get(t[2], 9), {"S": 0, "A": 1, "B": 2, "C": 3}[t[4]]))

    fielders = []
    for _, x, st in f_sel:
        person = x["person"]
        nm = format_display_name(person, last_counts)
        jn = int(x["jerseyNumber"]) if str(x.get("jerseyNumber", "")).isdigit() else 99
        raw_pos = x["position"]["abbreviation"]
        pos = POS_NORM.get(raw_pos, "OF")
        if pos == "DH":
            pos = "1B"
        ph = person.get("pitchHand", {}).get("code", "R")
        bh = person.get("batSide", {}).get("code", "R")
        bt = f"{ph}{bh}"
        tier, tags = rate_fielder(st, raw_pos)
        fielders.append((nm, jn, pos, bt, tier, tags))
        birth_map[nm] = person.get("birthCountry", "USA")

    return abbr, pitchers, fielders, birth_map


def main():
    print(f"Fetching official MLB Stats API {DATE} (Active + 40-Man + {SEASON} Stats) for all 30 teams...")
    results = {}
    all_birth = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(fetch_team, t["abbr"]) for t in mlb_rosters.MLB_TEAMS]
        for fut in concurrent.futures.as_completed(futs):
            abbr, ps, fs, bm = fut.result()
            results[abbr] = (ps, fs)
            all_birth.update(bm)
            print(f"  {abbr.upper():3s}: {len(ps)}P / {len(fs)}F | top batters: {[f[0] for f in fs[:5]]}")

    new_teams = []
    for t in mlb_rosters.MLB_TEAMS:
        t2 = dict(t)
        ps, fs = results[t["abbr"]]
        t2["pitchers"] = ps
        t2["fielders"] = fs
        new_teams.append(t2)

    out_py = os.path.join(WORK_DIR, "mlb_rosters.py")
    with open(out_py, "w", encoding="utf-8") as f:
        f.write('#!/usr/bin/env python3\n')
        f.write(f'"""2026 MLB 30-Team Official Midseason Rosters ({DATE} Active + 40-Man via MLB Stats API)."""\n\n')
        f.write("MLB_TEAMS = " + pprint.pformat(new_teams, width=110, sort_dicts=False) + "\n")

    out_bc = os.path.join(WORK_DIR, "mlb_birth_countries.json")
    with open(out_bc, "w", encoding="utf-8") as f:
        json.dump(all_birth, f, ensure_ascii=False, indent=2)

    print(f"\nWrote updated {out_py} (30 teams, {sum(len(t['pitchers'])+len(t['fielders']) for t in new_teams)} players) & {out_bc} ({len(all_birth)} birth countries)!")


if __name__ == "__main__":
    main()
