# A9SunSim.h, bağımsız bir gökbilim kitaplığıyla (PyEphem) karşılaştırılır.   python3 Tools/testler/gunes_sina.py
import ephem,math,subprocess,random
random.seed(3);G=[(random.randint(1960,1978),random.randint(1,12),random.randint(1,28),random.random()*24) for _ in range(3000)]
R=[list(map(float,l.split())) for l in subprocess.run(['/tmp/gs/g','x'],input='\n'.join('%d %d %d %.6f'%g for g in G),capture_output=True,text=True).stdout.splitlines()]
ay=lambda a,b,c,d:math.degrees(math.acos(min(1,math.sin(b)*math.sin(d)+math.cos(b)*math.cos(d)*math.cos(a-c))));S=[];M=[];F=[]
for g,r in zip(G,R):
    o=ephem.Observer();o.lat,o.lon='28.6','-80.6';o.elevation=0;o.date=ephem.Date((g[0],g[1],g[2]))+g[3]/24;s=ephem.Sun(o);m=ephem.Moon(o);k=math.radians
    if s.alt>0.02: S.append(ay(k(r[0]),k(r[1]),s.az,s.alt))
    if m.alt>0.02: M.append(ay(k(r[2]),k(r[3]),m.az,m.alt))
    F.append(abs(r[4]-m.phase/100))
print('Güneş: %d an, en büyük fark %.3f°, ortalama %.3f°'%(len(S),max(S),sum(S)/len(S)));print('Ay: %d an, en büyük %.3f°, ortalama %.3f°; evre farkı en çok %.3f'%(len(M),max(M),sum(M)/len(M),max(F)))
assert max(S)<.05 and max(M)<1. and max(F)<.02
