# Dört acil durum kartı (21 x 29,4 cm). python3 Tools/a9_alet13_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0])
O=[]
for n,(x,y) in enumerate(((0,0),(340,0),(680,0),(0,476)),1):
    m=M();m.kutu(-.18,.18,-10.5,10.5,0,29.4,.12,dict(on=(x,y,336,470)),1);m.sil((-.1,0,28.9),(-.75,0,28.9),.55,.4,CELIK,14)      # başlıklı çivi
    o=m.yaz('Kart%d'%n);o.data.materials[0]=bpy.data.materials.get('M_AL_Kart') or bpy.data.materials.new('M_AL_Kart');O.append(o)
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((0,-39,0,0),(0,-13,0,0),(0,13,0,0),(0,39,0,0))").replace("a.name[5:]","'Kart'").replace("(0,4,12)","(0,0,14)").replace("cm.location=(-120,-8,52)","cm.location=(-110,-30,24)")
exec(_t)
