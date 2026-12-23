# Kamu malı besteler, CC0 dizgi (Mutopia) + CC0 örnekler: kendi yorumumuz. Sonra 1969 programı (kurgusal, Kokoro sesi).
import mido, sys, subprocess
from ornek import *
def notalar(f):
    d=mido.MidiFile(f+'.midi'); out=[]; tpb=d.ticks_per_beat
    tm=[]; 
    for t in d.tracks:
        a=0
        for x in t:
            a+=x.time
            if x.type=='set_tempo': tm.append((a,x.tempo))
    tm=sorted(tm) or [(0,500000)]
    def sn(k):
        s=0; 
        for i,(a,te) in enumerate(tm):
            b=tm[i+1][0] if i+1<len(tm) else 1<<60
            if k<=a: break
            s+=(min(k,b)-a)*te/1e6/tpb
        return s
    for i,t in enumerate(d.tracks):
        a=0; on={}
        for x in t:
            a+=x.time
            if x.type=='note_on' and x.velocity: on.setdefault(x.note,[]).append((a,x.velocity))
            elif x.type in('note_off','note_on') and on.get(x.note):
                b,v=on[x.note].pop(0); out.append((sn(b),sn(a)-sn(b),x.note,v/127,i))
    return sorted(out)
def piyano(f,yol,hiz,son,pedal=1.2,taban=.36,rubato=.018,oda=2.4,islak=.26,kes=None):
    L=notalar(f); L=[(a/hiz,b/hiz,k,v,i) for a,b,k,v,i in L]; 
    if kes: L=[z for z in L if z[0]<kes]
    T=max(a+b for a,b,*_ in L); r=np.random.default_rng(3); P=Parca(T+son+4); hepsi={}
    for a,b,k,v,i in L: hepsi.setdefault(round(a,2),[]).append(k)
    son_a=None
    for a,b,k,v,i in L:
        ust=k==max(hepsi[round(a,2)]); yav=1+.012*np.sin(a*.55)
        P.nota('pno',k,a+r.normal(0,rubato*.35)+(0 if ust else rubato*.5)+.12*np.sin(a*.35)+.3,b+pedal,(taban+.34*(v-.5))*(1.12 if ust else .8)*(1+r.normal(0,.06)),(k-62)/60)
    P.bitir(yol,T+son,oda,islak,-21,3)
def hava():
    L=notalar('bach_air_bmv_1068'); T=max(a+b for a,b,*_ in L); h=.82; P=Parca(T/h*1+10); r=np.random.default_rng(5)
    ez=[z for z in L if z[4]==1]; al=[z for z in L if z[4]==2]
    for a,b,k,v,i in ez: P.nota('solo',k,a/h+.2,b/h*1.03,.5,-.15,at=.12 if b<.4 else .2); P.nota('vln',k,a/h+.21,b/h*1.02,.2,-.35)
    for a,b,k,v,i in al:
        P.nota('hrp',k,a/h+.2+r.normal(0,.008),1.6,.34 if k>55 else .42,.25)
        if k<62: P.nota('vc',k,a/h+.2,b/h*1.02,.26,.35); 
        if k<57: P.nota('cb',max(28,k-12),a/h+.2,b/h*1.02,.22,.45)
        elif k>=60: P.nota('vla',k,a/h+.2,b/h*1.05,.15,.1)
    P.bitir('KLS_Bach_Air.ogg',T/h+4.5,2.8,.32,-20,2.5)
if __name__=='__main__':
    hava()
    piyano('wtk1-prelude1','KLS_Bach_Prelude.ogg',1.12,3.5,.6,.34)
    piyano('debussy_Ste_Bergamesq_Clair','KLS_Debussy_Clair.ogg',1.08,5,1.0,.3)
    piyano('debussy_Arabesque_1','KLS_Debussy_Arabesque.ogg',.92,4,.7,.32)
