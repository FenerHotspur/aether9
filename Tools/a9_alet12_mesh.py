# Erzak sandığı (62 x 42 x 40) ve 20 litrelik su bidonu (17 x 34 x 46). python3 Tools/a9_alet12_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);exec('def simit'+open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read().split('def simit')[1].split('\n# ---')[0].split('\nm=')[0])
def duzle(m,ad): o=m.yaz(ad);o.data.materials[0]=bpy.data.materials.get('M_AL_Erzak') or bpy.data.materials.new('M_AL_Erzak');return o
m=M();F=(0,0,900,400);m.kutu(-21,21,-31,31,0,31,1.2,dict(on=F,yan=(0,410,440,400)),2);m.kutu(-21.6,21.6,-31.6,31.6,30.6,33.4,.5,dict(rk=CELIK),2);m.kutu(-21,21,-31,31,33,40,2.2,dict(),3)
for x in(-1,1):
    for y in(-1,1):
        for z in(0,1): m.kutu(*sorted((x*21.7,x*16.5)),*sorted((y*31.7,y*26)),*((-.3,5) if z==0 else (36,40.6)),1.0,dict(rk=CELIK),2)
for y in(-18,18): m.kutu(-23.2,-21.4,y-3,y+3,24,35.5,.4,dict(rk=CELIK),2);simit(m,(-23.4,y,24.5),2.0,.3,CELIK,16,6)
for s in(-1,1): m.yol([(-7,s*31.6,22),(-7,s*34,20),(-6,s*35,16),(6,s*35,16),(7,s*34,20),(7,s*31.6,22)],.8,KAUCUK,8)
O.append(duzle(m,'Erzak'))
m=M();m.kutu(-8.5,8.5,-17,17,0,33,1.8,dict(yan=(780,410,240,460),on=(450,410,320,460)),3)
for z in(4.5,28.5): m.kutu(-8.9,8.9,-17.4,17.4,z,z+3,.35,dict(rk=CELIK),1)
m.kutu(-8.2,8.2,-16.6,-3,32,43,3.0,dict(),4);m.kutu(-7.6,7.6,6.5,16.4,32,39.5,2.6,dict(),4)          # omuzlar
m.yol(yay((0,-4,40.5),(0,8,38.5),3.2),1.7,KREM,12);m.sil((0,12,39),(0,12.6,42.6),4.1,3.8,PIRINC,24,.05);m.sil((0,12.6,42.6),(0,12.7,43.4),2.2,None,PIRINC,18)
m.yol([(-9,-14,1),(-9.2,-14,16),(-9,-14,33),(-8.4,-13,39),(-3,-12,43.4),(3,-12,43.4),(8.4,-13,39),(9,-14,33),(9.2,-14,16),(9,-14,1)],.9,HAKI,6)
O.append(duzle(m,'Bidon'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((0,-26,0,14),(0,34,0,60))").replace("a.name[5:]","'Erzak'").replace("(0,4,12)","(0,2,20)").replace("cm.location=(-120,-8,52)","cm.location=(-150,-20,72)")
exec(_t)
