"""Calvin Monroe'nun gece istasyonu: sözleri okur, şarkıları AM radyosundan geçirir. Yer: Kaynak_Varliklar/Florida/Radyo.
python3 Tools/a9_fr_radyo.py <a9_sarki.py çıktısı ya da söyleyenli kayıtların klasörü>     İstenirse SW_CM_<ad>_Sesli.wav (şarkıcılı) önce alınır."""
import sys,os,re,numpy as np
from math import gcd
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
import soundfile as sf
B=os.path.dirname(os.path.abspath(__file__));O=B+'/../Kaynak_Varliklar/Florida/Radyo/';os.makedirs(O,exist_ok=True);SR=24000;r=np.random.default_rng(1060)
def bant(x,a,b): return sosfilt(butter(3,[a,b],'band',fs=SR,output='sos'),x)
def am(x,seviye):      # vericinin bandı, sıkıştırıcısı, lambalı alıcının yumuşak kırpması; hışırtıyı alıcının kendisi verir
    x=bant(x,110,4700);n=int(.05*SR);e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'))+1e-4;x=x*(e/np.percentile(e,90)+.12)**-.45;x/=np.percentile(np.abs(x),99.5);x=np.tanh(1.25*x);x=bant(x,110,4700)
    return x/np.sqrt((x**2).mean())*10**(seviye/20)
def yaz(ad,x): x=x*min(1,.87/np.abs(x).max());wavfile.write(O+ad+'.wav',SR,np.int16(x*32767));print(ad,'%.1f sn rms %.1f'%(len(x)/SR,20*np.log10(x.std())))
for ad,k in dict(Isik='Porch_Light',Duvar='Name_on_the_Wall',Tarla='Row_by_Row',Nehir='River_to_Stars',Yol='Causeway_Road',Gelgit='Low_Tide',Uzak='Far_Side',Sabah='Get_Up').items():
    f=next((q for q in('%s/SW_CM_%s_%s.wav'%(sys.argv[1],k,s) for s in('Sesli','Ezgili')) if os.path.exists(q)),None)
    if not f: continue
    if os.path.exists(O+'SW_FR_%s.wav'%ad) and os.path.getmtime(O+'SW_FR_%s.wav'%ad)>os.path.getmtime(f): continue
    x,s=sf.read(f,always_2d=True);x=x.mean(1);g=gcd(SR,s);x=resample_poly(x,SR//g,s//g);son=np.where(np.abs(x)>1e-4)[0][-1];yaz('SW_FR_'+ad,am(x[:son+SR//4],-19))
from kokoro_onnx import Kokoro
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');SES=dict(Calvin=(K.get_voice_style('am_onyx')*.7+K.get_voice_style('am_fenrir')*.3,.84,1.05),Wes=(K.get_voice_style('am_liam')*.6+K.get_voice_style('am_eric')*.4,.90,1.0));no=0
for l in open(B+'/../Content/Data/Media/yayin_florida.txt',encoding='utf-8'):
    if l[0]=='@': kim=l.split('|')[0][1:];st,hiz,pes=SES[kim];no=0;continue
    if l[0] in '#N\n': continue
    if l[0]=='S':
        o=[]
        for c in re.split(r'(?<=[.!?])\s+',l.split('|')[4]): s,q=K.create(c,voice=st,speed=hiz,lang='en-us');e=np.where(np.abs(s)>.008)[0];o+=[s[max(e[0]-200,0):e[-1]+1500],np.zeros(int(q*.55))]
        x=np.concatenate(o[:-1]).astype(float);n=int(len(x)*pes);x=np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x)      # yaklaşık bir perde pes
        g=gcd(SR,q);x=resample_poly(x,SR//g,q//g);yaz('SW_FR_%s_%d'%(kim,no),np.r_[np.zeros(SR//8),am(x,-18),np.zeros(SR//5)])
    no+=1
# Haberler: sahibin Gemini ile yaptığı okuma (asil/Ruth_Ellison.wav) 3 saniyelik sessizliklerden kesilir; varsa asil/Haber_Muzigi.* başa gelir. Hepsi aynı uzunlukta.
f=O+'asil/Ruth_Ellison.wav'
if os.path.exists(f):
    x,s=sf.read(f,always_2d=True);x=x.mean(1);n=int(.02*s);e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'));ses=np.where(e>.006)[0];k=np.where(np.diff(ses)>int(2.2*s))[0];P=np.split(ses,k+1);assert len(P)==10,len(P)
    muz=next((O+'asil/'+q for q in sorted(os.listdir(O+'asil')) if q.startswith('Haber_Muzigi')),None);H=np.zeros(0)
    if muz: h,q=sf.read(muz,always_2d=True);h=h.mean(1);g=gcd(SR,q);H=am(resample_poly(h,SR//g,q//g),-19)
    Q=[resample_poly(x[max(p[0]-int(.06*s),0):p[-1]+int(.12*s)],SR//gcd(SR,s),s//gcd(SR,s)) for p in P];uz=max(map(len,Q))+SR//2
    for i,q in enumerate(Q): yaz('SW_FR_Haber_%d'%(i+1),np.r_[H,np.zeros(SR//4),am(q,-18),np.zeros(uz-len(q))])
