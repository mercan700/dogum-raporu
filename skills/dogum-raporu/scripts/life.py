"""Life periods and turning points from birth to 84: ages and dates only, no interpretation.
A turning point is an age where period changes and slow transits of several systems fall within a year of each other."""
from datetime import timedelta,date
import astronomy as A
import engine as E, engine2 as F, engine3 as G
YEAR=365.2422; END=84
SLOW=E.BODIES[5:]                                      # Jupiter to Pluto
AREAS=["kariyer","iliski","ev","kendilik"]
RULER=["Mars","Venüs","Merkür","Ay","Güneş","Merkür","Venüs","Mars","Jüpiter","Satürn","Satürn","Jüpiter"]
HOUSE_AREA={10:"kariyer",7:"iliski",4:"ev",1:"kendilik"}
GOD_AREA={"Yönetici":"kariyer","Savaşçı":"kariyer","Düzenli Servet":"kariyer","Dolaylı Servet":"kariyer"}
PALACE_AREA={"Kariyer":"kariyer","Para":"kariyer","Eş":"iliski","Mülk":"ev","Ebeveyn":"ev","Çocuklar":"ev","Hayat":"kendilik"}
def crossings(L,x,step):
    """Days at which the sampled longitudes L pass x."""
    f=[(a-x+180)%360-180 for a in L]
    return [step*(i+f[i]/(f[i]-f[i+1])) for i in range(len(f)-1) if f[i]*f[i+1]<=0 and 0<abs(f[i]-f[i+1])<20]
def passes(days,gap):
    """Join the direct and retrograde hits of one transit."""
    out=[]
    for d in sorted(days):
        if out and d-out[-1][-1]<gap: out[-1].append(d)
        else: out.append([d])
    return out
def transits(utc,w,hour):
    t=E.to_time(utc); g=w["gezegenler"]; ev=[]
    pts=[("Güneş",g["Güneş"]["lon"],{0:"kendilik",90:"kendilik",180:"kendilik"}),("Venüs",g["Venüs"]["lon"],{0:"iliski",180:"iliski"})]
    if hour: pts+=[("Ay",g["Ay"]["lon"],{0:"ev",180:"ev"}),("Tepe Noktası",w["tepe"]["lon"],{0:"kariyer",180:"ev"}),("Yükselen",w["yukselen"]["lon"],{0:"kendilik",180:"iliski"})]
    own={"Jüpiter":{0:.5},"Satürn":{0:2.5,90:1,180:1.5},"Uranüs":{0:2,90:1,180:2},"Neptün":{90:1.5,180:1.5},"Plüton":{90:1.5}}
    name={0:"kavuşum",90:"kare",180:"karşıt"}
    for p,b in SLOW:
        step=10 if p in("Jüpiter","Satürn") else 20; n=int(END*YEAR/step)+2
        L=[E.longitude(b,t.AddDays(step*i)) for i in range(n)]
        def add(target,x,ang,area,weight,common):
            hits=[d for s in {ang,-ang if ang!=180 else ang} for d in crossings(L,(x+s)%360,step) if d>5*YEAR or not common]
            for q in passes(hits,330 if p=="Jüpiter" else 500 if p=="Satürn" else 900):
                ev.append({"sistem":"Batı","olay":f"{p}, {target} ile {name[ang]}","gunler":q,"alan":area,"agirlik":weight,"herkeste":common})
        for target,x,angs in pts:
            corner=target in("Tepe Noktası","Yükselen")
            for ang,area in angs.items():
                if p=="Jüpiter" and (ang and not corner): continue
                add(target,x,ang,area,(1 if corner else .5) if p=="Jüpiter" else (2.5 if p=="Satürn" else 3) if corner else 2 if ang==0 else 1.5,False)
        for ang,weight in own[p].items(): add(f"doğumdaki {p}",g[p]["lon"],ang,"kendilik",weight,True)
    return ev
def progressed(utc,hour):
    """Secondary progressions: one day after birth stands for one year of life."""
    t=E.to_time(utc); s=[E.longitude(A.Body.Sun,t.AddDays(i)) for i in range(END+1)]; ev=[]
    for i in range(END):
        if s[i]//30!=s[i+1]//30:
            a=i+(30-s[i]%30)/((s[i+1]-s[i])%360); ev.append({"sistem":"İlerletilmiş harita","olay":f"ilerletilmiş Güneş {E.SIGNS[int(s[i+1]//30)]} burcuna geçiyor","gunler":[a*YEAR],"alan":"kendilik","agirlik":2,"herkeste":False})
    if hour:
        for ph,nm in((0,"yeni ay: yeni bir 30 yıllık döngü"),(180,"dolunay: emeğin görünür olduğu dönem")):
            x=A.SearchMoonPhase(ph,t,40)
            while x and x.ut-t.ut<END:
                ev.append({"sistem":"İlerletilmiş harita","olay":f"ilerletilmiş {nm}","gunler":[(x.ut-t.ut)*YEAR],"alan":"kendilik","agirlik":2,"herkeste":False}); x=A.SearchMoonPhase(ph,x.AddDays(20),40)
    return ev
def vedic_periods(v,born):
    out=[]; asc=v["yukselen"]["sign"]
    for m in v["dasha"]:
        a=(date.fromisoformat(m["bas"])-born).days/YEAR; b=(date.fromisoformat(m["bit"])-born).days/YEAR; p=m["gezegen"]
        if a>END: break
        rules=[(s-asc)%12+1 for s in range(12) if RULER[s]==p]; pos=v["gezegenler"].get(p); ev=(pos["sign"]-asc)%12+1 if pos else None
        out.append({"gezegen":p,"bas_yas":round(max(a,0),1),"bit_yas":round(b,1),"bas":m["bas"],"bit":m["bit"],"bulundugu_ev":ev,"yonettigi_evler":rules})
    return out
def forward(yang,gender): return yang==(gender=="erkek")
def luck_pillars(b,utc,gender):
    """BaZi ten-year pillars. Three days to the nearest solar-month boundary count as one year."""
    t=E.to_time(utc); L=E.longitude(A.Body.Sun,t); q=(L-315)%30; fw=forward(b["yil"]["yang"],gender)
    x=A.SearchSunLongitude((L-q+30)%360,t,34) if fw else A.SearchSunLongitude((L-q)%360,t.AddDays(-34),35)
    start=abs(x.ut-t.ut)/3; dm=b["gun"]["i"]%10; out=[]
    for k in range(9):
        i=(b["ay"]["i"]+(k+1)*(1 if fw else -1))%60; p=E.pillar(i); a=start+10*k
        if a>END: break
        out.append({"bas_yas":round(a,1),"bit_yas":round(a+10,1),"govde":p["govde"],"dal":p["dal"],"element":p["element"],"dal_element":p["dal_element"],"on_tanri":G.god(dm,i%10),"dal_on_tanri":G.god(dm,G.HID[i%12][0])})
    return out
def ziwei_decades(z,yang,gender):
    """Counted in the Chinese way, where a newborn is one; the ages below are already Western."""
    s=int(z["buro"].split()[1])-1; d=-1 if forward(yang,gender) else 1; out=[]
    for k in range(9):
        p=F.PAL[(d*k)%12]; q=z["saraylar"][p]
        if s+10*k>END: break
        out.append({"bas_yas":s+10*k,"bit_yas":s+10*k+10,"saray":p,"yildizlar":q["yildizlar"],"donusum":q["donusum"]})
    return out
def pinnacles(d):
    one=lambda n:E.reduce(n,()); m,g,y=one(d.month),one(d.day),one(d.year); e=36-one(m+g+y)
    a,b=E.reduce(m+g),E.reduce(g+y); n=[a,b,E.reduce(a+b),E.reduce(m+y)]; c=[abs(m-g),abs(g-y)]; c+=[abs(c[0]-c[1]),abs(m-y)]
    return [{"bas_yas":s,"bit_yas":f,"zirve":x,"sinav":q} for s,f,x,q in zip([0,e,e+9,e+18],[e,e+9,e+18,None],n,c)]
def near(ev,a,w=1.0): return [e for e in ev if e["yas"]-w<=a<=e["bit_yas"]+w]
def score(es):
    n=len({e["sistem"] for e in es}); return sum(e["agirlik"] for e in es)*(1+.25*(n-1)),n
def turning_points(ev,age,count=7,gap=3.5):
    grid=[a/2 for a in range(10,2*80+1)]; sc={a:score(near(ev,a)) for a in grid}; left=dict(sc); out=[]
    while left and len(out)<count:
        a=max(left,key=lambda x:(left[x][0],-x)); es=sorted(near(ev,a),key=lambda e:-e["agirlik"]); s,n=sc[a]
        left={k:v for k,v in left.items() if abs(k-a)>=gap}
        if n<2: continue
        ar={k:sum(e["agirlik"] for e in es if e["alan"]==k) for k in AREAS}
        out.append({"yas":a,"puan":round(s,1),"sistem_sayisi":n,"ayni_yogunlukta_yas_yuzde":round(100*sum(v[0]>=s for v in sc.values())/len(sc)),"gecmis":a<age-1,"simdi":abs(a-age)<=1,
          "alanlar":[k for k in sorted(ar,key=lambda k:-ar[k]) if ar[k]],"olaylar":[{k:e[k] for k in("sistem","olay","yas","bit_yas","herkeste")} for e in es]})
    return sorted(out,key=lambda x:x["yas"])
def life(d,w,utc,local,today,gender=None):
    """w: Western chart; the noon chart when the hour is unknown."""
    hour=not d["girdi"]["saat_bilinmiyor"]; born=local.date(); age=(today-born).days/YEAR; P={"numeroloji":pinnacles(born)}; ev=transits(utc,w,hour)+progressed(utc,hour)
    chg=lambda sy,txt,a,area,w: ev.append({"sistem":sy,"olay":txt,"gunler":[a*YEAR],"alan":area,"agirlik":w,"herkeste":False})
    for p in P["numeroloji"][1:]: chg("Numeroloji",f'{p["zirve"]} zirvesi başlıyor',p["bas_yas"],None,1.5)
    yang=d["bazi"]["yil"].get("yang")
    if hour:
        P["vedik"]=vedic_periods(d["vedik"],born)
        for p in P["vedik"][1:]: chg("Vedik",f'{p["gezegen"]} dönemi başlıyor',p["bas_yas"],HOUSE_AREA.get(p["bulundugu_ev"]) or next((HOUSE_AREA[h] for h in(10,7,4,1) if h in p["yonettigi_evler"]),None),2.5)
    if gender and yang is not None and "i" in d["bazi"]["ay"] and "i" in d["bazi"]["gun"]:
        P["bazi"]=luck_pillars(d["bazi"],utc,gender)
        for p in P["bazi"]: chg("BaZi",f'{p["govde"]} {p["dal"]} on yılı başlıyor ({p["on_tanri"]})',p["bas_yas"],GOD_AREA.get(p["on_tanri"]),2)
        if hour:
            P["ziwei"]=ziwei_decades(d["ziwei"],yang,gender)
            for p in P["ziwei"][1:]: chg("Zi Wei",f'{p["saray"]} on yılı başlıyor',p["bas_yas"],PALACE_AREA.get(p["saray"]),1.5)
    for e in ev:
        q=e.pop("gunler"); e["yas"]=round(q[0]/YEAR,1); e["bit_yas"]=round(q[-1]/YEAR,1); e["bas"]=(born+timedelta(days=round(q[0]))).isoformat(); e["bit"]=(born+timedelta(days=round(q[-1]))).isoformat()
    ev=sorted((e for e in ev if e["yas"]<=END),key=lambda e:e["yas"])
    return {"yas":round(age,1),"cinsiyet_verildi":bool(gender),"donemler":P,"kirilmalar":turning_points(ev,age),"alanlar":{k:[e for e in ev if e["alan"]==k and not e["herkeste"] and e["agirlik"]>=1] for k in AREAS},
            "herkeste":[e for e in ev if e["herkeste"] and e["agirlik"]>=1],"egri":[[a/2,round(score(near(ev,a/2))[0],1)] for a in range(0,2*END+1)]}
