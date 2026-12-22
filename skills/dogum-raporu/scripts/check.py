"""Checks reading.json against the calculated data before the page is written."""
import re
import engine as E
KEYS={"giris":str,"profil":list,"tavsiye":list,"sistemler":list,"surpriz":list,"takvim":list,"sorular":list}
PL=[n for n,_ in E.BODIES]
def texts(x):
    if isinstance(x,str): yield x
    elif isinstance(x,dict):
        for v in x.values(): yield from texts(v)
    elif isinstance(x,list):
        for v in x: yield from texts(v)
def problems(d,r):
    out=[f"'{k}' eksik ya da türü yanlış" for k,t in KEYS.items() if not isinstance(r.get(k),t) or not r[k]]
    if out: return out
    for i,x in enumerate(r["profil"]):
        if not isinstance(x,dict) or not isinstance(x.get("metin"),list) or "baslik" not in x: out.append(f"profil[{i}]: baslik ve metin listesi gerekli")
    for i,x in enumerate(r["tavsiye"]):
        if not isinstance(x.get("metin"),list) or not isinstance(x.get("liste"),list) or not isinstance(x.get("son",[]),list): out.append(f"tavsiye[{i}]: metin, liste ve son birer liste olmalı")
        elif any(not isinstance(q,list) or len(q)!=2 for q in x["liste"]): out.append(f"tavsiye[{i}].liste: her öğe [etiket, metin] olmalı")
    for x in r["sistemler"]:
        if not {"ad","nedir","maddeler","kiyas"}<=set(x) or any(not {"ad","genel","sende"}<=set(q) for q in x.get("maddeler",[])): out.append(f"sistemler: {x.get('ad')} için ad, nedir, maddeler (ad, genel, sende) ve kiyas gerekli")
    if any(not isinstance(q,list) or len(q)!=2 for q in r["takvim"]): out.append("takvim: her öğe [ne zaman, metin] olmalı")
    if out: return out
    n=len(" ".join(q for x in r["profil"] for q in x["metin"]).split())
    if n<1000: out.append(f"profil {n} kelime, en az 1000 olmalı")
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
