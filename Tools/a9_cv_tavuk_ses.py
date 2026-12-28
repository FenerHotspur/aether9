"""Earl'ün tavukları ve horozu -> SW_AK_CvTavuk_*, CvTavukUrk_*, CvHoroz_*.   python3 Tools/a9_cv_tavuk_ses.py <ESC-50 kliplerinin klasörü>
Gerçek kayıtlar, her biri CC0 (freesound, ESC-50'nin LICENSE dosyasında tek tek yazılı): 08_Ses/Kayit_CC0/KAYNAK.md. Bir ötüşün kendisi kesilir, arkasındaki ıssızlık atılır; ses değiştirilmez, yalnız düzeyi ve başı sonu."""
import sys,glob,os,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt,resample_poly
G=sys.argv[1]+'/';O='/home/claude/aether9/Kaynak_Varliklar/Florida/AgirKurtarma/gorev/ses/SW_AK_';SR=48000
def oku(f,a,b):
    s,x=wavfile.read(G+f+'.wav');x=x.astype('f')/32768;x=x if x.ndim==1 else x.mean(1);x=x[int(a*s):int(b*s)];x=resample_poly(x,160,147);return sosfiltfilt(butter(3,180,'high',fs=SR,output='sos'),x)
def yaz(ad,x,rms,sus=.03):
    n=int(.006*SR);m=int(sus*SR);x=x.copy();x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m)**1.5;x*=10**(rms/20)/np.sqrt((x**2).mean());t=np.abs(x).max();x*=min(1,.8/t);wavfile.write(O+ad+'.wav',SR,(x*32767).astype('i2'));return O+ad+'.wav'
L=[]
for i,(f,a,b) in enumerate((('3-187549-B-6',.12,1.05),('4-200330-A-6',2.0,3.75),('4-197103-A-6',.0,.95),('4-232495-A-6',1.55,2.90),('4-234879-A-6',1.6,2.9),('4-197103-A-6',3.35,4.2))): L.append(yaz('CvTavuk_%d'%(i+1),oku(f,a,b),-27))
for i,(f,a,b) in enumerate((('3-187549-B-6',1.45,2.15),('4-232495-A-6',2.75,3.55),('3-187549-A-6',2.40,3.45))): L.append(yaz('CvTavukUrk_%d'%(i+1),oku(f,a,b),-22))
for i,(f,a,b) in enumerate((('4-164859-A-1',.36,2.9),('4-208021-A-1',.05,2.12),('5-233160-A-1',.31,1.98))): L.append(yaz('CvHoroz_%d'%(i+1),oku(f,a,b),-20,.12))
print(subprocess.run(['python3','/home/claude/aether9/Tools/a9_ses_olc.py',*L],capture_output=True,text=True).stdout)
