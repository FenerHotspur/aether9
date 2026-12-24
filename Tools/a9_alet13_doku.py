# Acil durum kartları: oyunun gerçek adımları (A9ItvFire, A9BaseSim::Repair, A9BaseSite fırtına, A9BaseFault tamir). python3 Tools/a9_alet13_doku.py
# Kurgu yok: kartta yazan her adım oyunda yapılabilir. Renk tek başına anlam taşımaz: simge, başlık ve bant biçimi de değişir.
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
W,H,S=336,470,4
FO=lambda ad,p:ImageFont.truetype(D+'Content/Slate/Fonts/%s.ttf'%ad,int(p*S))
KAGIT,MUR,KIR,KEH=(232,227,212),(44,42,40),(166,42,30),(204,132,28)
def sar(d,t,f,g):
    s='';L=[]
    for k in t.split():
        if d.textlength((s+' '+k).strip(),font=f)>g: L.append(s);s=k
        else: s=(s+' '+k).strip()
    return L+[s]
def simge(d,ad,x,y,r,c):
    x,y,r=x*S,y*S,r*S;k=int(r*.13);P=lambda *q:[(x+a*r,y+b*r) for a,b in q]
    if ad=='alev': d.polygon(P((0,-1),(.42,-.42),(.62,.12),(.50,.62),(0,.92),(-.50,.62),(-.62,.12),(-.34,-.18),(-.22,.10)),fill=c);d.polygon(P((.02,-.02),(.26,.36),(.20,.66),(0,.78),(-.20,.66),(-.24,.36)),fill=KAGIT)
    if ad=='basinc':
        d.arc([x-r,y-r,x+r,y+r],0,360,fill=c,width=k)
        for a in range(-135,136,45): q=math.radians(a-90);d.line([(x+math.cos(q)*r*.70,y+math.sin(q)*r*.70),(x+math.cos(q)*r*.86,y+math.sin(q)*r*.86)],fill=c,width=k)
        d.line(P((0,0),(-.44,.36)),fill=c,width=int(k*1.4));d.ellipse([x-r*.13,y-r*.13,x+r*.13,y+r*.13],fill=c)
    if ad=='gunes':
        d.ellipse([x-r*.44,y-r*.44,x+r*.44,y+r*.44],fill=c)
        for a in range(0,360,45): q=math.radians(a);d.line([(x+math.cos(q)*r*.60,y+math.sin(q)*r*.60),(x+math.cos(q)*r,y+math.sin(q)*r)],fill=c,width=int(k*1.3))
    if ad=='sigorta':
        d.rounded_rectangle([x-r*.66,y-r*.34,x+r*.66,y+r*.34],r*.14,outline=c,width=k);d.line(P((-1,0),(-.66,0)),fill=c,width=k);d.line(P((.66,0),(1,0)),fill=c,width=k)
        d.line(P((-.66,0),(-.18,0),(-.06,-.16)),fill=c,width=k);d.line(P((.10,.16),(.20,0),(.66,0)),fill=c,width=k)
def kart(bas,alt,ic,renk,adim,not_,tohum):
    i=Image.new('RGB',(W*S,H*S),KAGIT);d=ImageDraw.Draw(i)
    d.rectangle([0,0,W*S,92*S],fill=renk)
    if renk==KEH:                                       # dikkat: bandın altında çapraz tarama; kritik: düz bant
        for q in range(-20,W+20,22): d.polygon([(q*S,104*S),((q+11)*S,104*S),((q+19)*S,92*S),((q+8)*S,92*S)],fill=MUR)
    else: d.rectangle([0,92*S,W*S,97*S],fill=MUR)
    d.ellipse([14*S,14*S,78*S,78*S],fill=KAGIT);simge(d,ic,46,46,24,MUR)
    d.text((92*S,44*S),bas,font=FO('BarlowCondensed-Medium',40),fill=KAGIT,anchor='ls');d.text((93*S,70*S),alt,font=FO('BarlowCondensed-Regular',19),fill=KAGIT,anchor='ls')
    y=120
    for n,t in enumerate(adim,1):
        L=sar(d,t,FO('BarlowCondensed-Medium',24),(W-78)*S);d.rounded_rectangle([16*S,y*S,46*S,(y+30)*S],5*S,fill=MUR);d.text((31*S,(y+15.5)*S),str(n),font=FO('BarlowCondensed-Medium',24),fill=KAGIT,anchor='mm')
        for m,s in enumerate(L): d.text((60*S,(y+15+m*25)*S),s,font=FO('BarlowCondensed-Medium',24),fill=MUR,anchor='lm')
        y+=max(42,len(L)*25+18)
    d.line([(16*S,(H-84)*S),((W-16)*S,(H-84)*S)],fill=MUR,width=2*S)
    for m,s in enumerate(sar(d,not_,FO('BarlowCondensed-Regular',19),(W-34)*S)): d.text((17*S,(H-70+m*21)*S),s,font=FO('BarlowCondensed-Regular',19),fill=MUR,anchor='lm')
    assert y<H-80,(bas,y)
    d.ellipse([(W/2-5)*S,3*S,(W/2+5)*S,13*S],fill=MUR)      # asma deliği
    a=cv2.cvtColor(np.asarray(i.resize((W,H),Image.LANCZOS)),cv2.COLOR_RGB2BGR).astype(np.float32);g=np.random.default_rng(tohum)
    # yaşlanma: kâğıt sararır, köşeler tutulmaktan kirlenir, plastik kaplama çizilir
    b=cv2.GaussianBlur(g.normal(0,1,(H,W)).astype(np.float32),(0,0),26);b/=b.std();yy,xx=np.mgrid[0:H,0:W];kos=np.clip(1-np.minimum(np.hypot(xx-W,yy-H),np.hypot(xx,yy-H))/120.,0,1)**1.6
    a*=(1-.05*np.clip(b,0,2)[...,None]*np.array([1.6,1.0,.7]));a*=(1-.42*kos*(.6+.4*np.clip(b,-1,1)))[...,None]*1.
    c=np.zeros((H,W),np.uint8)
    for _ in range(34): x0,y0=g.integers(0,W),g.integers(0,H);q=g.uniform(0,6.28);l=g.uniform(12,70);cv2.line(c,(int(x0),int(y0)),(int(x0+math.cos(q)*l),int(y0+math.sin(q)*l)),int(g.integers(40,120)),1,cv2.LINE_AA)
    a+=c[...,None]*.16;return np.clip(a,0,255).astype(np.uint8)
import math
K4=[kart('FIRE','MARS SHIP','alev',KIR,['Cut the power to the fan','Take the extinguisher. It hangs between the windows','Spray the flame until it is gone','Fit the spare fan'],'Without weight a flame is round, blue and quiet. If the power is on, it comes back.',1),
    kart('AIR LOSS','LUNAR BASE','basinc',KIR,['Read the cabin pressure gauge','Suit on. Close the hatch behind you','Go to the service panel beside the outer door','Fit one new door seal'],'Look for ice at the door. Escaping air freezes and shows the leak.',2),
    kart('SOLAR STORM','LUNAR BASE','gunes',KEH,['Everybody inside HAB-01','Close both hatches','Stay in. Read the dose gauge','Outside work waits 30 hours'],'The flare is light. The protons come half an hour later. You cannot feel them.',3),
    kart('BLOWN FUSE','LUNAR BASE','sigorta',KEH,['Open the box on the lamp post','Hold the probes on each fuse','Needle moves: good. Needle stays: blown','Change only the blown one'],'A fuse that blows twice has a reason. Look at the cable.',4)]
kaydet('Kart',[(K4[0],0,0),(K4[1],340,0),(K4[2],680,0),(K4[3],0,476)])
cv2.imwrite('/tmp/kart.jpg',np.hstack(K4))
