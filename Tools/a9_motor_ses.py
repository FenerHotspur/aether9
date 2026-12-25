"""Builds the engine sounds of the base vehicles from Tools/a9_motor_ses.c: python3 Tools/a9_motor_ses.py [outdir]
Loops SW_DV_M<engine>_<station>_<Y load|B coast>: every loop holds the same number of engine cycles, so the game plays them
all at one cycle rate and cross-fades between rpm and load without beating. Engines: 0 six (van), 1 V8 (tanker), 2 diesel six (crane)."""
import subprocess,sys,os,numpy as np
from scipy.io import wavfile
from scipy.signal import resample,resample_poly
H=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1] if len(sys.argv)>1 else H+'/../Kaynak_Varliklar/08_Ses/Expedition';CYC=40
RPM=((700,1300,2200,3400),(600,1150,2000,3000),(600,1000,1500,2100))
#          exhaust body intake block valve air gear starter : what the driver hears, rms at the reference point (full load, station 2)
MIX=((1.00,.62,.55,.20,.085,.10,.016,.42),(1.05,.70,.42,.17,.070,.11,.018,.40),(.80,.55,.16,.42,.090,.10,.024,.40))
EXP=(.55,.50,.60,.55,.55,.50,.85,1)                      # how strongly a source follows its computed level
subprocess.run(['gcc','-O3','-march=native','-ffast-math',H+'/a9_motor_ses.c','-lm','-o','/tmp/motor'],check=True)
def run(*a):
    subprocess.run(['/tmp/motor',*map(str,a),'/tmp/m.f32'],check=True);return np.fromfile('/tmp/m.f32','f4').reshape(-1,8).astype(float)
def yaz(n,x): wavfile.write('%s/%s.wav'%(OUT,n),48000,np.int16(np.clip(x,-1,1)*32767))
# Third-octave shape of a 1960s cab interior (dB): engine sources are pulled three quarters of the way to it, so that no single
# firing order turns into a pure tone. The pulses, their order and their unevenness stay those of the computed engine.
TF=np.array([31,40,50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000.])
TD=np.array([-9,-6,-4,-2,-1,0,0,-1,-2,-3,-4.5,-6,-7,-8,-9.5,-11,-12.5,-14,-16,-18,-21,-24,-27,-31,-35,-40.])
def sekil(x,sr,g=None):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr)
    if g is None:
        P=np.abs(X)**2;L=np.array([10*np.log10(P[(f>=a/1.35)&(f<a*1.35)].sum()+1e-12) for a in TF]);g=.75*(TD-L);g-=g.mean();g=np.clip(g,-26,26)
    return np.fft.irfft(X*10**(np.interp(np.log(np.maximum(f,1)),np.log(TF),g)/20),len(x)),g
SEV=((-25,-22.5,-20,-18),(-24,-21.5,-19.5,-17.5),(-23,-21,-19,-17.5))   # dB rms under load; coasting is 3.5 dB quieter
yum=lambda x:np.tanh(x*.9)/.9
if __name__=='__main__':
    for e in range(3):
        ref=run(e,0,RPM[e][2],.9,CYC).std(0)+1e-9;ref[7]=1;loops={}
        for i,r in enumerate(RPM[e]):
            for tag,l in(('Y',.9),('B',.10)):
                S=run(e,0,r,l,CYC);lv=S.std(0)+1e-9;x=sum(S[:,k]/lv[k]*MIX[e][k]*(lv[k]/ref[k])**EXP[k] for k in range(7))
                n=int(round(len(x)/2));x=resample(x,n);X=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/48000);X*=1/(1+(28/np.maximum(f,1))**4)*1/np.sqrt(1+(f/7500)**4);loops[i,tag]=np.fft.irfft(X,n)
        eq=None
        for(i,t),x in loops.items():
            x,g=sekil(x,48000)
            if(i,t)==(0,'B'): eq=g;gain=10**((SEV[e][0]-3.5)/20)/x.std()
            yaz('SW_DV_M%d_%d_%s'%(e,i,t),yum(x*10**((SEV[e][i]-3.5*(t=='B'))/20)/x.std()))
        for mode,n in((1,'Mars'),(2,'Dur')):
            S=run(e,mode,RPM[e][0],.1,1);x=np.zeros(len(S))
            for k in range(7): x+=S[:,k]*MIX[e][k]/ref[k]**EXP[k]/max(run(e,0,RPM[e][0],.1,8)[:,k].std(),1e-9)**(1-EXP[k])
            x=sekil(x,96000,eq)[0]*gain
            if mode==1: x+=S[:,7]/max(S[:int(1.0*96000),7].std(),1e-9)*.060
            x=resample_poly(x,1,2);x-=np.convolve(x,np.ones(961)/961,'same')*.6
            if mode==1: x=x[:int(2.3*48000)];k=int(.6*48000);x[-k:]*=np.cos(np.linspace(0,np.pi/2,k))   # the loops take over between 1.7 and 2.3 s
            yaz('SW_DV_M%d_%s'%(e,n),yum(x))
    # Tyres, air and loose fittings in the cab, 8 s loop; the game scales it with speed.
    r=np.random.default_rng(1969);n=8*48000;f=np.fft.rfftfreq(n,1/48000);X=np.fft.rfft(r.standard_normal(n))
    X*=1/np.sqrt(1+(f/110)**2.4)/(1+(30/np.maximum(f,1))**4)*(1+1.2*np.exp(-((f-190)/60)**2)+.5*np.exp(-((f-820)/260)**2));x=np.fft.irfft(X,n)
    t=np.arange(n)/48000;x*=1+.18*np.sin(2*np.pi*t*3/8)+.12*np.sin(2*np.pi*t*7/8+1);yaz('SW_DV_Yol',yum(x/x.std()*.08))
