"""Usage: chart.py --birth 1990-05-17T14:20 --lat 41.0 --lon 29.0 --name Ali --name-ar علي --mother-ar "فاطمة" --margin 15 --out x.json
Hour unknown: give the date alone (--birth 1990-05-17). Works with the Python standard library, nothing to install."""
import argparse,json,itertools,pathlib,sys
from datetime import date,timedelta
import engine as E,engine2 as F,engine3 as G,compare as C,timeless as T,life as Y
sys.stdout.reconfigure(encoding="utf-8"); p=argparse.ArgumentParser(); a=p.add_argument
a("--birth",required=True); a("--tz",default="Europe/Istanbul"); a("--lat",type=float,required=True); a("--lon",type=float,required=True); a("--place",default="")
a("--name",required=True); a("--name-ar"); a("--mother-ar",help="spellings separated by |, preferred first"); a("--margin",type=int,default=0,help="uncertainty in minutes"); a("--gender",choices=["kadin","erkek"],help="used only for the direction of the ten-year periods in BaZi and Zi Wei; leave out if not given"); a("--out",required=True)
o=p.parse_args(); UNK="T" not in o.birth and ":" not in o.birth; l,u=E.local_to_utc(o.birth+("T12:00" if UNK else ""),o.tz); y=date.today().year
def core(l,u):
    w=E.western(u,o.lat,o.lon); return {"bati":w,"yildizlar":E.fixed_stars(u,w),**C.extra(u,l,w,o.lon)}
G0={"dogum":o.birth,"yer":o.place,"lat":o.lat,"lon":o.lon,"isim":o.name,"pay_dk":o.margin,"saat_bilinmiyor":UNK}
B={"numeroloji":E.numerology(o.name,l,y)}
if o.name_ar and o.mother_ar:
    n=E.abjad(o.name_ar); v=[{"yazim":m,"anne":E.abjad(m),"toplam":n+E.abjad(m),"burc":E.SIGNS[E.yildizname(n+E.abjad(m))]} for m in o.mother_ar.split("|")]
    B["ebced"]={"isim_yazim":o.name_ar,"isim":n,"secenekler":v,"burc_no":E.yildizname(v[0]["toplam"]),"burc":v[0]["burc"]}
def write(d):
    pathlib.Path(o.out).write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps({"yazildi":o.out,"saglam_ortak":d["saglam_ortak"],"belirsiz":d.get("belirsiz")},ensure_ascii=False))
if UNK:
    c,day,hd=T.build(core,l,u); d={"girdi":G0,**c,**B,"saturn_donusu":E.saturn_return(u)}
    t=F.timing(u,l,day[12]["bati"],date.today()); t.pop("profeksiyon"); t["transitler"]=[x for x in t["transitler"] if x["nokta"] not in T.ANG]; d["zamanlama"]=t; d["yasam"]=Y.life(d,day[12]["bati"],u,l,date.today(),o.gender)
    b,v,h=d["bati"]["gezegenler"],d["vedik"],d["human_design"]; f={}
    if "burc" in b["Güneş"]: f["gunes"]=b["Güneş"]["burc"]
    if "burc" in b["Ay"]: f["ay"]=b["Ay"]["burc"]
    if "nakshatra" in v: f["konak"]=v["nakshatra"]
    if hd: f["hd"]=f'{h["tip"]}, {h["otorite"]}, {h["profil"]}'
    if "ay_fazi" in d["derin"]: f["faz"]=d["derin"]["ay_fazi"]
    f["gun"]=d["bazi"]["gun"]["govde"]; f["maya"]=d["maya"]["isaret"]; d["derin"]["nadirlik"]=G.rarity(f)
    def comp(yb):
        base=dict(B)
        if yb: base["ebced"]={"burc_no":E.SIGNS.index(yb)}
        return C.compare(None,T.scores(day,base,hd))
    d["karsilastirma"]=comp(None); alt=[]
    for v in (B["ebced"]["secenekler"] if "ebced" in B else [None]):
        t=comp(v and v["burc"]); alt.append({"yazim":v and v["yazim"],"burc":v and v["burc"],"ortak":[x["yon"] for x in t["eksenler"] if x["sonuc"]=="ortak"],"yuzde":t["sahte_test"]["rastgele_en_az_bu_kadar_yuzde"]})
    d["saglamlik"]=alt; d["saglam_ortak"]=[y for y in alt[0]["ortak"] if all(y in x["ortak"] for x in alt)]
    write(d); sys.exit()
d={"girdi":{**G0,"utc":u.isoformat()},**core(l,u),
   **B,"saturn_donusu":E.saturn_return(u),"gokyuzu":E.sky(u,o.lat,o.lon)}
d["zamanlama"]=F.timing(u,l,d["bati"],date.today())
now=date.today().isoformat(); m=next((x for x in d["vedik"]["dasha"] if x["bas"]<=now<x["bit"]),None)
if m: d["zamanlama"]["dasha"]={"ana":m["gezegen"],"bas":m["bas"],"bit":m["bit"],"alt":[x for x in m["alt"] if x[2]>now][:3]}
if o.margin:
    s=[]
    for m in range(-o.margin,o.margin+1,5):
        c=core(l+timedelta(minutes=m),u+timedelta(minutes=m)); g=c["bati"]["gezegenler"]
        s.append({"dk":m,"yukselen":c["bati"]["yukselen"]["burc"],"tepe":c["bati"]["tepe"]["burc"],"gunes_ev":g["Güneş"]["ev"],"ay_ev":g["Ay"]["ev"],"bazi_saat":c["bazi"]["saat"]["dal"],"vedik_yukselen":c["vedik"]["yukselen"]["burc"],"nakshatra":c["vedik"]["nakshatra"],"ziwei":" ve ".join(c["ziwei"]["hayat_yildizlari"]),"hd_tip":c["human_design"]["tip"]+", "+c["human_design"]["otorite"],"hd_profil":c["human_design"]["profil"]})
    d["hassasiyet"]={k:[(list(q)[0]["dk"],kk) for kk,q in itertools.groupby(s,key=lambda x:x[k])] for k in list(s[0])[1:]}
d["derin"]=G.deep(d,u,l); d["yasam"]=Y.life(d,d["bati"],u,l,date.today(),o.gender)
d["karsilastirma"]=C.compare(d)
# robustness: repeat with every name spelling and with the edges of the time window
alt=[]
for m in sorted({-o.margin,0,o.margin}):
    c={**d,**core(l+timedelta(minutes=m),u+timedelta(minutes=m))}
    for v in (d["ebced"]["secenekler"] if "ebced" in d else [None]):
        if v: c["ebced"]={"burc_no":E.SIGNS.index(v["burc"])}
        t=C.compare(c); alt.append({"dk":m,"yazim":v and v["yazim"],"burc":v and v["burc"],"ortak":[x["yon"] for x in t["eksenler"] if x["sonuc"]=="ortak"],"yuzde":t["sahte_test"]["rastgele_en_az_bu_kadar_yuzde"]})
d["saglamlik"]=alt; d["saglam_ortak"]=[y for y in alt[0]["ortak"] if all(y in x["ortak"] for x in alt)]
write(d)
