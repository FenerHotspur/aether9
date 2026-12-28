# Posta kutusunun sesleri: kapağın açılıp aşağı çarpması, kapanıp mandala oturması, bayrağın sürtünüp durması, zarfın sacda kayması. Gerçek kayıtlardan (Kenney, CC0: KAYNAK.md) -> Florida/Posta/ses/SW_PK_{Ac,Kapa,Bayrak,Zarf}_<1-3>.wav   python3 Tools/a9_pk_ses.py
s=open('/home/claude/aether9/Tools/a9_is_ses.py',encoding='utf-8').read();exec(s[:s.index('for k in range(3):')].replace("Florida/Ismaend/ses/","Florida/Posta/ses/"))
kr=lambda a,u:a[:int(u*SR)]*np.exp(-np.arange(min(len(a),int(u*SR)))/(.35*u*SR))
for k in range(3):
    ml=lambda i,p:oku('impactMetal_light_00%d.ogg'%((i+k)%5),p);mm=lambda i,p:oku('impactMetal_medium_00%d.ogg'%((i+k)%5),p);cs=lambda i,p:oku('cardSlide%d.wav'%(1,4,6,7)[(i+k)%4],p)
    yaz('SW_PK_Ac_%d'%(k+1),.85,[(kr(sz(ml(0,1.5),'high',700),.10),0.,.55),(kr(sz(cs(0,.7),'band',(700,3200)),.22),.05,.20),(kr(sz(mm(1,1.02+.03*k),'band',(180,5200)),.42),.27,.95),(kr(sz(mm(2,1.2),'band',(300,5200)),.18),.38+.012*k,.32),(kr(sz(ml(3,1.4),'high',500),.10),.45+.015*k,.15)])
    yaz('SW_PK_Kapa_%d'%(k+1),.75,[(kr(sz(cs(1,.8),'band',(700,3200)),.20),0.,.18),(kr(sz(mm(3,.90+.03*k),'band',(140,4800)),.40),.045,1.),(kr(sz(ml(2,1.7),'high',900),.07),.08,.55),(kr(sz(ml(4,1.5),'high',700),.06),.14,.20)])
    yaz('SW_PK_Bayrak_%d'%(k+1),.5,[(kr(sz(cs(2,.55),'band',(900,3600)),.20),0.,.28),(kr(sz(ml(1,1.55+.05*k),'band',(500,6500)),.16),.05,.85),(kr(sz(ml(4,1.8),'high',900),.06),.095,.22)])
    yaz('SW_PK_Zarf_%d'%(k+1),.45,[(kr(sz(cs(0,1.05),'high',500),.26),0.,.8),(kr(sz(cs(3,.9),'high',700),.16),.12,.4)])
