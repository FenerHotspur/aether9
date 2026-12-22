"""Historical Missions dataset: Tools/arsiv/gorevler_*.txt -> Content/Data/HistoricalMissions.json (every status COMING_SOON)."""
import json,re,collections,os,datetime
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG=[("EARLY","Early Space Age"),("VOSTOK","Vostok and Voskhod"),("MERCURY","Mercury"),("GEMINI","Gemini"),("APOLLO","Apollo"),("LUNA","Luna"),("RANGER","Ranger and Surveyor"),("ORBITER","Lunar Orbiter"),("LUNOKHOD","Lunokhod"),("ZOND","Zond and N1"),("SOYUZ","Soyuz"),("STATION","Salyut and Skylab"),("ASTP","Apollo-Soyuz"),("SHUTTLE","Space Shuttle"),("MIR","Mir"),("ISS","International Space Station"),("MARS","Mars"),("INNER","Venus, Mercury and the Sun"),("DEEP","Voyager and Deep Space"),("CHINA","Chinese Space Program"),("INDIA","Indian Exploration"),("CHANGE","Chang'e"),("COMMERCIAL","Commercial Spaceflight"),("ARTEMIS","Artemis"),("MODERN","Modern Lunar Exploration")]
RES=dict(S="SUCCESS",P="PARTIAL",F="FAILED",L="CREW LOST",C="UNDER WAY")
AD=["name","date","program","country","agency","vehicle","craft","crew","headline","objective","significance","outcome","result","art"]
P=dict(PROG);out=[];ids=set()
for f in(1,2):
    for no,s in enumerate(open(f"{K}/Tools/arsiv/gorevler_{f}.txt",encoding="utf-8"),1):
        s=s.strip()
        if not s or s[0]=="#":continue
        p=s.split("|");assert len(p)==14,(f,no,len(p),s[:60])
        m=dict(zip(AD,p));datetime.date.fromisoformat(m["date"]);assert m["program"] in P and m["result"] in RES,(f,no)
        i=re.sub(r"[^a-z0-9]+","-",m["name"].lower()).strip("-");assert i not in ids,i;ids.add(i)
        m["id"]=i;m["year"]=int(m["date"][:4]);m["result"]=RES[m["result"]];m["crew"]="" if m["crew"]=="-" else m["crew"];m["status"]="COMING_SOON"
        assert all(ord(c)<128 for c in s),(f,no,[c for c in s if ord(c)>127]);out.append(m)
CAP=dict(f_moon="The Moon, NASA photograph",f_terrain="Lunar surface, NASA photograph",f_farside="Lunar far side, NASA photograph",f_bootprint="Apollo 11 bootprint, NASA photograph",f_flightdeck="Discovery flight deck, NASA photograph",f_earth="Earth from Apollo 17, NASA photograph",f_mars="Mars, from a NASA surface map",f_venus="Venus, from a NASA radar map",f_jupiter="Jupiter, from a NASA map",f_pluto="Pluto, from a NASA map",f_europa="Europa, from a NASA map")
def photo(m):
    i,p=m["id"],m["program"]
    if i=="apollo-11":return"f_bootprint"
    if i in("luna-3","chang-e-4","chang-e-6"):return"f_farside"
    if i in("mars-orbiter-mission",):return"f_mars"
    if i in("messenger","bepicolombo","parker-solar-probe","aditya-l1","giotto","near-shoemaker","cassini-huygens","hayabusa","hayabusa2","rosetta-and-philae","dawn","osiris-rex","dart","james-webb-space-telescope"):return""
    if i=="new-horizons":return"f_pluto"
    if i=="europa-clipper":return"f_europa"
    if p=="SHUTTLE"and m["craft"]=="Discovery":return"f_flightdeck"
    if p=="APOLLO":return"f_earth"if i in("apollo-1","apollo-4","apollo-5","apollo-6","apollo-7","apollo-9")else"f_moon"if i in("apollo-8","apollo-10","apollo-13")else"f_terrain"
    if p in("LUNA","RANGER","LUNOKHOD","CHANGE"):return"f_terrain"
    if p in("ORBITER","ZOND","ARTEMIS","MODERN")or i.startswith("chandrayaan"):return"f_moon"
    return dict(MARS="f_mars",INNER="f_venus",DEEP="f_jupiter").get(p,"f_earth")
for m in out:
    m["date_label"]={"apollo-1":"DATE OF THE FIRE","soyuz-t-10a":"LAUNCH ATTEMPT","vanguard-tv3":"LAUNCH ATTEMPT"}.get(m["id"],"LAUNCHED")
    m["photo"]=photo(m);m["photo_caption"]=CAP.get(m["photo"],"");k=m["art"]
    m["art"]=re.sub(r"[^a-z0-9]+","_",k.replace("nasa:","n ").lower()).strip("_")[:40];m["art_source"]=k
    assert all(not a or os.path.exists(f"{K}/Content/Data/Archive/{a}.img")for a in(m["art"],m["photo"])),(m["id"],m["art"],m["photo"])
out.sort(key=lambda m:(m["date"],m["name"]))
os.makedirs(f"{K}/Content/Data",exist_ok=True)
json.dump(dict(version=1,programs=[dict(id=a,name=b)for a,b in PROG],missions=out),open(f"{K}/Content/Data/HistoricalMissions.json","w",encoding="utf-8"),indent=1)
print(len(out),"missions",out[0]["year"],out[-1]["year"],len(set(m["program"]for m in out)),"programs")
print(collections.Counter(m["result"]for m in out));print(collections.Counter(m["art"]for m in out))
