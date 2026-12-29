"""球種空白：換掉的球員殘留原主的「自創球種名稱」（+0x164..+0x1B5）與設定（+0x1B6..+0x1BF），名稱開頭被清成 0 → 那顆球顯示空白。
有名稱才會有設定、沒名稱就全 0（全 8 個名單檔 4,000 多人皆如此），所以整段清 0＝一般球員。另補 3 名完全沒有變化球的 MLB 投手。
用法：fix_blank_pitch.py 輸出夾   （只產生檔案，安裝由安裝程式處理）"""
import sys,os,struct,csv
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import apply_v2_roster_pitch_jersey as V, apply_2026_csv_rosters as A, rdblib
out=sys.argv[1];r=bytearray(rdblib.crypt_bytes(open(V.MOD_RDI,'rb').read(),rdblib.RDI_KEY));fc,eo,n2i=V.parse_rdi_layout(r)
rows=list(csv.DictReader(open(V.CSV_PATH,encoding='utf-8-sig')))
ADD={('SEN_SCS.CHK',931):'Joe Jiménez',('SEN_JPN.CHK',25):'Max Kranick',('SEN_JPN.CHK',30):'Paxton Schultz'}
for f in('SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK'):
    h,b=V.read_chk_rdb(r,n2i,eo,f);o=bytes(b);b=bytearray(b);n=(len(b)-0x20)//524
    for i in range(n):
        a=0x20+i*524;nm=o[a:a+0x54].split(b'\0')[0].decode()
        if any(b[a+0x164:a+0x1b6]) and b[a+0x164]==0:b[a+0x164:a+0x1c0]=bytes(0x5c);print(f,i,nm,'清掉殘留名稱')
        if (f,i) in ADD:
            row=next(x for x in rows if x['英文名']==ADD[f,i]);q=b[a:a+524];p=A.parse_pitches(row['投手具體球種'],True,V.infer_existing_pitch_hi(q,True),i);A.set_pitch_arsenal(q,p);b[a:a+524]=q;print(f,i,nm,'補球種',V.format_pitches(q))
    for i in range(n):   # 只准動這些範圍
        a=0x20+i*524
        assert all(o[a+k]==b[a+k] for k in range(524) if not 0x154<=k<0x1c0)
        assert not(any(b[a+0x164:a+0x1b6]) and b[a+0x164]==0)
        if any(o[a+0x154:a+0x164]!=b[a+0x154:a+0x164] for _ in[0]):assert (f,i) in ADD and all(b[a+s] for s in V.PITCH_SLOTS)
    assert o[0x20+n*524:]==b[0x20+n*524:];open(os.path.join(out,f),'wb').write(b)
