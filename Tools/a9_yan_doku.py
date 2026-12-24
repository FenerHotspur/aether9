# ITV-01'in yan odaları (sahibin oval/halka oda paketi) + konsol ve koltuk (sahibin iç mekân paketi). python3 Tools/a9_yan_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
# --- konsol: ön pano, eğik şerit, temiz tabla, kapaklı gövde
i=oku('indoor_control_console');p=duz(i,[(167.5,145.6),(907.5,86),(943,252.5),(196,354)],1000,300);s=duz(i,[(196,354),(943,252.5),(977.5,315),(235,437)],1000,120)
t=ton(duz(i,[(760,366),(975,326),(1062,356),(845,408)],300,300));d=duz(i,[(238.7,541),(430.6,525.6),(422.5,732),(229,779)],300,340)
s[:,535:752]=s[:,207:424]                                # kolun örttüğü yer: aynı şeritteki üç düğmeli modül
k=np.zeros(p.shape[:2],np.uint8);k[236:300,566:632]=255;p=cv2.inpaint(p,k,5,cv2.INPAINT_TELEA)
kaydet('Konsol',[(p,0,0),(s,0,304),(t,0,430),(d,304,430)])
# --- koltuk: sırt (sol yarı aynalı), baş, oturak, kemer rengi
i=oku('indoor_crew_chair');b=ayna(duz(i,[(495,203),(768,211),(691.5,541),(422,530)],400,480));h=duz(i,[(580,56),(732,64),(734,182),(552,170)],400,200);o=duz(i,[(286,545),(650,598),(484,706),(236,626)],400,400);y=duz(i,[(742,70),(772,110),(800,560),(735,640)],120,400)
kaydet('Koltuk',[(b,0,0),(h,0,484),(o,404,0),(y,810,0)])
