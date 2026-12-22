"""Deeper layers: ten gods, navamsa and karakas, Nine Star Ki, Gene Keys spheres, element balance, moon phase, rarity."""
import json,math,random,pathlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime,timedelta,timezone
import astronomy as A
import engine as E, engine2 as F
FEAT=pathlib.Path(__file__).parents[1]/"data"/"features.json"
# hidden stems per branch, main one first (Rat..Pig)
HID=[[9],[5,9,7],[0,2,4],[1],[4,1,9],[2,6,4],[3,5],[5,3,1],[6,8,4],[7],[4,7,3],[8,0]]
GOD={(0,1):"Dost",(0,0):"Rakip",(1,1):"Yaratıcı",(1,0):"Asi",(2,1):"Dolaylı Servet",(2,0):"Düzenli Servet",(3,1):"Savaşçı",(3,0):"Yönetici",(4,1):"Sıra Dışı Bilge",(4,0):"Öğretmen"}
def god(dm,s): return GOD[((s//2-dm//2)%5,int(s%2==dm%2))]
def ten_gods(b):
    dm=b["gun"]["i"]%10; out={}
    for k in("yil","ay","gun","saat"):
        i=b[k]["i"]; out[k]={"govde":None if k=="gun" else god(dm,i%10),"dal":[god(dm,s) for s in HID[i%12]]}
    return out
def navamsa(L): return int(L*9%360//30)
def vedic_deep(v):
    g=v["gezegenler"]; seven=["Güneş","Ay","Merkür","Venüs","Mars","Jüpiter","Satürn"]
    o=sorted(seven,key=lambda n:-(g[n]["lon"]%30)); asc=navamsa(v["yukselen"]["lon"])
    return {"navamsa":{n:E.SIGNS[navamsa(g[n]["lon"])] for n in seven},"navamsa_yukselen":E.SIGNS[asc],"navamsa_yukselen_sinira_derece":round(min(v["yukselen"]["lon"]%(10/3),10/3-v["yukselen"]["lon"]%(10/3)),3),"atmakaraka":o[0],"darakaraka":o[-1]}
KI=["","1 Su","2 Toprak","3 Ağaç","4 Ağaç","5 Toprak","6 Metal","7 Metal","8 Toprak","9 Ateş"]
def nine_star(b,utc,local):
    y=local.year-(1 if b["yil"]["i"]!=(local.year-4)%60 else 0); s=(2-y)%9 or 9
    m=(b["ay"]["i"]%12-2)%12; first={1:8,4:8,7:8,2:2,5:2,8:2,3:5,6:5,0:5}[s%9]; ms=(first-m-1)%9+1
    return {"ana":KI[s],"karakter":KI[ms]}
def gene_keys(h):
    k,t=h["kisilik"],h["tasarim"]; f=lambda x:f"{x[0]}.{x[1]}"
    return {"hayat isi":f(k["Güneş"]),"gelisim":f(k["Dünya"]),"isilti":f(t["Güneş"]),"amac":f(t["Dünya"])}
EL=["Ateş","Toprak","Hava","Su"]
def balance(w):
    c=Counter(EL[w["gezegenler"][n]["sign"]%4] for n,_ in E.BODIES); c[EL[w["yukselen"]["sign"]%4]]+=1; return {e:c[e] for e in EL}
PH=["Yeni ay","Hilal","İlk dördün","Şişkin ay","Dolunay","Yayan ay","Son dördün","Balzamik ay"]
def phase(w): return PH[int(((w["gezegenler"]["Ay"]["lon"]-w["gezegenler"]["Güneş"]["lon"])%360)//45)]
def features(w,x):
    g=w["gezegenler"]; h=x["human_design"]
    return {"gunes":g["Güneş"]["burc"],"ay":g["Ay"]["burc"],"yukselen":w["yukselen"]["burc"],"uclu":g["Güneş"]["sign"]==g["Merkür"]["sign"]==g["Venüs"]["sign"],
      "gun":x["bazi"]["gun"]["govde"],"eksik":[k for k,c in x["bazi"]["elementler"].items() if not c],"hd":f'{h["tip"]}, {h["otorite"]}, {h["profil"]}',"konak":x["vedik"]["nakshatra"],"ziwei":" ".join(sorted(x["ziwei"]["hayat_yildizlari"])),"maya":x["maya"]["isaret"],"faz":phase(w)}
def _one(m):
    import compare as C
    u=datetime(1960,1,1,tzinfo=timezone.utc)+timedelta(minutes=m); l=u+timedelta(hours=2); w=E.western(u,39.,35.); return features(w,C.extra(u,l,w,35.))
def build(n=6000,seed=5):
    r=random.Random(seed); jobs=[r.randrange(50*525960) for _ in range(n)]
    with ProcessPoolExecutor(4) as ex: rows=list(ex.map(_one,jobs,chunksize=100))
    FEAT.write_text(json.dumps(rows,ensure_ascii=False),encoding="utf-8")
def rarity(f):
    pop=json.loads(FEAT.read_text(encoding="utf-8")); n=len(pop); p={k:sum(x[k]==v for x in pop)/n for k,v in f.items()}
    big=p["gunes"]*p["ay"]*p["yukselen"] if {"gunes","ay","yukselen"}<=set(p) else 0
    return {"yuzde":{k:round(100*v,1) for k,v in p.items()},"gunes_ay_yukselen_kacta_bir":round(1/big) if big else None,"ornek":n}
def deep(d,utc,local):
    x={k:d[k] for k in("bazi","vedik","ziwei","human_design","maya")}
    return {"on_tanri":ten_gods(d["bazi"]),"vedik_derin":vedic_deep(d["vedik"]),"dokuz_yildiz":nine_star(d["bazi"],utc,local),"gene_keys":gene_keys(d["human_design"]),"element_dengesi":balance(d["bati"]),"ay_fazi":phase(d["bati"]),"nadirlik":rarity(features(d["bati"],x))}
if __name__=="__main__": build()
