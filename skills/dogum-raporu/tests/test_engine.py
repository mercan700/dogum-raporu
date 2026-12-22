import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/"scripts"))
import engine as E
from datetime import datetime,timezone
def test_day_pillar():
    l,u=E.local_to_utc("2000-01-01T12:00","UTC"); p=E.bazi(u,l,0)["gun"]; assert (p["govde"],p["dal"])==("Wu","At")
def test_year_boundary():
    for s,want in (("2000-02-04T00:00","Tavşan"),("2000-02-05T00:00","Ejderha"),("1984-06-01T12:00","Fare"),("1983-12-30T12:00","Domuz")):
        l,u=E.local_to_utc(s,"UTC"); assert E.bazi(u,l,0)["yil"]["dal"]==want,s
def test_abjad(): assert E.abjad("الله")==66 and E.abjad("بسم الله الرحمن الرحيم")==786 and E.abjad("محمد")==92
def test_dst():
    # Turkey: winter +2 in 1998, permanent +3 since 2016
    for s,h in (("1998-01-01T12:00",2),("1998-07-01T12:00",3),("2018-01-01T12:00",3)):
        assert E.local_to_utc(s,"Europe/Istanbul")[0].utcoffset().seconds==h*3600
def test_angles_rise():
    # at sunrise (geometric altitude 0) the ascendant equals the sun's longitude
    lo,hi=2.0,8.0
    f=lambda h:E.western(datetime(2010,5,5,int(h),int(h%1*60),int(h*60%1*60),tzinfo=timezone.utc),41,29)
    for _ in range(25):
        m=(lo+hi)/2
        if f(m)["gunes_yuksekligi"]<0: lo=m
        else: hi=m
    w=f(lo); assert E.sep(w["yukselen"]["lon"],w["gezegenler"]["Güneş"]["lon"])<0.1
def test_placidus_order():
    w=E.western(datetime(2000,1,1,12,tzinfo=timezone.utc),40,30); c=w["evler"]
    gaps=[(c[(i+1)%12]-c[i])%360 for i in range(12)]; assert abs(sum(gaps)-360)<1e-6 and min(gaps)>10
def test_numerology(): assert E.reduce(29)==11 and E.numerology("Ali",datetime(1990,1,1),2026)["yasam_yolu"]==3
def test_verified_reference():
    # cases that matched iztro, NatalEngine and Swiss Ephemeris when they were recorded
    import json,engine2 as F
    for r in json.loads((pathlib.Path(__file__).parent/"reference.json").read_text(encoding="utf-8")):
        l,u=E.local_to_utc(r["u"],"UTC"); z=F.ziwei(u.date(),r["hb"]); h=F.human_design(u); w=E.western(u,r["lat"],r["lon"])
        assert z["ay_takvimi"]==r["l"] and [[s["dal"],sorted(s["yildizlar"]),s["donusum"]] for s in z["saraylar"].values()]==r["z"],r["u"]
        assert all(h[k]==r["hd"][k] for k in("tip","otorite","profil","kanallar")),r["u"]
        assert E.sep(w["yukselen"]["lon"],r["asc"])<.01 and F.vedic(u,w)["nakshatra_no"]==r["nak"]
def test_deep_layers():
    # ten gods and Nine Star Ki matched lunar-javascript, Gene Keys matched NatalEngine
    import engine3 as G,engine2 as F
    l,u=E.local_to_utc("1990-05-17T07:00","UTC"); b=E.bazi(u,l,0)
    # rule: fire signs start from Aries, earth from Capricorn, air from Libra, water from Cancer
    assert G.navamsa(130.6)==3 and all(G.navamsa(s*30+p*10/3+.01)==([0,9,6,3][s%4]+p)%12 for s in range(12) for p in range(9))
    assert G.nine_star(b,u,l)["ana"]=="1 Su" and G.god(7,7)=="Dost" and G.god(7,2)=="Yönetici"
def test_plain_language():
    import check
    r={"giris":"a","ozet":["a"]*4,"profil":[],"tavsiye":[],"takvim":[],"sorular":[]}; f=lambda **k:check.plain_problems({"girdi":{"isim":"Aslan"}},{**r,**k})
    assert not f(giris="Aslan, sen evde sakin, dışarıda neşelisin. 29-31 yaş arası önemli.") and not f(profil=[{"baslik":"a","metin":["a"],"kaynak":"Zi Wei ve Satürn"}])
    for bad in("Özün Wu, yani dağ.","Satürn'ün etkisi","Yükselenin de öyle","Profilin 5/1","Güneş'in sekizinci evde","kelime "*25): assert len(f(giris=bad))==1,bad
def test_life():
    # ten-year periods matched lunar-typescript 1.8.8 and iztro 2.7.1 on 300 random births
    import engine2 as F,life
    l,u=E.local_to_utc("1990-05-17T07:00","UTC"); b=E.bazi(u,l,0); w=E.western(u,40,30); z=F.ziwei(l.date(),4)
    for g in("kadin","erkek"):
        p=life.luck_pillars(b,u,g); q=life.ziwei_decades(z,b["yil"]["yang"],g); d=1 if b["yil"]["yang"]==(g=="erkek") else -1
        assert 0<=p[0]["bas_yas"]<=10.6 and p[0]["dal"]==E.BRANCHES[(b["ay"]["i"]+d)%12] and q[1]["saray"]==("Ebeveyn" if d==1 else "Kardeşler")
    r=[e for e in life.transits(u,w,True) if e["olay"]=="Satürn, doğumdaki Satürn ile kavuşum"]; s=datetime.fromisoformat(E.saturn_return(u)[0]).replace(tzinfo=timezone.utc)
    assert abs(r[0]["gunler"][0]-(s-u).days)<4
    p=life.pinnacles(datetime(1990,5,17)); assert [x["bas_yas"] for x in p]==[0,31,40,49] and [x["zirve"] for x in p]==[4,9,4,6]
def test_life_check():
    import check
    y={"kirilmalar":[{"yas":30.0}],"alanlar":{"kariyer":[{"yas":29.8,"bit_yas":30.7}]},"herkeste":[],"donemler":{}}
    t={"giris":"a","donemler":[{"yas":[0,9],"baslik":"a","metin":["a"]}],"kirilmalar":[{"yas":30.0,"baslik":"a","metin":["a"]}],"alanlar":[{"ad":"a","metin":[],"liste":[[30,"a"]]}]}
    assert check.life_problems(y,t)==[] and check.life_problems(y,None)
    for bad in({"giris":"35 yaşında evleneceksin"},{"alanlar":[{"ad":"a","metin":[],"liste":[[50,"a"]]}]},{"kirilmalar":[{"yas":31.0,"baslik":"a","metin":["a"]}]}): assert len(check.life_problems(y,{**t,**bad}))==1,bad
def test_maya():
    import engine2 as F
    from datetime import date
    assert F.maya(date(2012,12,21))=={"ton":4,"isaret":"Ahau","no":19}
def test_names():
    d=datetime(1990,1,1)
    assert E.numerology("Aslı Ezgi",d,2026)==E.numerology("Asli Ezgi",d,2026) and E.numerology("José",d,2026)==E.numerology("Jose",d,2026)
    assert E.abjad("دَنيز")==71 and E.abjad("ثناء")==552
def test_reading_check():
    import check
    sg=lambda b:{"burc":b}
    d={"bati":{"gezegenler":{p:sg("Koç") for p in check.PL}},"vedik":{"gezegenler":{p:sg("Balık") for p in check.PL}},"derin":{"vedik_derin":{}},"girdi":{"saat_bilinmiyor":True},"numeroloji":{"yasam_yolu":7}}
    r={"giris":"a","ozet":["a"]*4,"profil":[{"baslik":"a","kaynak":"a","metin":["Söz bu. "*300]}],"tavsiye":[{"baslik":"a","kaynak":"a","metin":[],"liste":[]}],"sistemler":[{"ad":"a","nedir":"a","maddeler":[],"kiyas":"a"}],"surpriz":["a"],"takvim":[["a","b"]],"sorular":["a"]}
    assert check.problems(d,r)==[]
    for bad in("Güneş'in Boğa'da","Yaşam yolun 8","Aslan yükselen","Zi Wei der ki"):
        assert len(check.problems(d,{**r,"surpriz":[bad]}))==1,bad
if __name__=="__main__":
    for k,v in list(globals().items()):
        if k.startswith("test_"): v(); print("ok",k)
