import numpy as np,soundfile as sf,sys
from kokoro_onnx import Kokoro
from scipy.signal import butter,sosfilt,fftconvolve
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');SR=24000;g=K.get_voice_style;rng=np.random.default_rng(9)
def kisi(tini,ezgi):                                     # ilk 128: ses rengi, son 128: ezgi ve vurgu
    t=sum(g(v)*w for v,w in tini);e=sum(g(v)*w for v,w in ezgi);x=t.copy();x[...,128:]=e[...,128:];return x
KISI={'E':(kisi([('bm_george',.6),('am_fenrir',.4)],[('am_fenrir',.6),('bm_george',.4)]),.93,'en-gb'),
      'D':(kisi([('bf_emma',.65),('af_heart',.35)],[('af_heart',.7),('bf_emma',.3)]),.92,'en-gb'),
      'S':(kisi([('am_puck',.5),('am_michael',.5)],[('am_puck',.7),('am_michael',.3)]),1.0,'en-us')}
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def soyle(k,metin,hiz=1.,guc=0.,bitis=0.):
    v,h,l=KISI[k];s,_=K.create(metin,voice=v,speed=h*hiz,lang=l);a=np.where(np.abs(s)>.008)[0];s=s[max(a[0]-300,0):a[-1]+1400].astype(np.float32)
    s/=np.sqrt(np.mean(s[np.abs(s)>.02]**2))/.085
    if bitis: s*=np.interp(np.arange(len(s)),[0,len(s)*.55,len(s)],[1,1,1-bitis]).astype(np.float32)      # cümle sonu yutulur
    return s*10**(guc/20)
def nefes(d=.32,guc=.006):
    n=int(SR*d);t=np.linspace(0,1,n);return (bp(rng.standard_normal(n),700,5200)*np.sin(np.pi*t**.7)**2*guc).astype(np.float32)
def oda(x):                                              # gemi mutfağı: küçük, sert, kısa yankı
    n=int(SR*.22);ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*28);ir=bp(ir,250,6500);ir/=np.sqrt(np.sum(ir**2));w=fftconvolve(x,ir)[:len(x)];return x+.16*w
# (kişi, önce sessizlik sn, nefes, [(metin,hız,dB,bitiş), sessizlik, ...])
KAHVE=[('D',.3,0,[("Who... made this coffee?",.9,0,0)]),
('E',.55,0,[("Why?",.95,-2,0)]),
('D',.5,0,[("Medical interest.",.95,-1,.2)]),
('E',.7,1,[("It is hot. It is brown.",1.0,0,0),.22,("And it is in a bag.",.95,-1,0),.35,("That is three out of four.",.95,-1,.2)]),
('D',.45,0,[("What is the fourth?",1.,0,0)]),
('E',.95,0,[("Coffee.",.82,-3,.2)]),
('D',1.0,1,[("My mother boiled hers three times.",.92,-1,0),.3,("You could stand a spoon in it!",1.04,1,0),.45,("I complained... every morning, for eighteen years.",.9,-2,.35)]),
('E',.9,0,[("And now?",.88,-3,0)]),
('D',1.15,1,[("Now...",.8,-3,0),.4,("I would pay a month of salary, for one cup.",.86,-4,.45)])]
SES=[('E',.4,0,[("Be quiet for a moment.",1.02,-1,0)]),
('S',.4,0,[("What is it?",1.05,0,0)]),
('E',.8,0,[("Nothing.",.85,-2,0),.35,("That is the problem.",.95,0,0),.4,("There is a fan behind this wall that always clicks.",1.,0,0),.35,("It has stopped clicking.",.88,-2,.2)]),
('S',.5,0,[("Is that... not good?",1.,0,0)]),
('E',.6,1,[("Machines do not get better by themselves.",.95,-1,.1),1.1,("Wait.",1.0,-3,0),.9,("There! Click.",1.,1,0)]),
('S',.7,0,[("You are smiling.",.95,-1,0)]),
('E',.3,0,[("I am not!",1.1,1,0),.25,("It is a very ugly sound.",.95,-2,.2)]),
('S',.6,0,[("You named it. Did you not?",.96,-1,0)]),
('E',.7,0,[("That is none of your business.",1.05,0,0),1.2,("His name is Otto.",.82,-5,.3)])]
def sahne(L):
    o=[]
    for k,bos,nf,P in L:
        o.append(np.zeros(int(SR*max(bos-(.3 if nf else 0),.02)),np.float32))
        if nf:o.append(nefes())
        for p in P: o.append(np.zeros(int(SR*p),np.float32) if isinstance(p,float) else soyle(k,*p))
    return np.concatenate(o+[np.zeros(SR//2,np.float32)])
def f0(x):
    r=[]
    for i in range(0,len(x)-1200,600):
        w=x[i:i+1200]*np.hanning(1200)
        if np.sqrt(np.mean(w**2))<.02:continue
        a=np.correlate(w,w,'full')[1199:];lo,hi=SR//380,SR//65;j=lo+np.argmax(a[lo:hi])
        if a[j]>.45*a[0]:r.append(SR/j)
    return np.array(r)
if __name__=='__main__':
    for ad,L in(('kahve',KAHVE),('otto',SES)):
        x=oda(sahne(L));n=bp(rng.standard_normal(len(x)),60,900)*.0016;x=np.tanh((x+n)*1.5)/1.5;x=x/np.abs(x).max()*.85;sf.write(ad+'.wav',x,SR);print(ad,len(x)/SR)
    for k in KISI:
        q=f0(soyle(k,"You could stand a spoon in it! I complained every morning for eighteen years."));print(k,'perde ort %.0f Hz, oynama %.1f yarım ton'%(np.median(q),np.std(12*np.log2(q/np.median(q)))))
