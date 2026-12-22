"""HTML for the life section: a timeline drawing, chapters of life, turning points and areas."""
import html
import life as L
h=html.escape; X=lambda a:60+min(a,L.END)*780/L.END
AREA={"kariyer":"kariyer","iliski":"ilişki","ev":"ev ve aile","kendilik":"kimlik ve yön"}
CSS=""".oz{font-size:21px;line-height:1.5}.oz li{padding:14px 0;border-bottom:1px solid #e4d9c0}details.src2{margin:0 0 18px;border:0;padding:0;font-size:15px}.src2 summary{font-size:15px;font-weight:400;color:#6b6a60}.src2 p,.prof .src2 p{font-size:15px;color:#5d5c53;margin:6px 0}details.card{margin:0;border-top:0;padding:16px 0;font-size:18px}.tl{min-width:760px}.tl text{font-size:11px;fill:#22303c}.tl .rn{text-anchor:end;fill:#6b6a60}.tl .big{font-size:13px;font-weight:700;fill:#a9521a}.tl .cv{fill:#efd9b0;stroke:#d9862b}.tl .a{fill:#d3e4e2}.tl .b{fill:#e9dfc8}.tl .now{stroke:#b4472f;stroke-width:2}.tl .pk{stroke:#a9521a;stroke-dasharray:3 3}.tl .nowt{fill:#b4472f;font-weight:700}.kr{display:grid;grid-template-columns:120px 1fr;gap:8px 24px;padding:26px 0;border-bottom:1px solid #e4d9c0}.kr .age{font-size:42px;line-height:1;color:#a9521a}.kr .age small{display:block;font:14px/1.4 'Segoe UI',sans-serif;color:#6b6a60;margin-top:6px}.kr .why{font:14px/1.45 'Segoe UI',sans-serif;color:#5d5c53}.don{display:grid;grid-template-columns:120px 1fr;gap:4px 24px;margin:0 0 22px}.don b{color:#a9521a}@media(max-width:700px){.kr,.don{grid-template-columns:1fr}}"""
JS="""const k=[...document.querySelectorAll('.kr[data-g]')],q=document.getElementById('kskor');k.forEach(x=>x.querySelectorAll('button').forEach(b=>b.onclick=()=>{x.dataset.v=b.dataset.v;x.querySelectorAll('button').forEach(o=>o.setAttribute('aria-pressed',o==b));const n=k.filter(y=>y.dataset.v).length,e=k.filter(y=>y.dataset.v=='1').length;q.textContent=n<k.length?`Şimdilik ${n} geçmiş yaştan ${e} tanesi tuttu.`:`Geçmişteki ${k.length} yaştan ${e} tanesi tuttu. `+(e*2>k.length?'Yine de unutma, her hayatta hatırlanacak bir yıl bulunur.':'Gelecek yaşları da buna göre oku.')}))"""
n=lambda a:str(int(a+.5))
def source(t): return f'<details class="src2"><summary>Nereden çıktı?</summary><p>{h(t)}</p></details>'
def axis(at,y): return "".join(f'<text x="{X(a):.1f}" y="{at+14}">{a}</text>' for a in range(0,L.END+1,10))+f'<line class="now" x1="{X(y["yas"]):.1f}" x2="{X(y["yas"]):.1f}" y1="22" y2="{at}"/><text class="nowt" x="{X(y["yas"]):.1f}" y="{at+32}">bugün</text>'
def timeline(y):
    c=y["egri"]; top=max(v for _,v in c) or 1; Y=lambda v:130-98*v/top
    s=[f'<polygon class="cv" points="{X(0):.0f},130 '+" ".join(f"{X(a):.1f},{Y(v):.1f}" for a,v in c)+f' {X(L.END):.0f},130"/>']
    s+=[f'<line class="pk" x1="{X(k["yas"]):.1f}" x2="{X(k["yas"]):.1f}" y1="22" y2="130"/><text class="big" x="{X(k["yas"]):.1f}" y="13">{n(k["yas"])}</text>' for k in y["kirilmalar"]]
    return f'<div class="scroll"><svg class="tl" viewBox="0 0 860 172" role="img" aria-label="Doğumdan {L.END} yaşına değişim yoğunluğu">{"".join(s)}{axis(130,y)}</svg></div>'
def bands(d):
    if "yasam" not in d: return ""
    y=d["yasam"]; P=y["donemler"]; s=[]; at=26
    for name,key,lab in [("Vedik","vedik",lambda p:p["gezegen"]),("BaZi","bazi",lambda p:f'{p["govde"]} {p["dal"]}'),("Zi Wei","ziwei",lambda p:p["saray"]),("Zirve","numeroloji",lambda p:str(p["zirve"]))]:
        if key not in P: continue
        s.append(f'<text class="rn" x="52" y="{at+12}">{name}</text>')
        for i,p in enumerate(P[key]):
            a,b=X(p["bas_yas"]),X(p["bit_yas"] or L.END); t=lab(p)
            if b-a>2: s.append(f'<rect class="{"ab"[i%2]}" x="{a:.1f}" y="{at}" width="{b-a:.1f}" height="24"/>'+(f'<text x="{(a+b)/2:.1f}" y="{at+13}">{h(t)}</text>' if b-a>6.2*len(t) else ""))
        at+=30
    return f'<h2>Sistemlerin kendi dönemleri</h2><div class="scroll"><svg class="tl" viewBox="0 0 860 {at+42}" role="img" aria-label="Sistemlere göre dönemler">{"".join(s)}{axis(at,y)}</svg></div>'
def why(k):
    seen=[]
    for e in k["olaylar"]:
        if len(seen)<5: seen.append(f'{e["sistem"]}: {e["olay"]}, {str(e["yas"]).replace(".",",")} yaş'+(" (bu yaşlarda herkeste)" if e["herkeste"] else ""))
    return "; ".join(seen)
def section(d,r):
    if "yasam" not in d: return ""
    y,t=d["yasam"],r["yasam"]; D={k["yas"]:k for k in y["kirilmalar"]}; o=[f'<h2 id="yasam">Hayatının dönüm noktaları</h2><p>{h(t["giris"])}</p>{timeline(y)}<p class="note">Çizgi ne kadar yüksekse, haritalar o yaşta o kadar çok değişim gösteriyor. Üstteki sayılar yaşın.</p>']
    o.append('<h3 style="margin-top:44px">Hayatının bölümleri</h3>'+"".join(f'<div class="don"><b>{n(x["yas"][0])}-{n(x["yas"][1])} yaş</b><div><h4>{h(x["baslik"])}</h4>{"".join(f"<p>{h(q)}</p>" for q in x["metin"])}</div></div>' for x in t["donemler"]))
    o.append('<h3 style="margin-top:44px">Kırılma yaşları</h3>')
    born=int(d["girdi"]["dogum"][:4])+(int(d["girdi"]["dogum"][5:7])-1)/12
    for x in t["kirilmalar"]:
        k=D[x["yas"]]; when="şimdi" if k["simdi"] else "geçti" if k["gecmis"] else "ileride"
        btn='<div class="act"><button data-v="1" aria-pressed="false">O sıralar bir şey değişti</button><button data-v="0" aria-pressed="false">Hatırladığım bir şey yok</button></div>' if k["gecmis"] else ""
        o.append(f'<section class="kr"{" data-g" if k["gecmis"] else ""}><div class="age">{n(x["yas"])}<small>{int(born+k["yas"]-.75)}-{int(born+k["yas"]+.75)}, {when}<br>{", ".join([AREA[a] for a in k["alanlar"] if k["yas"]>=16 or a in("ev","kendilik")][:2])}</small></div><div><h4>{h(x["baslik"])}</h4>{"".join(f"<p>{h(q)}</p>" for q in x["metin"])}{source(why(k)+". Hayatının yüzde "+str(k["ayni_yogunlukta_yas_yuzde"])+" kadarı en az bu kadar yoğun.")}{btn}</div></section>')
    o.append('<p id="kskor" aria-live="polite" style="font-size:22px;margin:28px 0 0"></p>')
    for x in t["alanlar"]: o.append(f'<section class="tav" style="margin-top:44px"><h3>{h(x["ad"])}</h3>{"".join(f"<p>{h(q)}</p>" for q in x["metin"])}<dl>{"".join(f"<dt>{n(a)} yaş</dt><dd>{h(q)}</dd>" for a,q in x["liste"])}</dl></section>')
    o.append('<p class="note">Yaşlar hesapla bulundu, yorumlar eski geleneklerden geliyor. Bir yaşın burada olması o yıl bir şey olacağı anlamına gelmez, burada olmaması da sakin geçeceği anlamına. Yaşları bir yıl öncesi ve sonrasıyla birlikte düşün.</p>')
    return "".join(o)
