"""Deterministic calculations. No interpretation lives here."""
import math,pathlib,unicodedata,zipfile
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import astronomy as A

SIGNS = ["Koç","Boğa","İkizler","Yengeç","Aslan","Başak","Terazi","Akrep","Yay","Oğlak","Kova","Balık"]
BODIES = [("Güneş",A.Body.Sun),("Ay",A.Body.Moon),("Merkür",A.Body.Mercury),("Venüs",A.Body.Venus),
          ("Mars",A.Body.Mars),("Jüpiter",A.Body.Jupiter),("Satürn",A.Body.Saturn),
          ("Uranüs",A.Body.Uranus),("Neptün",A.Body.Neptune),("Plüton",A.Body.Pluto)]
# J2000 RA (h), Dec (deg), proper motion RA*cos(dec) and Dec (mas/yr), magnitude
STARS = {
 "Aldebaran":(4.598677,16.509302,63.45,-188.94,0.87),"Regulus":(10.139531,11.967207,-248.73,5.59,1.36),
 "Antares":(16.490128,-26.432003,-12.11,-23.30,1.06),"Fomalhaut":(22.960845,-29.622236,328.95,-164.67,1.17),
 "Algol":(3.136148,40.955648,2.99,-1.66,2.09),"Spica":(13.419883,-11.161322,-42.35,-31.67,0.98),
 "Sirius":(6.752481,-16.716116,-546.01,-1223.07,-1.44),"Vega":(18.615649,38.783692,200.94,286.23,0.03)}
ROYAL = {"Aldebaran","Regulus","Antares","Fomalhaut"}
STEMS = ["Jia","Yi","Bing","Ding","Wu","Ji","Geng","Xin","Ren","Gui"]
STEM_EL = ["Ağaç","Ağaç","Ateş","Ateş","Toprak","Toprak","Metal","Metal","Su","Su"]
BRANCHES = ["Fare","Öküz","Kaplan","Tavşan","Ejderha","Yılan","At","Keçi","Maymun","Horoz","Köpek","Domuz"]
BRANCH_EL = ["Su","Toprak","Ağaç","Ağaç","Toprak","Ateş","Ateş","Toprak","Metal","Metal","Toprak","Su"]
ABJAD = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
    [1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400,500,600,700,800,900,1000]))
ABJAD.update({"آ":1,"أ":1,"إ":1,"ى":10,"ی":10,"ئ":10,"ؤ":6,"ة":5,"ک":20,"گ":20,"ڭ":20,"پ":2,"چ":3,"ژ":7,"ء":1})
TZ=pathlib.Path(__file__).parents[1]/"data"/"tz.bin"   # zoneinfo files from tzdata, bundled so nothing has to be installed
sin=lambda d: math.sin(math.radians(d)); cos=lambda d: math.cos(math.radians(d)); tan=lambda d: math.tan(math.radians(d))
at2=lambda y,x: math.degrees(math.atan2(y,x))%360

def to_time(utc):
    return A.Time.Make(utc.year,utc.month,utc.day,utc.hour,utc.minute,utc.second+utc.microsecond/1e6)

def ecl(vec,t):
    v=A.RotateVector(A.Rotation_EQJ_ECT(t),vec)
    return at2(v.y,v.x), math.degrees(math.atan2(v.z,math.hypot(v.x,v.y)))

def longitude(body,t): return ecl(A.GeoVector(body,t,True),t)[0]

def star_vec(name,t):
    ra,dec,pmra,pmdec,_=STARS[name]; yrs=t.tt/365.25
    dec2=dec+pmdec*yrs/3.6e6; ra2=ra*15+pmra*yrs/3.6e6/cos(dec)
    return A.Vector(cos(dec2)*cos(ra2),cos(dec2)*sin(ra2),sin(dec2),t)

def obliquity(t):
    v=A.RotateVector(A.Rotation_ECT_EQD(t),A.Vector(0,1,0,t)); return at2(v.z,v.y)

def angles(t,lat,lon):
    e=obliquity(t); ramc=(A.SiderealTime(t)*15+lon)%360
    mc=at2(sin(ramc),cos(ramc)*cos(e))
    asc=at2(cos(ramc),-(sin(ramc)*cos(e)+tan(lat)*sin(e)))
    return asc,mc,ramc,e

def placidus(asc,mc,ramc,e,lat):
    if abs(lat)>=66: return None
    c={1:asc,10:mc,7:(asc+180)%360,4:(mc+180)%360}
    for h,off,f in ((11,30,1/3),(12,60,2/3),(2,120,2/3),(3,150,1/3)):
        ra=ramc+off
        for _ in range(60):
            lon=at2(sin(ra),cos(ra)*cos(e)); dec=math.degrees(math.asin(sin(e)*sin(lon)))
            ra=ramc+off+f*math.degrees(math.asin(max(-1,min(1,tan(lat)*tan(dec)))))
        c[h]=at2(sin(ra),cos(ra)*cos(e)); c[(h+5)%12+1]=(c[h]+180)%360
    return [c[i] for i in range(1,13)]

def house_of(lon,cusps):
    for i in range(12):
        if (lon-cusps[i])%360 < (cusps[(i+1)%12]-cusps[i])%360: return i+1

def sep(a,b): return abs((a-b+180)%360-180)
def pos(lon): return {"lon":round(lon,3),"sign":int(lon//30),"burc":SIGNS[int(lon//30)],"derece":f"{int(lon%30)}°{int(lon%1*60):02d}'"}

def western(utc,lat,lon,full=True):
    t=to_time(utc); asc,mc,ramc,e=angles(t,lat,lon)
    cusps=placidus(asc,mc,ramc,e,lat) or [(asc//30*30+30*i)%360 for i in range(12)]
    later=t.AddDays(0.02); pl={}
    for n,b in BODIES:
        L=longitude(b,t); pl[n]={**pos(L),"ev":house_of(L,cusps),"retro":((longitude(b,later)-L+180)%360-180)<0}
    T=t.tt/36525; node=(125.0445479-1934.1362891*T+0.0020754*T*T)%360
    pl["Kuzey Düğümü"]={**pos(node),"ev":house_of(node,cusps),"retro":True}
    asp=[]; names=[n for n,_ in BODIES]
    kinds=[("kavuşum",0,8),("altmışlık",60,4),("kare",90,7),("üçgen",120,7),("karşıt",180,8)]
    pts={n:pl[n]["lon"] for n in names}; pts.update({"Yükselen":asc,"Tepe Noktası":mc}); keys=list(pts)
    for i,a in enumerate(keys):
        for b in keys[i+1:]:
            if {a,b}=={"Yükselen","Tepe Noktası"}: continue
            for k,ang,orb in kinds:
                o=abs(sep(pts[a],pts[b])-ang)
                if o<=orb-(2 if {a,b}&{"Yükselen","Tepe Noktası"} else 0): asp.append({"a":a,"b":b,"tip":k,"orb":round(o,2)})
    asp.sort(key=lambda x:x["orb"])
    sunalt=A.Horizon(t,A.Observer(lat,lon,0),*(lambda q:(q.ra,q.dec))(A.Equator(A.Body.Sun,t,A.Observer(lat,lon,0),True,True)),A.Refraction.Airless).altitude
    s,m=pl["Güneş"]["lon"],pl["Ay"]["lon"]; day=sunalt>0
    f=(asc+(m-s if day else s-m))%360; sp=(asc+(s-m if day else m-s))%360
    return {"yukselen":pos(asc),"tepe":pos(mc),"evler":[round(c,3) for c in cusps],"gezegenler":pl,"acilar":asp,
            "gunduz_dogumu":day,"gunes_yuksekligi":round(sunalt,2),
            "sans_noktasi":{**pos(f),"ev":house_of(f,cusps)},"ruh_noktasi":{**pos(sp),"ev":house_of(sp,cusps)}}

def fixed_stars(utc,w,orb=1.5):
    t=to_time(utc); pts={n:v["lon"] for n,v in w["gezegenler"].items()}
    pts.update({"Yükselen":w["yukselen"]["lon"],"Tepe Noktası":w["tepe"]["lon"]}); hits=[]; near=[]; where={}
    for s in STARS:
        L,_=ecl(star_vec(s,t),t); where[s]=pos(L)
        for p,x in pts.items():
            o=sep(L,x); (hits if o<=orb else near if o<=4 else []).append({"yildiz":s,"nokta":p,"orb":round(o,2),"kraliyet":s in ROYAL})
    return {"kavusumlar":sorted(hits,key=lambda x:x["orb"]),"yakin":sorted(near,key=lambda x:x["orb"]),"konumlar":where}

def pillar(i): return {"i":i%60,"govde":STEMS[i%10],"dal":BRANCHES[i%12],"element":STEM_EL[i%10],"dal_element":BRANCH_EL[i%12],"yang":i%2==0}

def bazi(utc,local,lon):
    """Year turns at Lichun (sun 315), months at solar terms, day at local midnight; hour uses true solar time."""
    t=to_time(utc); sl=longitude(A.Body.Sun,t)
    y=local.year-(1 if (local.month<=2 and 180<sl<315) else 0)
    m=int(((sl-315)%360)//30)                      # 0 = Tiger month
    yi=(y-4)%60; ms=((yi%10)%5*2+2+m)%10; mb=(2+m)%12
    mi=next(i for i in range(60) if i%10==ms and i%12==mb)
    eq=A.Equator(A.Body.Sun,t,A.Observer(0,lon,0),True,True)
    solar=(A.SiderealTime(t)+lon/15-eq.ra+12)%24
    clock=local.hour+local.minute/60
    jdn=local.date().toordinal()+1721425; di=(jdn+49)%60
    def hour(h):
        b=int((h+1)//2)%12; s=((di%10)%5*2+b)%10
        return pillar(next(i for i in range(60) if i%10==s and i%12==b))
    ps=[pillar(yi),pillar(mi),pillar(di),hour(solar)]
    cnt={k:0 for k in ("Ağaç","Ateş","Toprak","Metal","Su")}
    for p in ps: cnt[p["element"]]+=1; cnt[p["dal_element"]]+=1
    return {"yil":ps[0],"ay":ps[1],"gun":ps[2],"saat":ps[3],"saat_duvar_saatiyle":hour(clock),
            "gercek_gunes_saati":f"{int(solar):02d}:{int(solar%1*60):02d}","elementler":cnt}

def abjad(text):
    text="".join(c for c in text if not unicodedata.combining(c) and unicodedata.category(c)!="Cf") if text else text
    bad=[c for c in text if c not in ABJAD and not c.isspace()]
    if bad: raise ValueError(f"unknown abjad letters: {bad}")
    return sum(ABJAD.get(c,0) for c in text)

def yildizname(total): return (total-1)%12

def reduce(n,keep=(11,22,33)):
    while n>9 and n not in keep: n=sum(map(int,str(n)))
    return n
TR=str.maketrans("ÇĞİÖŞÜÂÎÛ","CGIOSUAIU")
CHALDEAN={c:v for v,cs in {1:"AIJQY",2:"BKR",3:"CGLS",4:"DMT",5:"EHNX",6:"UVW",7:"OZ",8:"FP"}.items() for c in cs}
def numerology(name,d,year_now):
    s=[c for c in unicodedata.normalize("NFD",name.replace("i","İ").upper().translate(TR).translate({399:"E",223:"SS"})) if "A"<=c<="Z"]
    if not s: raise ValueError("write the name in Latin letters")
    py=sum((ord(c)-65)%9+1 for c in s); ch=sum(CHALDEAN[c] for c in s)
    return {"yasam_yolu":reduce(reduce(d.day)+reduce(d.month)+reduce(d.year)),"dogum_gunu":reduce(d.day),
            "isim_pisagor":reduce(py),"isim_keldani":reduce(ch),
            "kisisel_yil":{str(y):reduce(d.day+d.month+reduce(y,()),()) for y in (year_now,year_now+1)}}

def saturn_return(utc):
    t=to_time(utc); L=longitude(A.Body.Saturn,t); d=lambda x:(longitude(A.Body.Saturn,t.AddDays(x))-L+180)%360-180
    out=[]; x=365*27.0; p=d(x)
    while x<365.25*31.5:
        q=d(x+5)
        if p*q<=0 and abs(p)<20:
            lo,hi=x,x+5
            for _ in range(30):
                mid=(lo+hi)/2
                if d(lo)*d(mid)<=0: hi=mid
                else: lo=mid
            out.append((utc+timedelta(days=lo)).date().isoformat())
        x+=5; p=q
    return out

def sky(utc,lat,lon):
    t=to_time(utc); ob=A.Observer(lat,lon,0); r=[]
    for n,b in BODIES[:7]:
        q=A.Equator(b,t,ob,True,True); h=A.Horizon(t,ob,q.ra,q.dec,A.Refraction.Airless); r.append({"ad":n,"alt":round(h.altitude,1),"az":round(h.azimuth,1)})
    rot=A.Rotation_EQJ_HOR(t,ob)
    for s in STARS:
        v=A.RotateVector(rot,star_vec(s,t)); r.append({"ad":s,"alt":round(math.degrees(math.asin(v.z)),1),"az":round(at2(-v.y,v.x),1),"yildiz":True})
    return r

def local_to_utc(s,tz):
    with zipfile.ZipFile(TZ) as z:
        if tz not in z.namelist(): raise ValueError(f"unknown time zone: {tz}")
        with z.open(tz) as f: zone=ZoneInfo.from_file(f,key=tz)
    l=datetime.fromisoformat(s).replace(tzinfo=zone); return l,l.astimezone(timezone.utc)
