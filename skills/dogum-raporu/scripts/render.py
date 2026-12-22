"""Usage: render.py data.json reading.json out.html"""
import json,sys,math,html
from datetime import date,datetime,timedelta
import engine as E,meanings as M,life_view as V
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
d=json.load(open(sys.argv[1],encoding="utf-8")); r=json.load(open(sys.argv[2],encoding="utf-8")); h=html.escape
w=d["bati"]; g=w["gezegenler"]; UNK=d["girdi"]["saat_bilinmiyor"]; asc=0 if UNK else w["yukselen"]["lon"]; TS="\ufe0e"
GL=dict(zip([n for n,_ in E.BODIES]+["Kuzey Düğümü"],"☉☽☿♀♂♃♄♅♆♇☊")); SG="♈♉♊♋♌♍♎♏♐♑♒♓"
def pt(lon,R,c=230): a=math.radians(180+lon-asc); return c+R*math.cos(a),c-R*math.sin(a)
def line(a,b,cl): return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" class="{cl}"/>'
def wheel():
    s=['<svg viewBox="0 0 460 460" role="img" aria-label="Doğum haritası">']+[f'<circle cx="230" cy="230" r="{R}" class="ring"/>' for R in (220,184,112)]
    for i in range(12):
        s.append(line(pt(i*30,184),pt(i*30,220),"ring")); x,y=pt(i*30+15,202); s.append(f'<text x="{x:.1f}" y="{y:.1f}" class="sg">{SG[i]}{TS}</text>')
        c=w["evler"][i]; s.append(line(pt(c,112),pt(c,184),"axis" if i%3==0 else "cusp")); x,y=pt(c+((w["evler"][(i+1)%12]-c)%360)/2,122); s.append(f'<text x="{x:.1f}" y="{y:.1f}" class="hn">{i+1}</text>')
    for a in w["acilar"]:
        if a["a"] in g and a["b"] in g and a["tip"]!="kavuşum": s.append(line(pt(g[a["a"]]["lon"],112),pt(g[a["b"]]["lon"],112),"soft" if a["tip"] in("üçgen","altmışlık") else "hard"))
    items=sorted([[v["lon"],v["lon"],k] for k,v in g.items()])
    for _ in range(300):
        for i in range(len(items)):
            a,b=items[i],items[(i+1)%len(items)]; gap=(b[1]-a[1]+180)%360-180
            if gap<9: a[1]-=.3; b[1]+=.3
    for lon,l2,k in items:
        s.append(line(pt(lon,184),pt(lon,177),"tick")); s.append(line(pt(lon,177),pt(l2,167),"tick")); x,y=pt(l2,155); s.append(f'<text x="{x:.1f}" y="{y:.1f}" class="pl">{GL[k]}{TS}<title>{k} {g[k]["burc"]} {g[k]["derece"]}</title></text>')
    return "".join(s)+"</svg>"
def dome():
    s=['<svg viewBox="0 0 400 400" role="img" aria-label="Doğum anında gökyüzü"><circle cx="200" cy="200" r="170" class="sky"/>']
    s+=[f'<circle cx="200" cy="200" r="{170*x/90:.0f}" class="alt"/>' for x in (30,60)]
    s+=[f'<text x="{x}" y="{y}" class="dir">{t}</text>' for x,y,t in((200,16,"K"),(200,392,"G"),(14,205,"D"),(386,205,"B"))]
    used=[]
    for o in sorted(d["gokyuzu"],key=lambda o:-o["alt"]):
        if o["alt"]<=0: continue
        R=170*(90-o["alt"])/90; a=math.radians(o["az"]); x,y=200-R*math.sin(a),200-R*math.cos(a); left=x>250; ty=y
        clash=lambda L,q: any(abs(q-u)<14 and L==v and abs(x-z)<75 for z,u,v in used)
        if clash(left,ty) and 130<x<270: left=not left
        while clash(left,ty): ty+=14
        used.append((x,ty,left)); s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{7 if o["ad"] in("Güneş","Ay") else 3}" class="{"star" if o.get("yildiz") else "planet"}"/><text x="{x+(-11 if left else 11):.1f}" y="{ty:.1f}" class="lab" style="text-anchor:{"end" if left else "start"}">{o["ad"]}</text>')
    return "".join(s)+"</svg>"
k=d["karsilastirma"]; cols=list(k["z"]); solid=set(d["saglam_ortak"])
def matrix():
    out="<tr><th></th>"+"".join(f"<th>{c}</th>" for c in cols)+"<th>Sonuç</th></tr>"
    for i,x in enumerate(k["eksenler"]):
        p,m=M.AXES[i][1:]; row=f"<tr><th>{p}<span> / {m}</span></th>"
        for c in cols:
            z=k["z"][c][i]; t=p if z>=.5 else m if z<=-.5 else "nötr"; cl="p" if z>=.5 else "m" if z<=-.5 else "n"; row+=f'<td class="{cl}">{t}</td>'
        v="ortak" if x["sonuc"]=="ortak" and x["yon"] in solid else "koşullu" if x["sonuc"]=="ortak" else x["sonuc"]
        out+=row+f'<td class="v {v}">{v}</td></tr>'
    return out
num2=lambda x:f"{x:,}".replace(",",".")
def duel():
    o=""
    for i,x in enumerate(k["eksenler"]):
        p,m=M.AXES[i][1:]; L,R=(x["arti"],x["eksi"]); tot=len(cols); up=lambda q:q[0].upper().replace("I","I")+q[1:] if q[0]!="i" else "İ"+q[1:]
        o+=f'<div class="ax"><div class="ends"><span>{up(p)} <b>{len(L)}</b></span><span><b>{len(R)}</b> {up(m)}</span></div><div class="bar" aria-hidden="true"><i class="l" style="width:{100*len(L)/tot:.0f}%"></i><i class="r" style="width:{100*len(R)/tot:.0f}%"></i></div><div class="who"><span>{", ".join(L) or "kimse"}</span><span>{", ".join(R) or "kimse"}</span></div></div>'
    return o
b=d["bazi"]; n=d["numeroloji"]; eb=d.get("ebced"); pil=lambda p:f'{p["govde"]} {p["element"]}, {p["dal"]}'
facts=[("Batı",[f'{a} {g[a]["burc"]} {g[a].get("derece","")}' for a in("Güneş","Ay","Merkür","Venüs","Mars","Jüpiter","Satürn") if "burc" in g[a]]+([] if UNK else [f'Yükselen {w["yukselen"]["burc"]}, Tepe {w["tepe"]["burc"]}'])),
 ("Sabit yıldızlar",[f'{x["yildiz"]} ile {x["nokta"]}, {str(x["orb"]).replace(".",",")}° fark' for x in d["yildizlar"]["kavusumlar"]] or ["1,5 derece içinde kavuşum yok"]),
 ("Ebced ve yıldızname",[f'İsim: \u2068{eb["isim_yazim"]}\u2069 = {eb["isim"]}']+[f'Anne adı \u2068{v["yazim"]}\u2069 = {v["anne"]}; toplam {v["toplam"]}, {v["burc"]}' for v in eb["secenekler"]] if eb else ["Eski yazıyla isim verilmedi"]),
 ("Numeroloji",[f'Yaşam yolu {n["yasam_yolu"]}',f'Doğum günü {n["dogum_gunu"]}',f'İsim: Pisagor {n["isim_pisagor"]}, Keldani {n["isim_keldani"]}']),
 ("BaZi",[f'{t}: {pil(b[q])}' for t,q in(("Yıl","yil"),("Ay","ay"),("Gün","gun"),("Saat","saat")) if q in b and {"govde","dal","element"}<=set(b[q])]+["Elementler: "+", ".join(f"{a} {c}" for a,c in b["elementler"].items())])]
v,z,hd,my=d["vedik"],d.get("ziwei"),d["human_design"],d["maya"]; vg=v["gezegenler"]; HD=all(q in hd for q in("tip","otorite","profil"))
facts+=[("Vedik",([] if UNK else [f'Yükselen {v["yukselen"]["burc"]}'])+[f'{q} {vg[q]["burc"]}' for q in("Güneş","Ay") if "burc" in vg[q]]+([f'Ay konağı {v["nakshatra"]}'+(f', {v["pada"]}. çeyrek' if "pada" in v else "")+f': {M.NAK[v["nakshatra_no"]]}'] if "nakshatra" in v else []))]
if z: facts+=[
 ("Zi Wei Dou Shu",[f'Ay takvimi: {z["ay_takvimi"]["yil"]}, {z["ay_takvimi"]["ay"]}. ay, {z["ay_takvimi"]["gun"]}. gün']+[f'{q}: {", ".join(z["saraylar"][q]["yildizlar"]) or "ana yıldız yok"}' for q in("Hayat","Kariyer","Para","Eş")]+[f'{q}: {M.ZW[q][0].split(": ")[1]}' for q in z["hayat_yildizlari"]])]
if HD: facts+=[("Human Design",[f'{hd["tip"]}: {M.HD_T[hd["tip"]][0].lower()}',f'{hd["otorite"]} otorite',f'Profil {hd["profil"]}: '+", ".join(M.HD_L[int(q)][0].lower() for q in hd["profil"].split("/")),"Kanallar: "+(", ".join(hd["kanallar"]) or "yok") if "kanallar" in hd else ""])]
facts+=[("Maya ve tarot",[f'{my["ton"]} {my["isaret"]}, {M.MAYA[my["no"]][0]}']+[f'Kart {c}, {M.TAROT[c][0]}' for c in d["tarot"]])]
T=d["zamanlama"]; AY="Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
def tr(s): q=date.fromisoformat(s); return f"{q.day} {AY[q.month-1]} {q.year}"
tl=sorted(((x,q) for q in T["transitler"] for x in q["tarihler"]),key=lambda p:p[0]); rows=[(tr(x),f'{q["gezegen"]}, {q["nokta"]} ile {q["tip"]}') for x,q in tl]
if "dasha" in T: rows.insert(0,(f'{tr(T["dasha"]["bas"])} ile {tr(T["dasha"]["bit"])} arası',f'Vedik {T["dasha"]["ana"]} dönemi; sıradaki alt dönemler: '+", ".join(f'{a} ({tr(e)} tarihine kadar)' for a,_,e in T["dasha"]["alt"][:2])))
rows.append((" ve ".join(tr(x) for x in d["saturn_donusu"]),"Satürn dönüşü"))
when="".join(f"<tr><th>{a}</th><td>{b2}</td></tr>" for a,b2 in rows)
al=[x["yuzde"] for x in d["saglamlik"]]; f=lambda x:str(x).replace(".",",")
NM={"yukselen":"Yükselen","tepe":"Tepe noktası","gunes_ev":"Güneş'in evi","ay_ev":"Ay'ın evi","bazi_saat":"BaZi saat dalı","vedik_yukselen":"Vedik yükselen","nakshatra":"Ay konağı","ziwei":"Zi Wei hayat yıldızları","hd_tip":"Human Design","hd_profil":"Human Design profili"}
clk=lambda t:(datetime.fromisoformat(d["girdi"]["dogum"])+timedelta(minutes=t)).strftime("%H:%M")
sens="".join(f"<tr><th>{NM[a]}</th><td>"+("değişmiyor: "+str(v[0][1]) if len(v)==1 else "; ".join((f"{y}" if j==0 else clk(t)+f" itibarıyla {y}") for j,(t,y) in enumerate(v)))+"</td></tr>" for a,v in d.get("hassasiyet",{}).items()); v=d["vedik"]
born=date.fromisoformat(d["girdi"]["dogum"][:10]); age=(date.today()-born).days/365.25
D=d["derin"]["nadirlik"]; Y=D["yuzde"]; bir=lambda q:f"{round(100/q)} kişide 1" if q else "çok nadir"
rare=[] if UNK else [(f'{num2(round(D["gunes_ay_yukselen_kacta_bir"],-2))} kişide 1',f'Güneş {g["Güneş"]["burc"]}, Ay {g["Ay"]["burc"]}, yükselen {w["yukselen"]["burc"]} birlikteliği')] if D["gunes_ay_yukselen_kacta_bir"] else []
rare+=sorted(([(bir(Y["ziwei"]),f'Zi Wei hayat bölümünde {" ve ".join(z["hayat_yildizlari"])}')] if z else [])+([(bir(Y["hd"]),f'{hd["tip"]}, {hd["otorite"].lower()} otorite ve {hd["profil"]} profili birlikte')] if "hd" in Y else [])+([(bir(Y["konak"]),f'Ay\'ın {v["nakshatra"]} konağında olması')] if "konak" in Y else [])+[(bir(Y["maya"]),f'Maya takviminde {my["ton"]} {my["isaret"]} günü')][:1 if UNK else 0]+[(bir(Y["gun"]),f'BaZi özünün {b["gun"]["govde"]} {b["gun"]["element"]} olması')]+([(bir(Y["uclu"]),"Güneş, Merkür ve Venüs\'ün aynı burçta olması")] if "uclu" in Y and g["Güneş"]["sign"]==g["Merkür"]["sign"]==g["Venüs"]["sign"] else []),key=lambda q:-int(q[0].split()[0]) if q[0][0].isdigit() else -999)
days=(date.today()-born).days; GUN="Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()
lit=None if UNK else round(50*(1-math.cos(math.radians(g["Ay"]["lon"]-g["Güneş"]["lon"])))); bin_=next(x for x in range(1000,60000,1000) if x>days); bd=born+timedelta(days=bin_)
num=lambda x:f"{x:,}".replace(",",".")
tiles=[(num(days),"gündür buradasın"),(tr(bd.isoformat()),f"{num(bin_)}. günün. Kutlamak için iyi bir bahane."),(f(round(days/686.98,1)),"Mars'taki yaşın")]+([] if UNK else [(f"%{lit}","Ay'ın sen doğarken aydınlık olan kısmı")])
if abs(age-25.04)<.35: tiles.append(("Vega","ışığı, sen doğduğun sıralarda yola çıktı ve bu aralar Dünya'ya varıyor. Bu gece bakarsan kendi yaşında bir ışık görürsün."))
css="""*{box-sizing:border-box}body{margin:0;background:#fbf6ea;color:#22303c;font:19px/1.65 Georgia,serif}.wrap{max-width:860px;margin:auto;padding:0 22px}.hero{background:#142b42;color:#f6efdf;padding:52px 0 44px}.hero .wrap{display:grid;grid-template-columns:1.15fr 1fr;gap:36px;align-items:center}h1{font-size:64px;line-height:1;margin:0 0 10px}h2{font-size:33px;line-height:1.2;margin:72px 0 20px}h3{font-size:26px;line-height:1.25;margin:0 0 8px}p{margin:0 0 12px}.sub{color:#f2bf5a;font-size:16px}.card{padding:30px 0;border-bottom:1px solid #e4d9c0}.src,.note{color:#6b6a60;font-size:15px}dl{display:grid;grid-template-columns:170px 1fr;gap:8px 20px;margin:18px 0;font-size:17px;line-height:1.5}dt{font-weight:700;color:#a9521a}dd{margin:0}.cmp{background:#efe6d0;padding:14px 18px;border-radius:10px;font-size:17px;line-height:1.5}.ax{margin:0 0 24px}.ends,.who{display:flex;justify-content:space-between;gap:24px}.who{font:14px/1.4 'Segoe UI',sans-serif;color:#5d5c53}.who span{max-width:48%}.who span+span{text-align:right}.bar{display:flex;justify-content:space-between;height:12px;background:#e9dfc8;border-radius:6px;overflow:hidden;margin:5px 0}.bar .l{background:#3d7f7b}.bar .r{background:#d9862b}.prof p{font-size:20px;margin:0 0 18px}.prof h3{margin:44px 0 10px;color:#a9521a}.tav p{max-width:42em}.tav{margin:0 0 44px}nav{display:flex;flex-wrap:wrap;gap:6px 18px;margin:18px 0}nav a{color:#a9521a}.card{padding:44px 0}.card h3{font-size:30px}.ned{color:#5d5c53}h4{font-size:20px;margin:0 0 4px;color:#a9521a}.it{margin:26px 0}.it p{margin:0 0 8px}.sen{padding-left:18px;border-left:4px solid #3d7f7b}.act{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}button{font:600 15px 'Segoe UI',sans-serif;padding:9px 16px;border:1.5px solid #142b42;border-radius:22px;background:none;color:#142b42;cursor:pointer}button:hover{background:#efe4ca}button[aria-pressed=true]{background:#142b42;color:#fbf6ea}button:focus-visible,summary:focus-visible{outline:3px solid #d9862b;outline-offset:3px}#skor{font-size:22px;margin:28px 0 0}.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:26px 32px}.tiles b{display:block;font-size:31px;line-height:1.2;color:#a9521a}.sur p{padding-left:20px;border-left:4px solid #e0a03c}.cal{display:grid;grid-template-columns:200px 1fr;gap:6px 24px}.cal b{color:#a9521a}ol{padding-left:26px}details{margin:72px 0 30px;border-top:2px solid #22303c;padding-top:18px}summary{cursor:pointer;font-size:22px;font-weight:700}details h2{font-size:23px;margin:40px 0 12px}details h3{font-size:18px}details{font-size:17px}svg{width:100%;height:auto;display:block}.wheel{max-width:460px}.ring{fill:none;stroke:#8c999f}.cusp{stroke:#cfd6d6}.axis{stroke:#1d2a33;stroke-width:1.6}.tick{stroke:#8c999f}.soft{stroke:#2b7a78}.hard{stroke:#b4472f}text{font-family:'Segoe UI Symbol','Segoe UI',sans-serif;text-anchor:middle;dominant-baseline:middle;fill:#1d2a33}.sg{font-size:20px;fill:#56646d}.pl{font-size:21px}.hn{font-size:10px;fill:#56646d}.sky{fill:#0d2033;stroke:#48627a}.alt{fill:none;stroke:#2f4b64}.dir{font-size:14px;fill:#c9d3da}.lab{font-size:13px;fill:#e8eef2}.star{fill:#fff}.planet{fill:#f3c55b}.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:24px}ul{margin:0;padding:0;list-style:none;font-size:15px}.scroll{overflow-x:auto}table{border-collapse:collapse;font:13px/1.35 'Segoe UI',sans-serif;width:100%}th,td{padding:8px 6px;text-align:left;border-bottom:1px solid #ddd2ba}th span{font-weight:400;color:#6b6a60}.p{background:#d3e4e2}.m{background:#f7dfc6}.n{color:#6b6a60}.v{font-weight:600}@media(max-width:700px){body{font-size:18px}.hero .wrap,.cal,dl{grid-template-columns:1fr}h1{font-size:48px}h2{font-size:28px}.cal b{margin-top:10px}dl{gap:2px}dd{margin-bottom:10px}}"""
js="""const c=[...document.querySelectorAll('.card')],s=document.getElementById('skor');function up(){const y=c.filter(x=>x.dataset.v=='1').length,n=c.filter(x=>x.dataset.v).length;s.textContent=!n?'':n<c.length?`Şimdilik ${n} haritadan ${y} tanesi tuttu.`:`${c.length} haritadan ${y} tanesi tuttu. `+(y>=c.length-1?'Haritalar bu sefer iyi iş çıkarmış.':y>=c.length/2?'Fena değil.':'Demek ki haritalar seni pek tanımıyor.')}c.forEach(x=>x.querySelectorAll('button').forEach(b=>b.onclick=()=>{x.dataset.v=b.dataset.v;x.querySelectorAll('button').forEach(o=>o.setAttribute('aria-pressed',o==b));up()}))"""
sky_html="" if UNK else f'<div>{dome()}<p class="sub" style="text-align:center">Doğduğun anda başının üstü</p></div>'
wheel_html="" if UNK else f'<h2>Doğum haritan</h2><div class="wheel">{wheel()}</div>'
UN={"bati.gezegenler.Ay.burc":"Ay burcu","bati.gezegenler.Güneş.burc":"Güneş burcu","vedik.nakshatra":"Ay konağı","vedik.gezegenler.Ay.burc":"Vedik Ay burcu","human_design.tip":"Human Design tipi","human_design.otorite":"Human Design otoritesi","human_design.profil":"Human Design profili","derin.ay_fazi":"Ay evresi"}
if UNK: sens="".join(f"<tr><th>{UN[a]}</th><td>{' ya da '.join(q)}</td></tr>" for a,q in d["belirsiz"].items() if a in UN)+"<tr><th>Hesaplanamayanlar</th><td>Yükselen, evler, Zi Wei, BaZi saat sütunu, Vedik dönemler</td></tr>"
sens_html=f'<h2>{"Saat bilinmediği için kesinleşmeyenler" if UNK else "Saat biraz kayarsa"}</h2><div class="scroll"><table>{sens}</table></div>' if sens else ""
page=f"""<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(d["girdi"]["isim"])}, doğduğun an</title><style>{css}{V.CSS}</style>
<header class="hero"><div class="wrap"><div><h1>{h(d["girdi"]["isim"])}</h1><p class="sub">{tr(born.isoformat())} {GUN[born.weekday()]}, {h(d["girdi"]["yer"])}</p><p>{h(r["giris"])}</p></div>{sky_html}</div></header>
<main class="wrap"><h2>Kısaca sen</h2><ul class="oz">{"".join(f"<li>{h(x)}</li>" for x in r["ozet"])}</ul>
<h2>Seni biraz daha anlatalım</h2><div class="prof">{"".join(f"<h3>{h(x['baslik'])}</h3>"+"".join(f"<p>{h(q)}</p>" for q in x["metin"])+V.source(x["kaynak"]) for x in r["profil"])}</div>
<h2>Sana tavsiyeler</h2>{"".join(f'<section class="tav"><h3>{h(x["baslik"])}</h3>'+"".join(f"<p>{h(q)}</p>" for q in x["metin"])+("<dl>"+"".join(f"<dt>{h(a)}</dt><dd>{h(t)}</dd>" for a,t in x["liste"])+"</dl>" if x["liste"] else "")+"".join(f"<p>{h(q)}</p>" for q in x.get("son",[]))+V.source(x["kaynak"])+"</section>" for x in r["tavsiye"])}<p class="note">Bu tavsiyeler haritaların anlattığı karakterden çıkarıldı. Fikir vermesi için oku, asıl kararı kendi deneyimine göre ver.</p>
{V.section(d,r)}
<h2>Belki bilmiyordun</h2><div class="tiles">{"".join(f"<div><b>{h(a)}</b>{h(t)}</div>" for a,t in tiles)}</div><div class="sur" style="margin-top:34px">{"".join(f"<p>{h(x)}</p>" for x in r["surpriz"])}</div>
<h2>Sırada ne var?</h2><div class="cal">{"".join(f"<b>{h(a)}</b><p>{h(t)}</p>" for a,t in r["takvim"])}</div>
<h2>Seni iyi tanıyan birine sor</h2><p>Haritalardan daha güvenilir bir kaynaktır.</p><ol>{"".join(f"<li>{h(x)}</li>" for x in r["sorular"])}</ol>
<h2>Meraklısına: haritalar tek tek</h2><p class="note">Yukarıdaki her şey bu haritalardan çıktı. Hepsini okuman gerekmiyor, merak ettiğini aç.</p>
{"".join(f'<details class="card" id="s{i}"><summary>{h(x["ad"])}</summary><p class="ned">{h(x["nedir"])}</p>'+"".join(f'<div class="it"><h4>{h(q["ad"])}</h4><p>{h(q["genel"])}</p><p class="sen"><b>Sende:</b> {h(q["sende"])}</p></div>' for q in x["maddeler"])+f'<p class="cmp"><b>Kıyaslama:</b> {h(x["kiyas"])}</p><div class="act"><button data-v="1" aria-pressed="false">Aynen ben</button><button data-v="0" aria-pressed="false">Alakası yok</button></div></details>' for i,x in enumerate(r["sistemler"]))}<p id="skor" aria-live="polite"></p>
<details><summary>İşin mutfağı: ham hesaplar ve karşılaştırmalar</summary>
{V.bands(d)}
<h2>Seni nadir yapan şeyler</h2><p>{D["ornek"]} rastgele doğumla karşılaştırdık. Büyük sayı, daha az rastlanan demek.</p><div class="tiles">{"".join(f"<div><b>{a}</b>{h(t)}</div>" for a,t in rare)}</div><p class="note" style="margin-top:18px">Bu kadar çok parça birleşince her insan nadir çıkar. Yine de hangi parçaların seni ayırdığını görmek güzel.</p>
<h2>Hepsini yan yana koyunca</h2><p>Her satırda iki uç var. Kaç sistemin hangi tarafta olduğunu gösteriyor, kalanlar o konuda net konuşmuyor.</p>{duel()}

{wheel_html}
<h2>Kim ne dedi?</h2><div class="scroll"><table>{matrix()}</table></div><p class="note">"Koşullu" olanlar isim yazımı veya doğum saati değişince düşüyor.</p>
<h2>Bu uyum ne kadar özel?</h2><p>Aynı yöntemi {k["sahte_test"]["ornek"]} rastgele doğumda denedik, ortalama {f(k["sahte_test"]["rastgele_ortalama"])} ortak özellik çıktı. Sende {k["sahte_test"]["ortak"]} çıktı, {len(solid)} tanesi her varsayımda ayakta kaldı. Rastgele doğumların yüzde {f(min(al)) if min(al)==max(al) else f(min(al))+" ile "+f(max(al))} kadarı en az senin kadar uyum gösteriyor.</p><p>Sistemler birbirinden bağımsız da değil. Çoğu aynı doğum tarihini kullanıyor, Vedik ve yıldızname Batı burçlarının anlamlarını, tarot da numerolojinin rakamlarını paylaşıyor.</p>
{sens_html}<h2>Tarihler</h2><div class="scroll"><table>{when}</table></div>
<h2>Ham sonuçlar</h2><div class="facts">{"".join(f"<div><h3>{a}</h3><ul>"+"".join(f"<li>{h(x)}</li>" for x in v)+"</ul></div>" for a,v in facts)}</div></details>
<p class="note" style="padding-bottom:50px">Gökyüzü hesapları gerçek. Yorumlar ise eski geleneklerin sözü, bilimsel dayanakları yok. Keyfini çıkar, ama sağlık, para ya da hukuk kararını buna göre verme.</p></main><script>{js}
{V.JS if "yasam" in d else ""}</script></html>"""
import check
bad=check.problems(d,r)
if bad: sys.exit("Metinde düzeltilecekler var, sayfa yazılmadı:\n- "+"\n- ".join(bad))
open(sys.argv[3],"w",encoding="utf-8").write(page); print("yazildi:",sys.argv[3])
