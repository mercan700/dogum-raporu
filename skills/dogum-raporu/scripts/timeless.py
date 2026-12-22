"""Birth hour unknown: keep only what stays the same all day, list the rest under `belirsiz`."""
import copy
from datetime import timedelta
import compare as C, engine3 as G
ANG={"Ay","Yükselen","Tepe Noktası"}
def merge(xs,path="",un=None):
    """Values equal in every sample stay; short differing values are listed as options."""
    if all(x==xs[0] for x in xs): return xs[0]
    if all(isinstance(x,dict) for x in xs):
        out={}
        for k in xs[0]:
            if all(k in x for x in xs):
                v=merge([x[k] for x in xs],f"{path}.{k}".strip("."),un)
                if v is not None: out[k]=v
        return out
    if all(isinstance(x,str) for x in xs) and len(set(xs))<=4 and not path.endswith("derece"): un[path]=list(dict.fromkeys(xs))
    return None
def strip(c):
    c=copy.deepcopy(c); w=c["bati"]
    for k in("yukselen","tepe","evler","gunduz_dogumu","gunes_yuksekligi","sans_noktasi","ruh_noktasi"): w.pop(k)
    for v in w["gezegenler"].values(): v.pop("ev")
    b=c["bazi"]; h=b.pop("saat"); b.pop("saat_duvar_saatiyle"); b.pop("gercek_gunes_saati")
    for k in("element","dal_element"): b["elementler"][h[k]]-=1
    c["vedik"].pop("yukselen"); c["vedik"].pop("dasha"); c["vedik"].pop("pada"); c.pop("ziwei")
    return c
def deep(full,c,utc,local):
    d=full; b=d["bazi"]; w=d["bati"]; s=G.ten_gods(b); s.pop("saat"); v=G.vedic_deep(d["vedik"])
    e=G.balance(w); e[G.EL[w["yukselen"]["sign"]%4]]-=1
    return {"on_tanri":s,"vedik_derin":{k:v[k] for k in("navamsa","atmakaraka","darakaraka")},"dokuz_yildiz":G.nine_star(b,utc,local),"gene_keys":G.gene_keys(d["human_design"]),"element_dengesi":e,"ay_fazi":G.phase(w)}
def build(core,l,u):
    """core(l,u) gives one full set of charts; sample the civil day every hour."""
    d0=l.replace(hour=0,minute=0); off=u-l; rows=[]; day=[]
    for m in [*range(0,1440,60),1439]:
        a=d0+timedelta(minutes=m); b=(a+off); f=core(a,b); day.append(f); rows.append({**strip(f),"derin":deep(f,None,b,a)})
    un={}; asp=[]; st=[]
    for r in rows:
        r["_a"]={(x["a"],x["b"],x["tip"]) for x in r["bati"].pop("acilar") if not {x["a"],x["b"]}&ANG}
        r["_s"]={(x["yildiz"],x["nokta"]) for x in r.pop("yildizlar")["kavusumlar"] if x["nokta"] not in ANG}
    asp=set.intersection(*[r.pop("_a") for r in rows]); st=set.intersection(*[r.pop("_s") for r in rows])
    noon=day[12]; d=merge(rows,"",un)
    d["bati"]["acilar"]=[x for x in noon["bati"]["acilar"] if (x["a"],x["b"],x["tip"]) in asp]
    d["yildizlar"]={"kavusumlar":[x for x in noon["yildizlar"]["kavusumlar"] if (x["yildiz"],x["nokta"]) in st]}
    h=d["human_design"]; keep=all(k in h for k in("tip","otorite","profil"))
    d["belirsiz"]=un; return d,day,keep
def scores(day,base,hd):
    """Average the timeless scores over the day, so a Moon that changes sign counts for both signs."""
    rs=[C.raw({**x,**base},True) for x in day]; out={}
    for k in rs[0]:
        v=[r[k] for r in rs if r[k]]
        out[k]=[sum(c)/len(v) for c in zip(*v)] if len(v)==len(rs) else None
    if not hd: out["Human Design"]=None
    return out
