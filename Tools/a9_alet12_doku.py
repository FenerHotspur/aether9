# Acil erzak sandığı ve su bidonu (sahibin resmi, Alet/Yemek/aether9_food_emergency_rations). python3 Tools/a9_alet12_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
i=cv2.imread(K+'Yemek/aether9_food_emergency_rations.png')[...,:3].copy()
on=duz(i,[(255,594),(706,488),(706,652),(266,780)],900,400);yan=duz(i,[(136,470),(250,592),(260,776),(144,640)],440,400)
sil(on,360,225,745,250,5);sil(on,238,236,745,294,8);yaz(on,'LUNAR BASE SUPPLY',470,266,34)          # resimdeki "Mars mission" satırı: bu sandık Ay'dadır
bn=duz(i,[(669,352),(800,428),(800,634),(669,556)],320,460);by=duz(i,[(806,440),(912,398),(906,612),(806,636)],240,460);ut=duz(i,[(150,300),(560,200),(560,340),(150,420)],420,300)
kaydet('Erzak',[(ton(on),0,0),(ton(yan),0,410),(ton(bn),450,410),(ton(by),780,410)])
