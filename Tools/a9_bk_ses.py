"""BAKKALIN SESLERİ: gerçek CC0 kayıtlardan üçer alış (Kayit_CC0) -> 08_Ses/Ev/SW_BK_*.wav (a9_fl_kur.py /Game/Florida/Ses altına alır).  python3 Tools/a9_bk_ses.py"""
s=open('/home/claude/aether9/Tools/a9_so_ses.py',encoding='utf-8').read();s=s[:s.index("def cam(t)")].replace("Florida/SirenOda/ses/","08_Ses/Ev/").replace('SW_SO_','SW_BK_');exec(s)
def don(x,n):      # başı sonuna yumuşak bağlanan döngü
    m=int(.06*SR);y=x[:n+m].copy();y[:m]=y[:m]*np.linspace(0,1,m)+y[n:n+m]*np.linspace(1,0,m);return y[:n]
for i in range(3):
    p=(1.,.95,1.06)[i]
    yaz('Can_%d'%(i+1),kat((al('ding1.wav',1.45*p,.8),.8,0),(al('ding1.wav',1.62*p,.6),.45,.11+.03*i)),.6)
    yaz('Dugme_%d'%(i+1),al('OGA/tools_04.ogg',1.2*p,.09),.5)
    yaz('Terazi_%d'%(i+1),kat((al(M('light',i),.8*p,.22),.6,0),(al('OGA/metal_spring_0%d.ogg'%(1+i%2),1.1*p,.40),.30,.03)),.55)
    yaz('Kavanoz_Ac_%d'%(i+1),kat((al(M('light',i+1),1.7*p,.14),.6,0),(al(M('light',i),2.2*p,.10),.4,.05)),.5)
    yaz('Kavanoz_Kapa_%d'%(i+1),kat((al(M('light',i),1.6*p,.16),.8,0),(al(M('light',i+1),2.0*p,.08),.35,.045)),.55)
    yaz('Kasa_Ac_%d'%(i+1),kat((al('OGA/gear0%d.flac'%(1+i),1.1*p,.16),.7,0),(al('ding1.wav',.98*p,1.1),.75,.09),(al('OGA/metal_sheet_0%d.ogg'%(1+i),1.1*p,.35),.35,.11),(al(M('light',i),.9*p,.12),.5,.30)),.8)
    yaz('Kasa_Kapa_%d'%(i+1),kat((al('OGA/gear0%d.flac'%(4+i),1.1*p,.18),.4,0),(al(M('medium',i),1.0*p,.22),.9,.15)),.7)
    yaz('Sandik_Ac_%d'%(i+1),kat((al(M('light',i+1),1.0*p,.12),.7,0),(al('OGA/metal_open_01.ogg',1.1*p,.40),.35,.06)),.65)
    yaz('Sandik_Kapa_%d'%(i+1),kat((al(M('medium',i),.75*p,.32),.9,0),(al(M('light',i),1.2*p,.10),.4,.05)),.75)
    yaz('Dolap_Ac_%d'%(i+1),kat((al('OGA/wood_misc_0%d.ogg'%(3+i if i<2 else 6),.8*p,.18),.6,0),(f_(rg.normal(0,1,int(.35*SR))*np.hanning(int(.35*SR)),300,2600),.05,.02)),.55)
    yaz('Dolap_Kapa_%d'%(i+1),kat((al('OGA/wood_close_0%d.ogg'%(1+i%2),.85*p,.30),.8,0),(al('OGA/wood_hit_0%d.ogg'%(3+i if i<2 else 8),.6*p,.22),.5,.015)),.7)
# değirmen: dişliler ve kırılan çekirdek, iki saniyelik döngü
n=int(2.0*SR);o=np.zeros(n+int(.2*SR));t=0.
g=[al('OGA/gear%02d.flac'%k,1.1,.12) for k in(7,8,9,10)];h=[al('OGA/wood_misc_0%d.ogg'%k,1.7,.05) for k in(3,4,6)]
while t<2.05:
    x=g[int(rg.integers(4))];i=int(t*SR);m=min(len(x),len(o)-i);o[i:i+m]+=x[:m]*rg.uniform(.35,.6)
    for _ in range(int(rg.integers(2,5))): x=h[int(rg.integers(3))];i=int((t+rg.uniform(0,.12))*SR);m=min(len(x),len(o)-i);o[max(i,0):i+m]+=x[:m]*rg.uniform(.15,.45) if m>0 else 0
    t+=rg.uniform(.075,.11)
o+=f_(rg.normal(0,1,len(o)),500,5000)*.03;x=don(o,n);sf.write(O+'SW_BK_Degirmen.wav',(x/np.abs(x).max()*.7).astype('f4'),SR,subtype='PCM_16')
print('tamam')
