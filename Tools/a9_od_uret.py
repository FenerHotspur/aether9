# 210 gün: gunler_*.txt + yol.txt -> oyun verisi (A9OdysseyDays.inl) ve belge. Depo kökünden: python3 Tools/a9_od_uret.py
import datetime,collections
K='Kaynak_Varliklar/Odyssey/'
L=[l.rstrip('\n').split('|') for i in (1,2,3,4) for l in open(K+'gunler_%d.txt'%i,encoding='utf-8') if l.strip() and l[0]!='#']
assert len(L)==210 and all(len(x)==8 for x in L) and len({x[0] for x in L})==len({x[3] for x in L})==len({x[4] for x in L})==210
Y={int(a.split()[0]):a.split() for a in open(K+'yol.txt')}
O=['OBSERVATION','ELECTRICAL','LIFE SUPPORT','PROPULSION','FLIGHT DECK','CARGO','MISSION ROOM','SHELTER','ENGINEERING','GALLEY','SCIENCE LAB','RADIO ROOM','MEDICAL','GYM','GARDEN','AIRLOCK','CABINS']
assert {x[1] for x in L}==set(O)
T='ESNCQDXRV';AD=['Engineering','Science','Navigation','Crew','Quiet day','Decision','Incident','Drill','Outside']
ACT=[(1,'Departure'),(11,'Stabilization'),(31,'Deep Space'),(61,'The Machine'),(91,'Isolation'),(121,'Beyond Earth'),(151,'Red Horizon'),(176,'Final Preparations'),(196,'Arrival')]
q=lambda s:'TEXT("'+s.replace('\\','\\\\').replace('"','\\"')+'")'
with open('Source/Aether9/Private/Odyssey/A9OdysseyDays.inl','w',encoding='utf-8') as f:
    f.write('// Tools/a9_od_uret.py üretir; elle değiştirme. Kaynak: Kaynak_Varliklar/Odyssey/gunler_*.txt\n// ad, yer, tür, görev, bitme şartı, anlatı, isteğe bağlı iş, neyi değiştirir\n')
    for x in L: f.write('{ %s, %d, %d, %s, %s, %s, %s, %s },\n'%(q(x[0]),O.index(x[1]),T.index(x[2]),*[q(v) for v in x[3:]]))
with open('Source/Aether9/Private/Odyssey/A9OdysseyPath.inl','w') as f:
    f.write('// Tools/a9_od_yol.cpp hesaplar: Dünya ve Mars uzaklığı (milyon km), hız (km/s, Güneş\'e göre), Güneş uzaklığı (AU), elektrik itkisi %, kütle (t). 10. günden 206. güne\n')
    for d in range(10,207): f.write('{ %s },\n'%', '.join('%sf'%(v if '.' in v else v+'.0') for v in Y[d][2:]))
D0=datetime.date(2033,4,13);C=collections.Counter(x[2] for x in L)
o=['# Mars Odyssey: the 210 days\n','Campaign design, 23 December 2026. All 210 days are written. **Being written is not being playable**: see the status table.\n',
'## The trip\n','| | |\n|---|---|','| Ship | AETHER9 ITV-01, 459 t (ITV01_RESEARCH.md) |','| Boarding, day 1 | 13 April 2033 |','| Departure burn, day 10 | 22 April 2033, 0.65 km/s from lunar distance |','| Burn into Mars orbit, day 207 | 5 November 2033, 0.60 km/s |','| Landing, day 209 to 210 | 7 to 8 November 2033 |',
'| Used on the way out | 132.7 t methane and oxygen, 25.5 t xenon |','| Way home with what is left | possible from 19 April 2035, 260 days |','| Radio delay on day 206 | 8 minutes 12 seconds one way |\n',
'The path was calculated with the planet positions, the thrust and the masses of the game (Tools/a9_od_yol.cpp). 210 days is this one mission, not a general travel time: other years need more time or more propellant. The method joins simple two-body burns near the planets to a calculated path around the Sun. It is not a full model with all planets.\n',
'## The crew\n','| Name | From | Work | Person |','|---|---|---|---|','| You | your choice | Commander | |','| Marit Solheim | Norway | Engineer | Exact, dry, sleeps badly. Trusts work more than words |','| Kofi Mensah | Ghana | Doctor, second commander | Warm and strict. Wants to repair things himself |','| Elena Ferreyra | Argentina | Geologist | Curious, hums on the radio, waits for one landing all her life |\n',
'They are invented people.\n','## Kinds of days\n','| Kind | Days |','|---|---|']+['| %s | %d |'%(AD[T.index(k)],C[k]) for k in T]+['',
'## Threads that run through the trip\n','- **Pump A:** you hear it on day 52, open it on day 70, plan it on day 90, smell it on day 135 and it fails on day 137. How hard that day is depends on what you did.','- **The storm:** seen on day 43, prepared on day 44, announced on day 45, lived on day 46. What it broke shows on day 48 or on day 74.','- **Batteries, filters, water, coolant, fuel:** one stock each for the whole trip. Nothing is refilled for a day.','- **People:** Marit\'s sleep, Kofi\'s father, Elena\'s question. Said in few words.','- **The landing place:** choices open on days 155 and 156, a vote on day 169, the last word on day 198.\n',
'## Status\n','| Part | State |','|---|---|','| 210 days written | done |','| Path, dates, distances, delay for every day | calculated |','| Rules, clock, stocks, crew, incidents in the game | in work |','| Rooms of the ship | not built |','| Playable days | none yet |\n','## The days\n']
for i,x in enumerate(L):
    d=i+1
    for a,(s,n) in enumerate(ACT):
        if s==d: o.append('\n### Act %d: %s (day %d to %d)\n'%(a+1,n,s,(ACT[a+1][0]-1 if a<8 else 210)))
    y=Y.get(d);w=(D0+datetime.timedelta(d-1)).strftime('%-d %B %Y')
    o+=['**Day %03d. %s**  '%(d,x[0]),'*%s, %s, %s%s*  '%(w,x[1].capitalize(),AD[T.index(x[2])].lower(),', Earth %.1f and Mars %.1f million km away, radio %.1f min'%(float(y[2]),float(y[3]),float(y[2])/17.987547) if y else ''),x[5]+'.  ','- Task: '+x[3]+'.','- Done when: '+x[4]+'.','- If you like: '+x[6]+'.','- Changes: '+x[7]+'.\n']
open('Documentation/MARS_ODYSSEY_210_DAYS.md','w',encoding='utf-8').write('\n'.join(o).replace('?.','?').replace('..','.'))
