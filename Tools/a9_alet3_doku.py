# Üç kişilik yaşam alanı (sahibin üçüncü paketi): dolap, yemek ünitesi, bitki dolabı, ilk yardım, sandık. python3 Tools/a9_alet3_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
_o=oku;oku=lambda n:_o('living_'+n)
# --- üçlü dolap 150 x 170 x 55
i=oku('eva_locker_3bay');o=duz(i,[(232,44),(977,82),(970,742),(236,822)],1000,800);y=ton(duz(i,[(182,72),(232,48),(236,820),(186,772)],200,150))
# iç yan duvar (u: önden arkaya, v: yukarıdan aşağı) ve raf: resimdeki arka duvarın rengi; köşeler ve arka karanlık, ön kenar elle aşınmış
import numpy as _n
def _ic(w,h,taban,raf,toh):
    r=_n.random.RandomState(toh);g=lambda a,b:_n.asarray(Image.fromarray((r.rand(b,a)*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
    u=_n.linspace(0,1,w)[None,:]*_n.ones((h,1));v=_n.linspace(0,1,h)[:,None]*_n.ones((1,w))
    if raf: u,v=1-v,u                                   # rafta derinlik aşağıdan (ön) yukarı
    k=(1.12-.62*u**.8)*(.72+.28*_n.minimum(1,_n.minimum(v,1-v)*7))*(.86+.16*g(9,5)+.12*g(60,30))
    a=_n.array(taban,float)[None,None,:]*k[...,None]
    c=((g(w//3,h//3)+.5*g(40,16)>1.13+.30*u)|((u<.03)&(g(8,60)>.45)))[...,None]   # boya dökükleri: ön kenarda çok, içeride az
    a=_n.where(c,_n.array((74,66,56.))[None,None,:]*(.7+.5*k[...,None]),a)
    if raf:                                              # rafın ızgarası
        yy,xx=_n.mgrid[0:h,0:w];d=(((xx+yy)%7<4)&((xx-yy)%7<4))&(u>.06);a=_n.where(d[...,None],a*.45,a)
    return a.clip(0,255).astype('uint8')[...,::-1]       # BGR
kaydet('Dolap',[(o,0,0),(y,0,805),(_ic(380,150,(150,146,131),False,3),210,805),(_ic(380,150,(158,153,138),True,4),600,805)])
# --- yemek ünitesi 60 x 120 x 34: gövde önü (çekmecelerin arkası boş), üç çekmece yüzü ayrı
i=oku('food_rehydrator');u=duz(i,[(182,114),(602,154),(600,612),(190,556)],560,560);y=ton(duz(i,[(604,154),(738,104),(712,952),(600,1050)],260,860));C=[duz(i,P,420,130) for P in([(166,626),(508,686),(508,792),(168,726)],[(135,770),(478,838),(478,944),(138,874)],[(98,920),(442,992),(440,1100),(102,1020)])]
k=duz(i,[(243,602),(385,625),(352,662),(236,640)],200,120);kaydet('Yemek',[(u,0,0),(y,764,0)]+[(c,0 if n<2 else 430,565+(n%2)*135) for n,c in enumerate(C)]+[(k,430,700)])
# --- bitki dolabı 68 x 145 x 50
i=oku('hydroponics_unit');o=duz(i,[(140,142),(603,86),(597,1078),(147,1000)],600,950);y=ton(duz(i,[(604,86),(724,164),(716,985),(598,1078)],300,950));kaydet('Bitki',[(o,0,0),(y,605,0)])
# --- ilk yardım 60 x 88 x 22. Kızılhaç işareti Cenevre Sözleşmesi ile korunur: haç yeşile çevrilir.
i=oku('medical_cabinet');o=duz(i,[(296,108),(830,150),(828,880),(300,940)],640,860);h=o[:170].astype(np.float32);m=np.clip((h[...,2]-h[...,1]-22)/25,0,1);m[:, :230]=0;m[:,440:]=0;l=h.mean(2);g=np.stack([l*.62,l*1.02,l*.42],-1);o[:170]=(h*(1-m[...,None])+g*m[...,None]).astype(np.uint8)
y=ton(duz(i,[(200,134),(294,110),(298,938),(203,888)],200,860));kaydet('Medikal',[(o,0,0),(y,645,0)])
# --- sandık 92 x 40 x 46
i=oku('crew03_crate');o=duz(i,[(385,400),(1030,262),(1018,548),(388,742)],900,400);y=ton(duz(i,[(130,276),(383,402),(387,742),(146,586)],440,400));t=ton(duz(i,[(133,268),(750,142),(1030,240),(388,392)],900,440)) if 0 else duz(i,[(750,140),(1032,244),(388,398),(130,270)],440,900);t=np.rot90(t,1);kaydet('Sandik',[(o,0,0),(y,0,405),(t[:440,:500],450,405)])
