"""Yeni Dünya'nın beyaz haritası (oyundaki M): sahibin Gemini çizimi (yolları ölçümümüzle 1 m içinde aynı), sahibin kâğıdı ve iğneleri -> Content/Data/Media/harita_fl.img (1920x1080), igne.img, harita_fl.txt     python3 Tools/a9_bh_masa.py"""
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';D=R+'Kaynak_Varliklar/Florida/BeyazHarita/sahip/';M=R+'Content/Data/Media/';W,H=1920,1080;MX,MY,MK=640,70,940
K=cv2.imread(D+'01_kagit.jpg')[62:802,62:1090].astype('f');K=cv2.resize(K,(W-60,H-40),interpolation=cv2.INTER_CUBIC)      # çerçevenin içi: kat izleri kalır
I=np.zeros((H,W,3),'f');I[:]=(20,22,24);yy,xx=np.mgrid[0:H,0:W].astype('f');rg=np.random.default_rng(3)
tah=np.float32((38,52,46))*(1+.05*cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype('f'),(0,0),3)[...,None]*3);I[:]=tah      # altta yeşil masa örtüsü, kâğıdın kenarında görünür
gol=np.zeros((H,W),'f');gol[28:H-12,38:W-22]=1;I*=(1-.55*cv2.GaussianBlur(gol,(0,0),12))[...,None];I[20:H-20,30:W-30]=K
g=cv2.imread(D+'04_gemini_kare.jpg').astype('f');g=cv2.resize(g,(MK,MK),interpolation=cv2.INTER_AREA);z=I[MY:MY+MK,MX:MX+MK];kat=z/np.maximum(cv2.GaussianBlur(z,(0,0),25),1);I[MY:MY+MK,MX:MX+MK]=np.clip(g*kat,0,255)
im=Image.fromarray(np.clip(I,0,255).astype(np.uint8)[:,:,::-1]);d=ImageDraw.Draw(im,'RGBA');f=lambda b,k='LiberationSerif-Regular':ImageFont.truetype('/usr/share/fonts/truetype/liberation/%s.ttf'%k,b);ink=(38,35,32,235)
d.rectangle([MX,MY,MX+MK,MY+MK],outline=ink,width=2);d.rectangle([MX-7,MY-7,MX+MK+7,MY+MK+7],outline=(38,35,32,120),width=1)
for i in range(1,6): a=i*MK/6;d.line([MX+a,MY,MX+a,MY+MK],fill=(50,50,60,34));d.line([MX,MY+a,MX+MK,MY+a],fill=(50,50,60,34))
for i in range(6): d.text((MX+(i+.5)*MK/6,MY-22),'ABCDEF'[i],font=f(17,'LiberationSans-Regular'),fill=ink,anchor='mm');d.text((MX-22,MY+(i+.5)*MK/6),str(i+1),font=f(17,'LiberationSans-Regular'),fill=ink,anchor='mm')
d.text((178,84),'PORT HALCYON',font=f(40),fill=ink);d.text((178,132),'and the lagoon coast, Florida',font=f(23,'LiberationSerif-Italic'),fill=ink);d.line([178,170,560,170],fill=ink,width=2)
b=MK/3000*500
for i in range(2): d.rectangle([178+i*b,985,178+(i+1)*b,992],fill=ink if i==0 else (246,244,238,255),outline=ink)
[d.text((178+i*b,972),t,font=f(15,'LiberationSans-Regular'),fill=ink,anchor='mm') for i,t in enumerate(('0','500','1000 m'))]
x=1755;d.line([1618,70,1618,1010],fill=(38,35,32,70),width=1);im.save(M+'harita_fl.img','JPEG',quality=93)
# iğneler: sahibin on ikisi, 4 x 3, her kare 260 x 220, ucu (100,212)
P=cv2.imread(D+'03_igneler.png',-1);n,L,S,C=cv2.connectedComponentsWithStats((P[...,3]>40).astype('uint8'));Q=sorted([s for s in S[1:] if s[4]>800],key=lambda s:(round(s[1]/250),s[0]));A=np.zeros((660,1040,4),np.uint8)
for i,s in enumerate(Q):
    x0,y0,w,h=s[:4];t=P[y0:y0+h,x0:x0+w];al=t[...,3]>128;ux=int(np.where(al[-4:].any(0))[0].mean());X=(i%4)*260+100-ux;Y=(i//4)*220+212-h;a=t[...,3:4]/255.;X0,X1=max(X,(i%4)*260),min(X+w,(i%4)*260+260);A[Y:Y+h,X0:X1]=t[:,X0-X:X1-X]
cv2.imencode('.png',A)[1].tofile(M+'igne.img')
px=lambda x,y:(round(MX+(x+1150)/3000*MK),round(MY+(y+1700)/3000*MK))
YER=[('ev',(700,102.6),'Y',10,'HOME','EVİN','HJEMME','Your bed, your radio, your bills. The door is open, because the lock is a rumour.','Yatağın, radyon, faturaların. Kapı açık, çünkü kilit bir söylentiden ibaret.','Din seng, din radio, dine regninger. Døren er åben, for låsen er kun et rygte.'),
 ('kasaba',(66,84),'Y',11,'THE DINER','LOKANTA','DINEREN','Coffee, pie and everyone\'s business. The grocery is next door.','Kahve, turta ve herkesin herkesten haberi. Bakkal hemen yanında.','Kaffe, tærte og alle kender alles sager. Købmanden ligger ved siden af.'),
 ('agir',(-560,-800),'G',3,'HEAVY RECOVERY','AĞIR KURTARMA','TUNG BJÆRGNING','Six people, one rocket engine. It starts with an alarm clock in Earl\'s house.','Altı insan, bir roket motoru. Earl\'ün evindeki çalar saatle başlar.','Seks mennesker, én raketmotor. Det begynder med et vækkeur hos Earl.'),
 ('garaj',(-898,-1030),'Y',0,"WALT'S GARAGE","WALT'IN GARAJI",'WALTS VÆRKSTED','Trucks go in broken and come out talking.','Kamyonlar bozuk girer, konuşarak çıkar.','Lastbiler kommer ind i stykker og ud igen med meninger.'),
 ('rihtim',(-590,-1312),'Y',7,'THE QUAY','RIHTIM','KAJEN','A crane, a hut and a time clock that remembers everyone.','Bir vinç, bir kulübe ve herkesi hatırlayan bir işbaşı saati.','En kran, et skur og et stempelur, der husker alle.'),
 ('bay3',(745,-837),'Y',6,'BAY 3','BAY 3','BAY 3','Receiving and inspection. Evi Alia reads what the road did to your cargo.','Kabul ve muayene. Evi Alia, yolun yüküne ne yaptığını okur.','Modtagelse og kontrol. Evi Alia læser, hvad vejen gjorde ved din last.'),
 ('siren',(820,-783),'Y',4,'THE SIREN ROOM','SİREN ODASI','SIRENERUMMET','One wheel, one lever, the whole coast listening.','Bir çark, bir kol ve dinleyen bütün bir kıyı.','Et hjul, et håndtag og en hel kyst, der lytter.'),
 ('ramp',(1020,-900),'Y',2,'THE LAUNCH PAD','FIRLATMA RAMPASI','AFFYRINGSRAMPEN','Empty for now. That is the whole point of everything else on this map.','Şimdilik boş. Haritadaki her şey bunun için var.','Tom indtil videre. Det er derfor, alt andet på kortet findes.')]
UZ=[('gol',150,8,'THE LAGOON','LAGÜN','LAGUNEN','A bench, a radio and a fishing rod. The fish have been briefed.','Bir bank, bir radyo, bir olta. Balıklar bilgilendirildi.','En bænk, en radio og en fiskestang. Fiskene er orienteret.'),('us',290,0,'HANGAR B','HANGAR B','HANGAR B','The old base. Trucks, cranes, a helicopter, and people with clipboards.','Eski üs. Kamyonlar, vinçler, bir helikopter ve elinde dosyayla gezenler.','Den gamle base. Lastbiler, kraner, en helikopter og folk med skriveplader.'),
 ('silo',430,9,'SILO-4','SILO-4','SILO-4','Closed since 1962. The lights still work, if you ask them properly.',"1962'den beri kapalı. Işıklar hâlâ yanıyor, doğru şalteri bulursan.",'Lukket siden 1962. Lyset virker stadig, hvis man spørger pænt.'),('gar',570,5,'HALCYON STATION','HALCYON İSTASYONU','HALCYON STATION','The train is on time. Nobody has explained this.','Tren vaktinde geliyor. Bunu kimse açıklayamadı.','Toget kommer til tiden. Ingen har kunnet forklare det.'),
 ('may',710,1,'MAY','MAY','MAY','A truck, a garage and five young trees. Someone still waters them.','Bir kamyon, bir garaj, beş fidan. Biri onları hâlâ suluyor.','En lastbil, en garage og fem unge træer. Nogen vander dem stadig.'),('deniz',850,3,'RECOVERY ONE','RECOVERY ONE','RECOVERY ONE','A capsule is down in the sea with three people in it. Fly the helicopter and lift them out.','Denize bir kapsül indi, içinde üç kişi var. Helikopteri uçur ve onları yukarı al.','En kapsel er landet i havet med tre mennesker om bord. Flyv helikopteren, og hejs dem op.'),
 ('rampa',980,3,'MOON EXPEDITION','AY SEFERİ','MÅNEEKSPEDITION',"Walk to the rocket, fly to the Moon, land, and come home.","Rokete yürü, Ay'a uç, in ve eve dön.",'Gå ud til raketten, flyv til Månen, land, og kom hjem.')]
s='# Yeni Dünya\'nın beyaz haritası (Tools/a9_bh_masa.py yazar). tür: Y bu kâğıttaki yer (kalemle işaretlenir), G görev, U kâğıdın dışındaki yer (gidilir). kare: %d %d %d dünya: -1150 -1700 3000\n# kimlik|u|v|tür|ad İngilizce|Türkçe|Danca|açıklama İngilizce|Türkçe|Danca|iğne\n'%(MX,MY,MK)
for a,p,t,ig,*y in YER: s+='|'.join([a,*map(str,px(*p)),t,*y,str(ig)])+'\n'
for a,v,ig,*y in UZ: s+='|'.join([a,str(x),str(v),'H' if a in('deniz','rampa') else 'U',*y,str(ig)])+'\n'
open(M+'harita_fl.txt','w',encoding='utf-8').write(s)
# önizleme
B=np.array(im)[:,:,::-1].copy()
for l in s.split('\n')[2:]:
    if not l: continue
    q=l.split('|');u,v,i=int(q[1]),int(q[2]),int(q[10]);t=cv2.resize(A[(i//4)*220:(i//4)*220+220,(i%4)*260:(i%4)*260+260],(95,80),interpolation=cv2.INTER_AREA);X,Y=u-37,v-77;a=t[...,3:4]/255.;a=a[:max(0,min(80,1080-Y))];t=t[:len(a)];B[Y:Y+len(a),X:X+95]=B[Y:Y+len(a),X:X+95]*(1-a)+t[...,:3]*a
cv2.imwrite('/tmp/masa.jpg',B)
