"""Vedic, Zi Wei Dou Shu, Human Design, Maya, tarot and timing. Calculations only."""
import math
from datetime import datetime,timedelta,timezone,date
from functools import lru_cache
import astronomy as A
import engine as E

# ---------- Vedic (Lahiri ayanamsa) ----------
NAK=["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]
DASHA=[("Ketu",7),("Venüs",20),("Güneş",6),("Ay",10),("Mars",7),("Rahu",18),("Jüpiter",16),("Satürn",19),("Merkür",17)]
def ayanamsa(t):
    T=t.tt/36525; om=math.radians(125.04-1934.136*T)
    return 23.85709+1.396971*T+0.0003086*T*T-0.00478*math.sin(om)   # mean value plus nutation in longitude
def vedic(utc,w):
    t=E.to_time(utc); ay=ayanamsa(t); sid=lambda L:(L-ay)%360; g=w["gezegenler"]
    moon=sid(E.longitude(A.Body.Moon,t)); q=moon/(360/27); n=int(q); i=n%9
    start=utc-timedelta(days=(q-n)*DASHA[i][1]*365.25); per=[]
    for k in range(9):
        nm,y=DASHA[(i+k)%9]; end=start+timedelta(days=y*365.25)
        sub=[]; s=start
        for j in range(9):
            sn,sy=DASHA[(i+k+j)%9]; e=s+timedelta(days=y*sy/120*365.25); sub.append([sn,s.date().isoformat(),e.date().isoformat()]); s=e
        per.append({"gezegen":nm,"bas":start.date().isoformat(),"bit":end.date().isoformat(),"alt":sub}); start=end
    return {"ayanamsa":round(ay,4),"yukselen":E.pos(sid(w["yukselen"]["lon"])),"gezegenler":{k:E.pos(sid(v["lon"])) for k,v in g.items()},
            "nakshatra":NAK[n],"nakshatra_no":n,"pada":int((q-n)*4)+1,"dasha":per}

# ---------- Chinese lunar date (UTC+8) ----------
CST=timezone(timedelta(hours=8))
def _day(t): return (t.Utc().replace(tzinfo=timezone.utc).astimezone(CST)).date()
@lru_cache(None)
def _solstice(y): return _day(A.SearchSunLongitude(270,A.Time.Make(y,12,15,0,0,0),14))
@lru_cache(None)
def _moons(y):
    """New-moon days from the month holding the winter solstice of y-1 up to that of y."""
    t=A.Time.Make(y-1,11,10,0,0,0); out=[]
    while len(out)<16:
        m=A.SearchMoonPhase(0,t,40); out.append(_day(m)); t=m.AddDays(20)
    a=max(i for i,d in enumerate(out) if d<=_solstice(y-1)); b=max(i for i,d in enumerate(out) if d<=_solstice(y))
    return out[a:b+1]
@lru_cache(None)
def _term(d):
    t=A.Time.Make(d.year,d.month,d.day,0,0,0).AddDays(-8/24); return int(E.longitude(A.Body.Sun,t)//30)
def lunar(d):
    y=d.year+1 if d>=_moons(d.year+1)[0] else d.year
    ms=_moons(y); leapyear=len(ms)-1==13; num=11; seen=False; months=[]
    for i,s in enumerate(ms[:-1]):
        leap=leapyear and not seen and i>0 and _term(s)==_term(ms[i+1])
        if leap: seen=True; months.append((s,months[-1][1],True))
        else: months.append((s,num,False)); num=num%12+1
    s,m,l=[x for x in months if x[0]<=d][-1]
    return {"yil":y-1 if m>=11 else y,"ay":m,"gun":(d-s).days+1,"artik":l}

# ---------- Zi Wei Dou Shu ----------
PAL=["Hayat","Kardeşler","Eş","Çocuklar","Para","Sağlık","Yolculuk","Dostlar","Kariyer","Mülk","Mutluluk","Ebeveyn"]
NAYIN="Metal Ateş Ağaç Toprak Metal Ateş Su Toprak Metal Ağaç Su Toprak Ateş Ağaç Su Metal Ateş Ağaç Toprak Metal Ateş Su Toprak Metal Ağaç Su Toprak Ateş Ağaç Su".split()
BUREAU={"Su":2,"Ağaç":3,"Metal":4,"Toprak":5,"Ateş":6}
ZW={"Ziwei":0,"Tianji":-1,"Taiyang":-3,"Wuqu":-4,"Tiantong":-5,"Lianzhen":-8}
TF={"Tianfu":0,"Taiyin":1,"Tanlang":2,"Jumen":3,"Tianxiang":4,"Tianliang":5,"Qisha":6,"Pojun":10}
HUA=["Lianzhen Pojun Wuqu Taiyang","Tianji Tianliang Ziwei Taiyin","Tiantong Tianji Wenchang Lianzhen","Taiyin Tiantong Tianji Jumen","Tanlang Taiyin Youbi Tianji","Wuqu Tanlang Tianliang Wenqu","Taiyang Wuqu Taiyin Tiantong","Jumen Taiyang Wenqu Wenchang","Tianliang Ziwei Zuofu Wuqu","Pojun Jumen Taiyin Tanlang"]
def ziwei(d,hour):
    """hour: branch index, 0 = Rat."""
    L=lunar(d); m=L["ay"]+(1 if L["artik"] and L["gun"]>15 else 0); ys=(L["yil"]-4)%10
    ming=(2+m-1-hour)%12; body=(2+m-1+hour)%12
    stem=lambda b:(ys%5*2+2+(b-2)%12)%10
    k=next(i for i in range(60) if i%10==stem(ming) and i%12==ming); el=NAYIN[k//2]; b=BUREAU[el]
    x=-L["gun"]%b; q=(L["gun"]+x)//b; zw=(2+q-1+(x if x%2==0 else -x))%12; tf=(4-zw)%12
    st={s:(zw+o)%12 for s,o in ZW.items()}; st.update({s:(tf+o)%12 for s,o in TF.items()})
    aux={"Wenchang":(10-hour)%12,"Wenqu":(4+hour)%12,"Zuofu":(4+m-1)%12,"Youbi":(10-m+1)%12}
    hua=dict(zip(HUA[ys].split(),["Lu","Quan","Ke","Ji"]))
    pal={p:{"dal":E.BRANCHES[(ming-i)%12],"yildizlar":[s for s,v in st.items() if v==(ming-i)%12],"donusum":{s:hua[s] for s,v in {**st,**aux}.items() if s in hua and v==(ming-i)%12},"beden":(ming-i)%12==body} for i,p in enumerate(PAL)}
    return {"ay_takvimi":L,"buro":f"{el} {b}","saraylar":pal,"hayat_yildizlari":pal["Hayat"]["yildizlar"] or pal["Yolculuk"]["yildizlar"],"hayat_bos":not pal["Hayat"]["yildizlar"]}

# ---------- Human Design ----------
WHEEL=[41,19,13,49,30,55,37,63,22,36,25,17,21,51,42,3,27,24,2,23,8,20,16,35,45,12,15,52,39,53,62,56,31,33,7,4,29,59,40,64,47,6,46,18,48,57,32,50,28,44,1,43,14,34,9,5,26,11,10,58,38,54,61,60]
CH=[tuple(c.split("-")) for c in "1-8:G-Boğaz 2-14:G-Sakral 3-60:Sakral-Kök 4-63:Ajna-Baş 5-15:Sakral-G 6-59:Solar-Sakral 7-31:G-Boğaz 9-52:Sakral-Kök 10-20:G-Boğaz 10-34:G-Sakral 10-57:G-Dalak 11-56:Ajna-Boğaz 12-22:Boğaz-Solar 13-33:G-Boğaz 16-48:Boğaz-Dalak 17-62:Ajna-Boğaz 18-58:Dalak-Kök 19-49:Kök-Solar 20-34:Boğaz-Sakral 20-57:Boğaz-Dalak 21-45:Ego-Boğaz 23-43:Boğaz-Ajna 24-61:Ajna-Baş 25-51:G-Ego 26-44:Ego-Dalak 27-50:Sakral-Dalak 28-38:Dalak-Kök 29-46:Sakral-G 30-41:Solar-Kök 32-54:Dalak-Kök 34-57:Sakral-Dalak 35-36:Boğaz-Solar 37-40:Solar-Ego 39-55:Kök-Solar 42-53:Sakral-Kök 47-64:Ajna-Baş".replace(":","-").split()]
CH=[(int(a),int(b),c,d) for a,b,c,d in CH]
def true_node(t):
    s=A.GeoMoonState(t); r=A.Rotation_EQJ_ECT(t); p=A.RotateVector(r,A.Vector(s.x,s.y,s.z,t)); v=A.RotateVector(r,A.Vector(s.vx,s.vy,s.vz,t))
    return E.at2(p.y*v.z-p.z*v.y,-(p.z*v.x-p.x*v.z))
def gate(L):
    x=((L-302)%360)/5.625; return WHEEL[int(x)],int((x%1)*6)+1
def hd_points(t):
    L={n:E.longitude(b,t) for n,b in E.BODIES}; L["Dünya"]=(L["Güneş"]+180)%360; L["Kuzey Düğümü"]=true_node(t); L["Güney Düğümü"]=(L["Kuzey Düğümü"]+180)%360
    return {k:gate(v) for k,v in L.items()}
def human_design(utc):
    t=E.to_time(utc); target=(E.longitude(A.Body.Sun,t)-88)%360; dt=A.SearchSunLongitude(target,t.AddDays(-96),14)
    P,D=hd_points(t),hd_points(dt); gates={g for g,_ in [*P.values(),*D.values()]}
    ch=[c for c in CH if c[0] in gates and c[1] in gates]; adj={}
    for _,_,a,b in ch: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    def reach(s):
        seen={s}; q=[s]
        while q:
            for n in adj.get(q.pop(),()):
                if n not in seen: seen.add(n); q.append(n)
        return seen
    C=set(adj); motor="Boğaz" in C and bool(reach("Boğaz")&{"Sakral","Solar","Ego","Kök"})
    tip="Reflektör" if not C else ("Manifesting Generator" if motor else "Generator") if "Sakral" in C else "Manifestor" if motor else "Projektör"
    au="Ay döngüsü" if not C else "Duygusal" if "Solar" in C else "Sakral" if "Sakral" in C else "Dalak" if "Dalak" in C else "Ego" if "Ego" in C else "Öz (G)" if "G" in C else "Dış ses"
    return {"tip":tip,"otorite":au,"profil":f'{P["Güneş"][1]}/{D["Güneş"][1]}',"merkezler":sorted(C),"kanallar":[f"{a}-{b}" for a,b,_,_ in ch],"kisilik":P,"tasarim":D,"tasarim_ani":dt.Utc().isoformat()[:16]}

# ---------- Maya and tarot ----------
MAYA=["Imix","Ik","Akbal","Kan","Chicchan","Cimi","Manik","Lamat","Muluc","Oc","Chuen","Eb","Ben","Ix","Men","Cib","Caban","Etznab","Cauac","Ahau"]
def maya(d):
    n=d.toordinal()+1721425-584283; return {"ton":(n+3)%13+1,"isaret":MAYA[(n+19)%20],"no":(n+19)%20}
def tarot(d):
    n=d.day+d.month+d.year
    while n>22: n=sum(map(int,str(n)))
    c=[n]
    while n>9: n=sum(map(int,str(n))); c.append(n)
    return c

# ---------- Timing ----------
def timing(utc,local,w,today):
    age=today.year-local.year-((today.month,today.day)<(local.month,local.day)); out={"yas":age}
    try: nb=date(today.year,local.month,local.day)
    except ValueError: nb=date(today.year,3,1)
    if nb<=today: nb=date(nb.year+1,nb.month,nb.day)
    a=w["yukselen"]["sign"]; RUL=["Mars","Venüs","Merkür","Ay","Güneş","Merkür","Venüs","Mars","Jüpiter","Satürn","Satürn","Jüpiter"]
    out["profeksiyon"]=[{"yas":x,"ev":x%12+1,"burc":E.SIGNS[(a+x)%12],"yonetici":RUL[(a+x)%12]} for x in (age,age+1)]; out["dogum_gunu"]=nb.isoformat()
    t0=A.Time.Make(today.year,today.month,today.day,0,0,0); g=w["gezegenler"]
    tgt={n:g[n]["lon"] for n in("Güneş","Ay","Merkür","Venüs","Mars")}; tgt["Yükselen"]=w["yukselen"]["lon"]
    res=[]
    for n,b in E.BODIES[5:]:
        Ls=[E.longitude(b,t0.AddDays(3*i)) for i in range(123)]
        for p,x in tgt.items():
            for k,ang in(("kavuşum",0),("kare",90),("üçgen",120),("karşıt",180)):
                hits=set()
                for s in({ang,-ang} if ang not in(0,180) else {ang}):
                    f=[(L-x-s+180)%360-180 for L in Ls]
                    for i in range(122):
                        if f[i]*f[i+1]<=0 and abs(f[i]-f[i+1])<10:
                            hits.add((today+timedelta(days=round(3*(i+f[i]/((f[i]-f[i+1]) or 1))))).isoformat())
                if hits: res.append({"gezegen":n,"tip":k,"nokta":p,"tarihler":sorted(hits)})
    out["transitler"]=res; return out
