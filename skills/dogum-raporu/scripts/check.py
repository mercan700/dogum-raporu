"""Checks reading.json against the calculated data before the page is written."""
import re
import engine as E,meanings as M
KEYS={"giris":str,"ozet":list,"profil":list,"tavsiye":list,"sistemler":list,"surpriz":list,"takvim":list,"sorular":list}
PL=[n for n,_ in E.BODIES]
def texts(x):
    if isinstance(x,str): yield x
    elif isinstance(x,dict):
        for v in x.values(): yield from texts(v)
    elif isinstance(x,list):
        for v in x: yield from texts(v)
SURE=r"\b(öleceksin|hastalanacaksın|boşanacaksın|evleneceksin|kovulacaksın|zengin olacaksın|iflas edeceksin|çocuğun olacak|kaza geçireceksin)\b"
# words a reader without any background would stumble on; allowed only in `kaynak`, `sistemler` and `surpriz`
TERMS=re.compile(r"\b(BaZi|Zi ?[Ww]ei|Human Design|Gene Keys|Vedik|[Nn]avamsa|[Nn]akshatra|[Ee]bced|[Yy]ıldızname|[Nn]umeroloji\w*|Maya|Generator|Manifest\w+|Projektör|[Ss]akral|[Yy]ükselenin\w*|[Yy]ükselen (?:burc\w*|"+"|".join(E.SIGNS)+r")|Tepe [Nn]oktası|[Yy]aşam yolu\w*|(?:birinci|ikinci|üçüncü|dördüncü|beşinci|altıncı|yedinci|sekizinci|dokuzuncu|onuncu|on birinci|on ikinci) ev(?:de|in|inde)?|kavuşum|transit\w*|"+"|".join([*E.STEMS,*M.ZW,*PL[2:],*E.SIGNS])+r")(?![\w])|\b[1-6]/[1-6]\b")
def plain(r):
    yield from texts([r["giris"],r["ozet"],r["takvim"],r["sorular"]])
    for x in [*r["profil"],*r["tavsiye"]]: yield from texts({k:v for k,v in x.items() if k!="kaynak"})
    yield from texts(r.get("yasam",{}))
def plain_problems(d,r):
    out=[]; me=d["girdi"].get("isim","")
    for t in plain(r):
        for m in TERMS.finditer(t):
            if m.group(0) not in me.split(): out.append(f"terim var, sade söyle ya da kaynak'a taşı ({m.group(0)}): {t[:70]}")
        for s in re.split(r"(?<=[.!?])\s+",t):
            if len(s.split())>24: out.append(f"cümle uzun, böl ({len(s.split())} kelime): {s[:70]}")
    if len(r["giris"].split())>60: out.append("giris en çok 60 kelime olmalı")
    if not 4<=len(r["ozet"])<=7: out.append("ozet 4 ile 7 madde olmalı")
    return out
def life_problems(y,t):
    if not isinstance(t,dict) or not isinstance(t.get("giris"),str) or any(not isinstance(t.get(k),list) or not t[k] for k in("donemler","kirilmalar","alanlar")): return ["yasam: giris, donemler, kirilmalar ve alanlar gerekli"]
    num=lambda a:isinstance(a,(int,float)); out=[]
    for x in t["donemler"]:
        if not {"yas","baslik","metin"}<=set(x) or not isinstance(x["metin"],list) or not isinstance(x["yas"],list) or len(x["yas"])!=2 or not all(map(num,x["yas"])): out.append("yasam.donemler: yas [baş, son], baslik ve metin listesi gerekli")
    want=[k["yas"] for k in y["kirilmalar"]]; got=[x.get("yas") for x in t["kirilmalar"]]
    if sorted(got,key=str)!=sorted(want,key=str): out.append(f"yasam.kirilmalar yaşları {want} olmalı, metinde {got}")
    if any(not isinstance(x.get("metin"),list) or "baslik" not in x for x in t["kirilmalar"]): out.append("yasam.kirilmalar: baslik ve metin listesi gerekli")
    ev=[(e["yas"],e["bit_yas"]) for v in [*y["alanlar"].values(),y["herkeste"]] for e in v]+[(p["bas_yas"],p["bas_yas"]) for v in y["donemler"].values() for p in v]
    for x in t["alanlar"]:
        if not {"ad","metin","liste"}<=set(x) or not isinstance(x["metin"],list) or any(not isinstance(q,list) or len(q)!=2 or not num(q[0]) for q in x["liste"]): out.append("yasam.alanlar: ad, metin listesi ve [yaş, metin] listesi gerekli"); continue
        out+=[f'yasam {x["ad"]}: {a} yaşında hesaplanan bir olay yok' for a,_ in x["liste"] if not any(s-1<=a<=e+1 for s,e in ev)]
    return out+[f"kesin kehanet var: {q[:70]}" for q in texts(t) if re.search(SURE,q,re.I)]
def problems(d,r):
    out=[f"'{k}' eksik ya da türü yanlış" for k,t in KEYS.items() if not isinstance(r.get(k),t) or not r[k]]
    if out: return out
    for i,x in enumerate(r["profil"]):
        if not isinstance(x,dict) or not isinstance(x.get("metin"),list) or not {"baslik","kaynak"}<=set(x): out.append(f"profil[{i}]: baslik, metin listesi ve kaynak gerekli")
    for i,x in enumerate(r["tavsiye"]):
        if not isinstance(x.get("kaynak"),str): out.append(f"tavsiye[{i}]: kaynak gerekli")
        if not isinstance(x.get("metin"),list) or not isinstance(x.get("liste"),list) or not isinstance(x.get("son",[]),list): out.append(f"tavsiye[{i}]: metin, liste ve son birer liste olmalı")
        elif any(not isinstance(q,list) or len(q)!=2 for q in x["liste"]): out.append(f"tavsiye[{i}].liste: her öğe [etiket, metin] olmalı")
    for x in r["sistemler"]:
        if not {"ad","nedir","maddeler","kiyas"}<=set(x) or any(not {"ad","genel","sende"}<=set(q) for q in x.get("maddeler",[])): out.append(f"sistemler: {x.get('ad')} için ad, nedir, maddeler (ad, genel, sende) ve kiyas gerekli")
    if any(not isinstance(q,list) or len(q)!=2 for q in r["takvim"]): out.append("takvim: her öğe [ne zaman, metin] olmalı")
    if out: return out
    n=len(" ".join(q for x in r["profil"] for q in x["metin"]).split())
    if not 400<=n<=800: out.append(f"profil {n} kelime, 400 ile 800 arasında olmalı")
    out+=plain_problems(d,r)
    if "yasam" in d: out+=life_problems(d["yasam"],r.get("yasam"))
    w,v,nv=d["bati"],d["vedik"],d["derin"]["vedik_derin"]; ok={}
    for p in PL: ok[p]={q["burc"] for q in(w["gezegenler"][p],v["gezegenler"][p]) if "burc" in q}|({nv["navamsa"][p]} if p in nv.get("navamsa",{}) else set())
    ok["Yükselen"]={w["yukselen"]["burc"],v["yukselen"]["burc"],nv["navamsa_yukselen"]} if "yukselen" in w else set()
    sg="|".join(E.SIGNS); unk=d["girdi"]["saat_bilinmiyor"]; num=d["numeroloji"]
    for t in texts(r):
        if "—" in t: out.append(f"uzun tire var: {t[:70]}")
        for p,s in re.findall(rf"\b({'|'.join(PL)})(?:['’]\w+)?,? ({sg})\b",t)+[("Yükselen",s) for s in re.findall(rf"\b[Yy]ükselen(?:in|i|iniz)?,? ({sg})\b",t)]+[("Yükselen",s) for s in re.findall(rf"\b({sg}) yükselen",t)]:
            if s not in ok[p]: out.append(f"{p} {s} hesapta yok (olabilecekler: {', '.join(sorted(ok[p])) or 'hiçbiri'}): {t[:70]}")
        for q in re.findall(r"[Yy]aşam yolu(?:n|nun)? (\d+)",t):
            if int(q)!=num["yasam_yolu"]: out.append(f"yaşam yolu {num['yasam_yolu']} olmalı: {t[:70]}")
        if unk and re.search(r"\b(Zi Wei|[Yy]ükselenin)\b",t): out.append(f"saat bilinmiyor, bu söylenemez: {t[:70]}")
    return list(dict.fromkeys(out))
