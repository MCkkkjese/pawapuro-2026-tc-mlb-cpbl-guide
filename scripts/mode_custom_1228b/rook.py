N='''Alex Freeland;Spencer Jones;Jake Bennett;Payton Tolle;Brice Matthews;Tatsuya Imai;AJ Blubaugh;Jase Bowen;Sung-Mun Song;Rodolfo Duran;A.J. Ewing;Carson Benge;Nick Morabito;Zac Thornton;Nolan McLean;Nate Lavender;Jonathan Pintaro;Justin Crawford;Andrew Painter;Jim Jarvis;Didier Fuentes;Samuel Basallo;Dylan Beavers;Trey Gibson;Anthony Nunez;Pedro Ramirez;Peyton Gray;Brandon Sproat;Jorge Barrosa;Colt Emerson;Angel Genao;Bryan Torres;Blaze Jordan;Daniel Susac;Drew Gilbert;Troy Melton;Eduardo Valencia;Ben Malgeri;Bubba Chandler;Jacob Gonzalez;Walbert Urena;Ryan Johnson;Shane Drohan;Logan Henderson;Cooper Pratt;Luis Lara;Mitch Bratt;Ryan Waldschmidt;Connor Prielipp;Andrew Morris;Emmanuel Rodriguez;Travis Bazzana;Chase DeLauter;Trey Yesavage;Kazuma Okamoto;Carson Williams;Quinn Mathews;Jimmy Crooks;JJ Wetherholt;Nathan Church;Trevor McDonald;Carson Whisenhunt;Drew Cavanaugh;Bryce Eldridge;Carter Jensen;Chase Burns;Rhett Lowder;Edwin Arroyo;Hector Rodriguez;Sal Stewart;Hao-Yu Lee;Kevin McGonigle;Max Clark;Esmerlyn Valdez;Jared Serna;Joe Mack;Jose Fernandez;Tommy Troy;Kyler Fedko;Parker Messick;Petey Halpin;Brandon Valenzuela;Yohendrick Pinango;Jonah Cox;Jesus Rodriguez;Juan Brito;Konnor Griffin;Rafael Flores Jr.;Moises Ballesteros;Denzer Guzman;Deyvison De Los Santos;Owen Caissie;Jeferson Quero;Mitch Farris;Samy Natera Jr.;Victor Bericoto;Kenny Piper;Andrew Alvarez;Connelly Early;Will Dion;Harry Ford;Andrew Pinckney;Abimelec Ortiz;Riley Cornelio;Gage Jump;Henry Bolte;Tommy White;Gabriel Hughes;Cole Carrigg;TJ Rumfield;Tyler Schweitzer;Noah Schultz;Tyler Davis;Braden Montgomery;Munetaka Murakami;Sam Antonacci;Rikuu Nishida;Junior Perez;Tanner Murray;Nick Frasso;Blas Castano'''.split(';')
import sys,struct,re
sys.path[:0]=['/Volumes/威中Mac/實況野球2026/libs']
import apply_tiers_roles_2026 as TT,rdblib
dec=bytearray(rdblib.crypt_bytes(open(TT.MOD_RDI,'rb').read(),rdblib.RDI_KEY));fc,eo,n2=TT.parse_rdi_layout(dec)
O=TT.read_chk_rdb(dec,n2,eo,'SEN_SCS.CHK')[1];txt=lambda b:b.split(b'\0')[0].decode('utf8','replace');I=[];M=[];seen=set();CP={}
for f in('SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK','SEN_WBC.CHK','SEN_MAIN.CHK'):
 O=TT.read_chk_rdb(dec,n2,eo,f)[1]
 for i in range((len(O)-32)//524):
  r=O[32+i*524:][:524];t=struct.unpack_from('<H',r,0x11a)[0];d=struct.unpack_from('<I',r,0x10c)[0]
  if not r[0]:continue
  if not(t==8500 or 3000<t<4000 or 1500<t<1600):continue
  n=txt(r[84:168])+' '+txt(r[168:252])
  if t in(3001,3003,3004,3012,3026,3034):CP[t]=CP.get(t,[])+[d];continue
  M.append((f,d))
  if n in N:I.append(d);seen.add(n)
print('缺',set(N)-seen);print(len(I),len(set(I)),min(I),max(I))
import collections
b=collections.defaultdict(list)
for f,d in M:b[f].append(d)
for f in b:
  v=sorted(b[f]);g=[];s=p=v[0]
  for q in v[1:]:
    if q-p>40:g.append((s,p));s=q
    p=q
  g.append((s,p));print(f,g)
print({t:(min(v),max(v)) for t,v in CP.items()})
import json;json.dump(sorted(set(I)),open('rook.json','w'))
