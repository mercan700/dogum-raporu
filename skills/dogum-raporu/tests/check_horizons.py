"""Online check against NASA/JPL Horizons. Uses fixed reference dates, never a user's birth date."""
import sys,pathlib,urllib.parse,urllib.request,re; sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/"scripts"))
import engine as E
IDS=dict(zip([n for n,_ in E.BODIES],["10","301","199","299","499","599","699","799","899","999"]))
worst=0
for d in ("1987-03-14T06:00","2015-10-21T18:00"):
    _,u=E.local_to_utc(d,"UTC"); t=E.to_time(u)
    for n,b in E.BODIES:
        q={"format":"text","COMMAND":f"'{IDS[n]}'","OBJ_DATA":"NO","MAKE_EPHEM":"YES","EPHEM_TYPE":"OBSERVER","CENTER":"'500@399'","TLIST":f"'{d.replace('T',' ')}'","QUANTITIES":"'31'","CSV_FORMAT":"YES"}
        r=urllib.request.urlopen("https://ssd.jpl.nasa.gov/api/horizons.api?"+urllib.parse.urlencode(q),timeout=40).read().decode()
        row=r.split("$$SOE")[1].split("$$EOE")[0]; L=float([x for x in row.split(",") if re.fullmatch(r"\s*-?\d+\.\d+\s*",x)][0])
        e=E.sep(L,E.longitude(b,t)); worst=max(worst,e); print(d,n,L,f"diff {e*60:.2f} arcmin")
print("worst arcmin",round(worst*60,2)); assert worst<1/20
