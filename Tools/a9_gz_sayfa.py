# THE HALCYON COURIER: eve atılan günlük gazetenin ön yüzü, 14, 15 ve 16 Temmuz 1969 -> Florida/Gazete/T_GZ_<gün>.png.   python3 Tools/a9_gz_sayfa.py [bak]
# CANLANDIRMADIR: gazete, kasaba ve olaylar kurgudur; sayfanın altında RECONSTRUCTION yazar. 15 Temmuz sayısı oyuncunun ilk görevini anlatır: altı el, bir motor. Her sonuçta doğru olacak kadarını söyler.
import numpy as np,cv2,os,sys
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Florida/Gazete/';os.makedirs(K,exist_ok=True)
G=lambda z:ImageFont.truetype(R+'Content/Slate/Fonts/EBGaramond-Regular.ttf',z);S=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf',z)
FB,LB=44,46
W,H=1400,2000;C=(40,38,36)
SAYI={
14:('MONDAY, 14 JULY 1969','ENGINE DUE AT HARBOR TODAY','It is heavy, it is late, and it needs six people.',[
 (None,"The ship tied up on Sunday evening. In its hold is one rocket engine, wrapped like a present that nobody may open. It goes to the pad by road, because the road is what we have."),
 (None,"The harbor asks the public to keep to the right, and to admire from a distance."),
 ('CRANE MAN NOT NERVOUS',"The crane operator was asked whether he was nervous. He said no. Asked what the load weighs, he gave the figure to the pound, and then said that he had not slept much."),
 ('CHICKEN CROSSES COAST ROAD',"Traffic stopped for four minutes near the Quay on Saturday. The chicken's reasons are not known."),
 ('TIDES',"High water in the lagoon at half past nine. Bring the small boat in."),
 ('LOST',"One glove, left hand, brown leather. The owner would like it back, since he still has the other one.")]),
15:('TUESDAY, 15 JULY 1969','SIX PEOPLE, ONE ENGINE','It crossed the county in a day. Nobody met all the others.',[
 (None,"The rocket engine that came by sea on Sunday reached Cape Halcyon yesterday. A crane man lifted it, one driver started with it, another driver finished with it, and a helicopter took what would not fit on the road."),
 (None,"A woman with a white glove and a dial had the last word. She did not wish to be quoted. The dial, she said, had already said it."),
 ('TRUCK BOILS ON CAUSEWAY',"The first truck stopped on the Causeway in a cloud of its own making. The driver was seen giving it water and speaking to it kindly."),
 ('DEER UNHURT',"A deer that stood in the coast road yesterday morning has left it again. It gave no statement."),
 ('WHO IS IT FOR',"The engine has a pilot. According to the gate, the pilot was asleep the whole time."),
 ('TIDES',"High water in the lagoon at a quarter past ten. The wind goes round to the east.")]),
16:('WEDNESDAY, 16 JULY 1969','EVERYBODY IS LOOKING UP','The bridge is full. The diner is out of pie.',[
 (None,"Cars have stood along the coast road since Monday, nose to the water. The police stopped counting at the bridge. A family from Ohio has brought its own table."),
 (None,"Those who live here went to work as usual, and looked up as usual."),
 ('PIE: A STATEMENT',"The diner on Oak Road ran out of cherry pie at ten past eight. Connie says there will be more at noon, and that shouting does not make it bake faster."),
 ('WORK GOES ON AT BAY 3',"The lights in Bay 3 burned until after midnight. Somebody is learning something in there."),
 ('FOUND',"One glove, left hand, brown leather. It was on the crane the whole time."),
 ('TIDES',"High water in the lagoon at eleven. It will come in whether or not anybody looks.")])}
def sar(d,t,f,w):
    o=[];s=''
    for k in t.split():
        if d.textlength((s+' '+k).strip(),font=f)>w: o.append(s);s=k
        else: s=(s+' '+k).strip()
    return o+[s]
def resim(g,w,h):      # tahta baskı çizim: kendi çizimimiz, fotoğraf değildir
    i=Image.new('L',(w*2,h*2),236);d=ImageDraw.Draw(i);Q=w*2;Z=h*2;ufuk=int(Z*.74)
    for y in range(0,ufuk,14): d.line([0,y,Q,y],fill=200 if y<ufuk*.5 else 214,width=3)
    if g==14:      # rıhtım vinci ve asılı motor
        d.rectangle([0,ufuk,Q,Z],fill=120);[d.line([0,y,Q,y+6],fill=90,width=4) for y in range(ufuk+12,Z,20)]
        a=(Q*.22,ufuk);d.line([a,(Q*.30,Z*.12)],fill=30,width=22);d.line([(Q*.38,ufuk),(Q*.30,Z*.12)],fill=30,width=22);[d.line([(Q*(.22+.08*k/5),ufuk-(ufuk-Z*.12)*k/5),(Q*(.38-.08*(k+1)/5),ufuk-(ufuk-Z*.12)*(k+1)/5)],fill=40,width=9) for k in range(5)]
        d.line([(Q*.18,Z*.20),(Q*.82,Z*.10)],fill=30,width=20);d.line([(Q*.72,Z*.115),(Q*.72,Z*.36)],fill=30,width=6);cx,cy=Q*.72,Z*.36
        d.rectangle([cx-46,cy,cx+46,cy+60],fill=60);d.polygon([(cx-34,cy+60),(cx+34,cy+60),(cx+92,cy+210),(cx-92,cy+210)],fill=50);[d.arc([cx-92,cy+190,cx+92,cy+230],0,180,fill=20,width=6)]
    elif g==15:      # yol, çekici, dorse, üstünde helikopter
        d.rectangle([0,ufuk,Q,Z],fill=150);d.polygon([(0,Z),(Q,Z),(Q,ufuk+50),(0,ufuk+70)],fill=104);[d.polygon([(x,Z*.90),(x+90,Z*.90),(x+84,Z*.915),(x-4,Z*.915)],fill=226) for x in range(40,Q,230)]
        y=ufuk+64;d.rectangle([Q*.20,y-44,Q*.62,y-22],fill=30);cx=Q*.40;d.ellipse([cx-150,y-190,cx+40,y-44],fill=70);d.polygon([(cx+30,y-160),(cx+150,y-196),(cx+150,y-40),(cx+30,y-76)],fill=56);d.rectangle([Q*.64,y-170,Q*.72,y-20],fill=34);d.rectangle([Q*.655,y-150,Q*.705,y-100],fill=205);d.rectangle([Q*.72,y-96,Q*.80,y-20],fill=44)
        for x in(.24,.28,.55,.59,.66,.77): d.ellipse([Q*x-30,y-32,Q*x+30,y+28],fill=18);d.ellipse([Q*x-11,y-13,Q*x+11,y+9],fill=170)
        hx,hy=Q*.80,Z*.20;d.line([(hx-190,hy-52),(hx+190,hy-60)],fill=30,width=8);d.ellipse([hx-30,hy-34,hx+88,hy+26],fill=40);d.line([(hx,hy-14),(hx-200,hy-26)],fill=40,width=20);d.line([(hx+10,hy+20),(hx+10,hy+150)],fill=40,width=5);d.polygon([(hx-34,hy+150),(hx+54,hy+150),(hx+78,hy+214),(hx-58,hy+214)],fill=60)
    else:      # sahilde yukarı bakanlar
        d.rectangle([0,ufuk,Q,Z],fill=168);rr=np.random.default_rng(16);d.rectangle([Q*.70,Z*.30,Q*.715,ufuk],fill=60);d.polygon([(Q*.70,Z*.30),(Q*.715,Z*.30),(Q*.7075,Z*.22)],fill=60);[d.line([(Q*.735,y),(Q*.755,y+24)],fill=90,width=5) for y in range(int(Z*.26),ufuk,24)];d.line([(Q*.735,Z*.25),(Q*.735,ufuk)],fill=80,width=6);d.line([(Q*.755,Z*.25),(Q*.755,ufuk)],fill=80,width=6)
        for k in range(17): x=Q*(.03+.057*k+.01*rr.normal());b=1+.25*rr.normal();b=max(.7,min(1.35,b));y=Z*.97;d.rounded_rectangle([x-24*b,y-150*b,x+24*b,Z],16,fill=int(rr.integers(30,80)));d.ellipse([x-17*b,y-196*b,x+17*b,y-156*b],fill=int(rr.integers(30,70)))
    a=np.asarray(i.resize((w,h),Image.LANCZOS)).astype('f')/255;y,x=np.mgrid[:h,:w];n=(np.sin((x+y)*2*np.pi/5.2)*np.sin((x-y)*2*np.pi/5.2))*.13;return np.clip(a*.94+n+np.random.default_rng(g).normal(0,.025,a.shape),0,1)
def sayfa(g):
    gun,bas,alt,L=SAYI[g];i=Image.new('RGB',(W,H),(228,217,192));d=ImageDraw.Draw(i);d.text((W/2,96),'THE HALCYON COURIER',font=S(92),fill=C,anchor='mm');d.line([50,166,W-50,166],fill=C,width=6);d.text((56,194),gun,font=G(36),fill=C,anchor='lm');d.text((W-56,194),'PORT HALCYON, FLORIDA.  TEN CENTS',font=G(36),fill=C,anchor='rm');d.line([50,222,W-50,222],fill=C,width=2)
    z=100
    while d.textlength(bas,font=S(z))>W-110: z-=2
    d.text((W/2,300),bas,font=S(z),fill=C,anchor='mm');d.text((W/2,386),alt,font=G(48),fill=C,anchor='mm')
    a=resim(g,1300,620)[...,None];p=np.float32((228,217,192))*a+np.float32((42,40,38))*(1-a);i.paste(Image.fromarray(p.clip(0,255).astype('uint8')),(50,430));d.text((W/2,1078),'Drawing for this paper.',font=G(32),fill=C,anchor='mm')
    X=[50,492,934];cw=416;x=0;y=1112;son=H-78
    for x9 in(479,921): d.line([x9,1118,x9,son-4],fill=(120,114,104),width=2)
    for b,t in L:
        f=G(FB);l=sar(d,t,f,cw);bl=sar(d,b,S(32),cw) if b else []
        if b and y+len(bl)*38+3*40>son: x+=1;y=1112
        for k in bl: d.text((X[x],y+6),k,font=S(32),fill=C);y+=40
        y+=8 if b else 0
        for k in l:
            if y+LB>son: x+=1;y=1112
            assert x<3,(g,'sığmadı',b);d.text((X[x],y),k,font=f,fill=C);y+=LB
        y+=22
    d.line([50,H-66,W-50,H-66],fill=C,width=2);d.text((W/2,H-38),'RECONSTRUCTION.  A paper of the Aether9 story, not a historical newspaper.',font=G(30),fill=(92,86,78),anchor='mm')
    a=np.asarray(i).astype('f');rg=np.random.default_rng(g);n=cv2.GaussianBlur(rg.normal(0,1,(H//8,W//8)).astype('f'),(0,0),6);n=cv2.resize(n/n.std(),(W,H));y_=np.arange(H)[:,None];kat=np.exp(-((y_-H/2)/5.)**2)*16-np.exp(-((y_-H/2-9)/7.)**2)*10      # ortadan katlanmıştı: bir ince gölge, bir ince ışık
    a=a+(n*1.1+rg.normal(0,2.2,(H,W))-kat)[...,None];cv2.imwrite(K+'T_GZ_%d.png'%g,cv2.cvtColor(a.clip(0,255).astype('uint8'),cv2.COLOR_RGB2BGR));return a.clip(0,255).astype('uint8')
P=[sayfa(g) for g in SAYI];Image.fromarray(np.hstack(P)).resize((2100,1000),Image.LANCZOS).save('/tmp/gz.jpg')
