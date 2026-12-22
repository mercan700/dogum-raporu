"""Scores each system on shared axes, standardises against random births, finds agreement."""
import json,random,statistics as S,pathlib,sys
from datetime import datetime,timedelta,timezone
import engine as E, engine2 as F, meanings as M
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
POP=pathlib.Path(__file__).parents[1]/"data"/"population.json"; TH=0.5; AX=range(8)
def wmean(items):
    w=sum(x for x,_ in items); return [sum(x*v[i] for x,v in items)/w for i in AX] if w else None
def raw(d,timeless=False):
    """timeless: leave out everything that needs the birth hour."""
    g=d["bati"]["gezegenler"]; sv=M.SIGN_V
    out={"Batı":wmean([(3,sv[g["Güneş"]["sign"]]),(3,sv[g["Ay"]["sign"]]),(1,sv[g["Merkür"]["sign"]]),(1,sv[g["Venüs"]["sign"]]),(1,sv[g["Mars"]["sign"]])]+([] if timeless else [(2,sv[d["bati"]["yukselen"]["sign"]]),(1,M.HOUSE_V[g["Güneş"]["ev"]-1]),(1,M.HOUSE_V[g["Ay"]["ev"]-1])]))}
    out["Yıldızlar"]=wmean([(2-h["orb"]/1.5,M.STAR[h["yildiz"]][1]) for h in d["yildizlar"]["kavusumlar"] if not(timeless and h["nokta"] in("Ay","Yükselen","Tepe Noktası"))])
    out["Yıldızname"]=list(sv[d["ebced"]["burc_no"]]) if d.get("ebced") else None
    n=d["numeroloji"]; out["Numeroloji"]=wmean([(2,M.NUM[n["yasam_yolu"]][1]),(1,M.NUM[n["dogum_gunu"]][1]),(1,M.NUM[n["isim_pisagor"]][1])])
    b=d["bazi"]; el=dict(b["elementler"])
    if timeless: el[b["saat"]["element"]]-=1; el[b["saat"]["dal_element"]]-=1
    out["BaZi"]=wmean([(4,M.DM[b["gun"]["govde"]][1])]+[(c,M.ELEM[k][1]) for k,c in el.items() if c])
    v=d["vedik"]; out["Vedik"]=wmean([(2,sv[v["gezegenler"]["Güneş"]["sign"]]),(3,sv[v["gezegenler"]["Ay"]["sign"]])]+([] if timeless else [(3,sv[v["yukselen"]["sign"]])]))
    z=d["ziwei"]; ls=z["hayat_yildizlari"]; ks=z["saraylar"]["Kariyer"]["yildizlar"]
    out["Zi Wei"]=wmean([(3/len(ls),M.ZW[s][1]) for s in ls]+[(1/len(ks),M.ZW[s][1]) for s in ks])
    h=d["human_design"]; out["Human Design"]=wmean([(2,M.HD_T[h["tip"]][1]),(2,M.HD_A[h["otorite"]][1])]+[(1,M.HD_L[int(x)][1]) for x in h["profil"].split("/")])
    out["Maya ve tarot"]=wmean([(2,M.MAYA[d["maya"]["no"]][1])]+[(2/len(d["tarot"]),M.TAROT[c][1]) for c in d["tarot"]])
    if timeless: out["Zi Wei"]=None
    return out
def extra(u,l,w,lon):
    b=E.bazi(u,l,lon); hour=b["saat"]["i"]%12
    return {"bazi":b,"vedik":F.vedic(u,w),"ziwei":F.ziwei(l.date(),hour),"human_design":F.human_design(u),"maya":F.maya(l.date()),"tarot":F.tarot(l.date())}
def one(a):
    m,nm,yb=a; u=datetime(1960,1,1,tzinfo=timezone.utc)+timedelta(minutes=m); l=u+timedelta(hours=2)
    w=E.western(u,39.0,35.0); num=E.numerology("Ali",l,2026); num["isim_pisagor"]=nm
    d=({"bati":w,"yildizlar":E.fixed_stars(u,w),"ebced":{"burc_no":yb},"numeroloji":num,**extra(u,l,w,35.0)}); return {"tam":raw(d),"saatsiz":raw(d,True)}
def build(n=1500,seed=7):
    r=random.Random(seed); jobs=[(r.randrange(50*525960),r.randrange(1,10),r.randrange(12)) for _ in range(n)]
    with ProcessPoolExecutor(4) as ex: rows=list(ex.map(one,jobs,chunksize=50))
    POP.parent.mkdir(exist_ok=True); POP.write_text(json.dumps({t:[{k:v and [round(x,3) for x in v] for k,v in x[t].items()} for x in rows] for t in("tam","saatsiz")},ensure_ascii=False),encoding="utf-8")
def judge(r,stats):
    z={k:[round((v[i]-stats[k][i][0])/stats[k][i][1],2) for i in AX] for k,v in r.items() if v}; res=[]
    for i,(key,p,m) in enumerate(M.AXES):
        up=[k for k in z if z[k][i]>=TH]; dn=[k for k in z if z[k][i]<=-TH]; hi,lo=(up,dn) if len(up)>=len(dn) else (dn,up)
        res.append({"eksen":f"{p} / {m}","yon":p if hi is up else m,"arti":up,"eksi":dn,
          "sonuc":"ortak" if 2*len(hi)>=len(z) and 3*len(lo)<=len(hi) else "çelişki" if len(lo)>=2 or (lo and len(hi)-len(lo)<=1) else "belirsiz"})
    return z,res
@lru_cache(None)
def load(): return json.loads(POP.read_text(encoding="utf-8"))
def compare(d,r=None):
    """r: ready-made timeless scores for a birth with an unknown hour."""
    pop=load()["saatsiz" if r else "tam"]; r=r or raw(d)
    st={k:[(S.mean(c),S.pstdev(c) or 1) for c in ([x[k][i] for x in pop if x[k]] for i in AX)] for k in r if r[k]}
    z,res=judge(r,st); have={k for k in r if r[k]}
    mine=sum(x["sonuc"]=="ortak" for x in res)
    # same set of systems for a fair baseline
    fair=[{k:v for k,v in x.items() if k in have} for x in pop if all(x[k] for k in have)]
    cnt=[sum(y["sonuc"]=="ortak" for y in judge(x,st)[1]) for x in fair]
    return {"z":z,"eksenler":res,"sahte_test":{"ortak":mine,"rastgele_ortalama":round(S.mean(cnt),2),"rastgele_en_az_bu_kadar_yuzde":round(100*sum(c>=mine for c in cnt)/len(cnt),1),"ornek":len(cnt)}}
if __name__=="__main__": build()
