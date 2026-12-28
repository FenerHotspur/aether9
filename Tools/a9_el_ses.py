"""Elde tutulan eşyanın sesleri -> 08_Ses/Ev/SW_FL_{Vur*,El*}.wav. Hepsi gerçek kayıt (CC0: Kenney, OGA; KAYNAK.md); yalnız kesilir, perdesi ve tepesi ayarlanır.   python3 Tools/a9_el_ses.py"""
import subprocess,glob
A='Kaynak_Varliklar/08_Ses/Kayit_CC0/';O='Kaynak_Varliklar/08_Ses/Ev/SW_FL_'
def yaz(g,ad,flt='',tepe=-4.,boy=.7):
    a='aformat=channel_layouts=mono,silenceremove=start_periods=1:start_threshold=-46dB,'+(flt+',' if flt else '')+'aresample=48000,atrim=0:%g,afade=t=out:st=%g:d=0.08'%(boy,boy-.08)
    r=subprocess.run(['ffmpeg','-v','info','-y','-i',g,'-af',a+',volumedetect','-ac','1','-f','null','-'],capture_output=True,text=True).stderr;m=float(r.split('max_volume:')[1].split(' dB')[0])
    subprocess.run(['ffmpeg','-v','error','-y','-i',g,'-af',a+',volume=%gdB'%(tepe-m),'-ac','1','-ar','48000','-c:a','pcm_s16le',O+ad+'.wav'],check=True)
for i in range(3):
    k=i+1
    yaz(A+'impactWood_medium_00%d.ogg'%i,'VurTahta_%d'%k);yaz(A+'impactWood_heavy_00%d.ogg'%i,'VurOdun_%d'%k)
    yaz(A+'impactMetal_light_00%d.ogg'%i,'VurSac_%d'%k);yaz(A+'impactMetal_medium_00%d.ogg'%i,'VurMetal_%d'%k);yaz(A+'impactMetal_heavy_00%d.ogg'%i,'VurAgir_%d'%k)
    yaz(A+'impactGeneric_light_00%d.ogg'%i,'VurYumusak_%d'%k,'lowpass=f=1400',-7.)
yaz(A+'cardSlide4.wav','ElKavra','lowpass=f=3800',-9.,.22);yaz(A+'cardShove2.wav','ElSavur','lowpass=f=2600',-10.,.28)
