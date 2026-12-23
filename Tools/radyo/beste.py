# Aether9 özgün müzikleri: notalar burada elle yazılıdır; sesler CC0 VSCO-2-CE örnekleridir.
import re, sys, numpy as np
from ornek import *
NT={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(n):
    a=re.match(r'([A-G])([#b]?)(-?\d)$',n); return NT[a[1]]+{'#':1,'b':-1,'':0}[a[2]]+12*(int(a[3])+1)
Q={'':(0,4,7),'m':(0,3,7),'maj7':(0,4,7,11),'m7':(0,3,7,10),'7':(0,4,7,10),'m9':(0,3,7,10,14),'maj9':(0,4,7,11,14),'add9':(0,4,7,14),'sus4':(0,5,7),'sus2':(0,2,7),'6':(0,4,7,9),'m6':(0,3,7,9),'maj7#11':(0,4,7,11,18),'5':(0,7),'madd9':(0,3,7,14),'dim':(0,3,6),'7sus':(0,5,7,10)}
def ak(s):
    c,_,b=s.partition('/'); a=re.match(r'([A-G][#b]?)(.*)$',c); r=m(a[1]+'0')%12; pcs=[(r+x)%12 for x in Q[a[2]]]
    return pcs,(m(b+'0')%12 if b else r)
def ses(pcs,once,lo,hi,n=4):
    """en az hareketle n sesli dizilis"""
    from itertools import combinations
    ad=[x for x in range(lo,hi+1) if x%12 in pcs]; best=None
    for c in combinations(ad,n):
        d=[c[i+1]-c[i] for i in range(n-1)]
        if min(d)<2 or max(d)>12 or len({x%12 for x in c})<min(n,len(pcs)): continue
        k=sum(abs(x-y) for x,y in zip(c,once)) if once else abs(np.mean(c)-(lo+hi)/2)*3
        k+=sum(1.5 for x in d if x<3)
        if best is None or k<best[0]: best=(k,c)
    return best[1]
class Eser:
    def __init__(s,bpm,sn): s.p=Parca(sn+2); s.b=60/bpm; s.sn=sn; s.r=np.random.default_rng(int(bpm*7)); s.once=None
    def n(s,ad,k,vurus,uz,v,pan=0,at=None,oyna=.012): s.p.nota(ad,k,max(0,vurus*s.b+s.r.normal(0,oyna)),uz*s.b,v*(1+s.r.normal(0,.05)),pan,at)
    def ezgi(s,ad,bas,yazi,v=.6,pan=0,okt=0,bag=1.04,dol=None):
        t=bas
        for w in yazi.split():
            if w=='|': continue
            a,u=w.split(':'); u=float(u)
            if a!='-':
                f=1. if dol is None else np.interp(t-bas,*dol)
                s.n(ad,m(a)+12*okt,t,u*bag,v*f*(1.05 if u>=2 else .95),pan)
            t+=u
        return t
    def yay(s,bas,akorlar,v=.4,lo=52,hi=76,bas_v=None,bas_okt=2,dol=None,tut=1.03,cb=True):
        """yayli takim: 4 ses + cello/kontrbas"""
        t=bas; N=['vc','vla','vln','vln']; P=[.35,.12,-.25,-.4]
        for w in akorlar.split():
            if w=='|': continue
            a,u=w.split(':'); u=float(u); pc,b=ak(a); c=ses(pc,s.once,lo,hi); s.once=c
            f=1. if dol is None else np.interp(t-bas,*dol)
            for i,k in enumerate(c): s.n(N[i] if not(N[i]=='vln' and k<55) else 'vla',k,t,u*tut,v*f*(.95 if i<3 else .85),P[i],at=.35 if u>=3 else None)
            bk=b+12*(bas_okt+1); bk=bk if bk>=36 else bk+12
            s.n('vc',bk,t,u*tut,(bas_v or v)*f,.35,at=.3 if u>=3 else None)
            if cb: s.n('cb',bk-12 if bk-12>=28 else bk,t,u*tut,(bas_v or v)*f*.9,.45,at=.3 if u>=3 else None)
            t+=u
        return t
    def kir(s,ad,bas,akorlar,desen,adim,v=.4,lo=48,hi=79,n=5,pan=0,uz=2.,dol=None,son=0):
        """kirik akor: desen = ses sirasi"""
        t=bas; once=None
        for w in akorlar.split():
            if w=='|': continue
            a,u=w.split(':'); u=float(u); pc,b=ak(a); c=ses(pc,once,lo,hi,min(n,5)); once=c
            for i in range(int(round(u/adim))):
                d=desen[i%len(desen)]
                if d is None: continue
                q=t+i*adim; f=1. if dol is None else np.interp(q-bas,*dol)
                s.n(ad,c[d%len(c)]+12*(d//len(c)),q,uz,v*f*(1.12 if i==0 else .9),pan+(.25*(d/4-.5)))
            if son: s.n(ad,b+36,t,u,v*1.05,pan-.2)
            t+=u
        return t
def yuksel(*a): return ([a[i] for i in range(0,len(a),2)],[a[i] for i in range(1,len(a),2)])
def gece_vardiyasi():
    e=Eser(76,152)
    A="Dmaj9:3 Gmaj7/D:3 Dmaj9:3 Em7:3 F#m7:3 Gmaj9:3 Em7:3 A7sus:3"; B="Bm7:3 F#m7:3 Gmaj7:3 Dadd9/F#:3 Em9:3 A7sus:3 Dmaj9:3 A7sus:3".replace('Em9','Em9'.replace('m9','m9'))
    t=e.kir('hrp',0,A,[0,2,4,3,4,2],.5,.42,50,76,5,-.15,3); e.yay(12,"F#m7:3 Gmaj9:3 Em7:3 A7sus:3",.22)
    e.ezgi('ob',t,"F#5:2 E5:1 | D5:2 B4:1 | A4:3 | B4:1 D5:1 E5:1 | F#5:2 A5:1 | G5:2 F#5:.5 E5:.5 | E5:3 | -:3",.42,.1)
    e.kir('hrp',t,A,[0,2,4,3,4,2],.5,.36,50,76,5,-.15,3); t2=e.yay(t,A,.27)
    e.ezgi('vln',t2,"F#5:2 D5:1 | C#5:2 A4:1 | B4:1 D5:1 G5:1 | F#5:3 | G5:2 F#5:.5 E5:.5 | D5:2 E5:1 | F#5:3 | E5:3",.44,-.3)
    e.ezgi('hn',t2,"D4:3 | C#4:3 | B3:3 | A3:3 | B3:3 | D4:3 | C#4:3 | D4:3",.24,.3)
    e.kir('hrp',t2,B,[0,2,4,3,4,2],.5,.36,50,76,5,-.15,3); t3=e.yay(t2,B,.33)
    e.ezgi('fl',t3,"A5:2 F#5:1 | B5:2 A5:1 | F#5:3 | G5:1 F#5:1 E5:1 | C#5:2 E5:1 | D5:2 G5:1 | F#5:2 E5:1 | E5:3",.34,-.1); e.ezgi('ob',t3+24*0,"D5:3 | D5:3 | A4:3 | B4:3 | A4:3 | B4:3 | B4:3 | A4:3",.26,.15)
    e.kir('hrp',t3,A,[0,2,4,3,4,2],.5,.36,50,76,5,-.15,3); t4=e.yay(t3,A,.3)
    e.yay(t4,"Gmaj7:3 Dadd9/F#:3 Em7:3 A7sus:3 Dmaj9:9",.27); e.kir('hrp',t4,"Gmaj7:3 Dadd9/F#:3 Em7:3 A7sus:3 Dmaj9:3",[0,2,4,3,4,2],.5,.34,50,76,5,-.15,3); e.ezgi('ob',t4,"B4:3 | A4:3 | G4:2 B4:1 | A4:2 E5:1 | D5:7",.3,.1); e.n('glk',m('F#6'),t4+15,6,.1)
    e.p.bitir('MUZ_Earth_Operations.ogg',(t4+23)*e.b,2.4,.3)
def uzun_yol():
    e=Eser(104,140); t=0
    OS=[0,2,3,2,4,2,3,2]
    def ost(t,ch,v,dol=None):
        q=t
        for w in ch.split():
            a,u=w.split(':'); u=float(u); pc,b=ak(a); c=ses(pc,None,43,62,3)
            for i in range(int(u*2)):
                f=1. if dol is None else np.interp(q-t,*dol)
                e.n('vc',c[[0,2,1,2][i%4]],q,.42,v*f*(1.25 if i%8==0 else .9),.3,at=.03); 
                if i%2==0: e.n('cb',(b+24 if b+24>=28 else b+36),q,.4,v*f*.9,.45,at=.03)
                q+=.5
        return q
    A="Cm:8 Abmaj7:8 Eb/G:8 Bbsus4:8"; B="Cm:4 Eb:4 Ab:4 Bb:4 Fm7:4 Cm/Eb:4 Ab:4 Bbsus4:4"; C="Eb:4 Bb/D:4 Cm7:4 Ab:4 Eb/G:4 Ab:4 Fm7:4 Bb7sus:4"
    t=ost(0,A,.4,yuksel(0,.4,32,1)); e.ezgi('hn',16,"G3:3 Bb3:1 C4:4 | D4:4 F4:4",.3,.2)
    t1=t; t=ost(t,B,.42); e.yay(t1,B,.24,55,77,cb=False); e.ezgi('hn',t1,"C4:3 D4:1 | Eb4:3 F4:1 | G4:3 Eb4:1 | F4:4 | Ab4:3 G4:1 | Eb4:4 | C4:2 Eb4:2 | F4:4",.46,.2)
    t2=t; t=ost(t,B,.46); e.yay(t2,B,.34,55,79,cb=False); e.ezgi('vln',t2,"G5:3 F5:.5 Eb5:.5 | Bb5:3 Ab5:1 | C6:3 Bb5:.5 Ab5:.5 | F5:4 | Ab5:3 C6:1 | Bb5:3 G5:1 | Eb5:2 C6:2 | Bb5:4",.5,-.3); e.ezgi('hn',t2,"C4:4 | Bb3:4 | C4:4 | D4:4 | F4:4 | G4:4 | Ab4:4 | F4:4",.4,.2)
    t3=t; ost(t,C,.42); t=e.yay(t3,C,.46,55,81); e.ezgi('hn',t3,"Eb4:2 G4:2 | F4:3 Bb3:1 | Eb4:2 G4:2 | Ab4:4 | Bb4:3 Ab4:1 | C5:3 Bb4:1 | Ab4:2 C5:2 | Bb4:4",.55,.15); e.ezgi('vln',t3,"G5:4 | F5:4 | Eb5:2 G5:2 | C6:4 | Bb5:4 | Eb6:4 | C6:2 Ab5:2 | F5:4",.46,-.3)
    for b in range(0,32,4): p=[r for r in sorted(glob.glob(K+'/Percussion/Timpani/*Hit_v3_rr1*'))][ [2,1,2,3,2,3,2,1][b//4] ]; x=oku(p); x*=.42/np.abs(x).max(); j=int((t3+b)*e.b*SR); e.p.b[j:j+len(x)]+=x[:max(0,len(e.p.b)-j)]
    t4=t; e.yay(t4,"Eb:4 Ab/Eb:4 Ebadd9:10",.4,55,79,dol=yuksel(0,1,8,.7,18,.4)); e.ezgi('hn',t4,"G4:4 | Ab4:2 F4:2 | Eb4:9",.36,.2); e.kir('hrp',t4,"Eb:4 Ab/Eb:4 Ebadd9:4",[0,1,2,3,4,5,6,7],.5,.34,51,79,5,-.3,3)
    e.p.bitir('MUZ_Launch.ogg',(t4+19)*e.b,2.2,.26,-19)
def uc_gun():
    e=Eser(58,170); A="Fmaj7#11:3 C/E:3 Dm9:3 Am7:3 Bbmaj9:3 F/A:3 Gm7:3 C7sus:3"; B="Dbmaj7:3 Ab/C:3 Bbm7:3 Gbmaj7:3 Fmaj7#11:3 C/E:3 Bbmaj9:3 C7sus:3"; D=[0,2,3,4,3,2]
    t=e.kir('pno',0,A,D,.5,.4,48,74,5,0,2.6,son=1); t1=t
    e.kir('pno',t1,A,D,.5,.36,48,74,5,0,2.6,son=1); e.yay(t1,A,.17); t=e.ezgi('solo',t1,"E5:2.5 F5:.5 | G5:2 C5:1 | F5:2 E5:1 | C5:3 | D5:2 A5:1 | G5:1.5 F5:.5 C5:1 | D5:2 Bb4:1 | C5:3",.34,-.12)
    t2=t; e.kir('pno',t2,B,D,.5,.38,48,76,5,0,2.6,son=1); e.yay(t2,B,.25); t=e.ezgi('solo',t2,"C5:2 F5:1 | Eb5:2 Ab4:1 | Db5:1.5 C5:.5 Bb4:1 | F5:3 | A5:2 G5:1 | E5:2 C5:1 | D5:1 F5:1 A5:1 | G5:3",.4,-.12); e.ezgi('fl',t2+12,"Bb5:3 | B5:3 | G5:3 | F5:3 | F5:3",.2,.2)
    t3=t; e.kir('pno',t3,A,D,.5,.36,48,74,5,0,2.6,son=1); e.yay(t3,A,.22); t=e.ezgi('vc',t3,"C4:2.5 B3:.5 | G3:3 | A3:2 F3:1 | E3:3 | D4:2 C4:1 | A3:3 | Bb3:2 G3:1 | G3:3",.42,.25)
    e.kir('pno',t,"Fmaj7#11:3 C/E:3 Bbmaj9:3 Fmaj9:3",D,.5,.32,48,74,5,0,3,son=1); e.yay(t,"Fmaj7#11:3 C/E:3 Bbmaj9:3 Fmaj9:7",.2); e.ezgi('solo',t,"E5:3 | C5:3 | D5:3 | C5:6",.26,-.12)
    e.p.bitir('MUZ_Lunar_Transit.ogg',(t+16)*e.b,3.4,.36)
def inis():
    e=Eser(66,150); t=0
    A="Am:8 Am/G:8 Fmaj7:8 Esus4:8"
    def nabiz(t,u,k,v):
        for i in range(int(u)): e.n('cb',k,t+i,.55,v*(1.2 if i%4==0 else .7),.4,at=.03); e.n('vc',k+12,t+i,.4,v*.7*(1.2 if i%4==0 else .7),.3,at=.03)
    for i,k in enumerate((33,31,29,28)): nabiz(i*8,8,k,.36)
    for i,(q,n) in enumerate(((2,'E5'),(6,'C5'),(10,'B4'),(14,'E5'),(18,'A5'),(22,'E5'),(26,'F5'),(30,'E5'))): e.n('pno',m(n),q,5,.42,-.1); e.n('pno',m(n)-12,q+.02,5,.26,.1)
    e.yay(16,"Fmaj7:8 Esus4:8",.16,57,76,cb=False)
    t=32
    for i,k in enumerate((33,36,29,31,26,33,29,28)): nabiz(t+i*4,4,k,.42)
    C="Am:4 C:4 F:4 G:4 Dm7:4 Am/C:4 Fmaj7:4 Esus4:4"; e.yay(t,C,.32,55,77,cb=False,dol=yuksel(0,.5,32,1.1)); e.ezgi('vln',t,"E5:4 | G5:3 E5:1 | A5:4 | B5:3 G5:1 | A5:3 F5:1 | E5:4 | C6:3 A5:1 | B5:4",.38,-.3,dol=yuksel(0,.6,32,1.15)); e.kir('pno',t,C,[0,1,2,1],1,.3,57,79,3,0,1.5)
    t=64; e.yay(t,"Fmaj7:4 G6:4 Am7:4 Em7:4 Fmaj7:4 C/G:4 G7sus:4 G:4".replace('G6','G6'),.4,55,79); e.ezgi('hn',t,"C4:3 D4:1 | E4:4 | C4:3 B3:1 | G3:4 | A3:3 C4:1 | E4:4 | D4:3 C4:1 | D4:4",.36,.2)
    t=96; e.n('pno',m('C3'),t+2,8,.4); 
    e.yay(t+2,"Cadd9:8 F/C:4 Cadd9:12",.24,55,76,dol=yuksel(0,.8,24,.5)); e.kir('pno',t+2,"Cadd9:4 Cadd9:4 F/C:4 Cadd9:4",[0,2,3,4],1,.36,52,76,5,0,4); e.n('glk',m('G6'),t+14,6,.09); e.n('glk',m('E6'),t+18,6,.08)
    e.p.bitir('MUZ_Moon_Landing.ogg',(t+27)*e.b,3.,.32)
def yuva():
    e=Eser(84,160); A="G:4 Em7:4 Cmaj7:4 D7sus:4 G/B:4 C6:4 Am7:4 D7sus:4"; B="Em7:4 Bm7:4 Cmaj9:4 G/B:4 Am7:4 G/B:4 C6:4 D7sus:4"; D=[0,2,4,2,3,2,4,2]
    t=e.kir('pno',0,A,D,.5,.36,50,76,5,-.05,2,son=1); t1=t
    e.kir('pno',t1,A,D,.5,.33,50,76,5,-.05,2,son=1); t=e.ezgi('fl',t1,"D5:1.5 E5:.5 G5:2 | B5:3 A5:1 | G5:1.5 E5:.5 D5:2 | E5:3 -:1 | D5:1.5 E5:.5 G5:2 | A5:2 G5:2 | E5:1.5 G5:.5 A5:2 | A5:3 -:1",.36,.1); e.yay(t1,A,.18)
    t2=t; e.kir('pno',t2,B,D,.5,.34,50,76,5,-.05,2,son=1); t=e.yay(t2,B,.27); e.ezgi('vln',t2,"G5:2 F#5:1 E5:1 | D5:3 B4:1 | E5:2 D5:1 E5:1 | G5:4 | C5:2 E5:1 G5:1 | D5:4 | E5:2 G5:1 A5:1 | A5:4",.36,-.3)
    t3=t; e.kir('pno',t3,A,D,.5,.34,50,76,5,-.05,2,son=1); t=e.yay(t3,A,.25); e.ezgi('ob',t3,"D5:1.5 E5:.5 G5:2 | B4:3 A4:1 | G4:1.5 E5:.5 D5:2 | E5:3 -:1 | D5:1.5 E5:.5 G5:2 | A5:2 G5:2 | E5:1.5 G5:.5 A5:2 | F#5:3 -:1",.32,.15); e.ezgi('vc',t3,"B3:4 | G3:4 | E4:4 | A3:4 | D4:4 | C4:4 | C4:4 | A3:4",.28,.3)
    t4=t; e.kir('pno',t4,"Cmaj7:4 G/B:4 Am7:4 D7sus:4 Gadd9:4",D,.5,.32,50,76,5,-.05,2.6,son=1); e.yay(t4,"Cmaj7:4 G/B:4 Am7:4 D7sus:4 Gadd9:10",.24); e.ezgi('fl',t4,"G5:4 | D5:4 | E5:2 G5:2 | A5:4 | G5:8",.26,.1)
    e.p.bitir('MUZ_Moonbase.ogg',(t4+27)*e.b,2.,.26)
def uzak():
    e=Eser(50,170); t=0
    for i,(a,u) in enumerate((('Em',12),('Fmaj7/E',12),('Em',12),('Dm6/E',12),('Cmaj7#11/E',12),('Em',16))):
        e.yay(t,f"{a}:{u}",.2+.03*min(i,4),52,74,bas_v=.3,dol=yuksel(0,.7,u/2,1.1,u,.6)); e.n('cb',28,t,u,.3,.3,at=1.5); t+=u
    for q,n,v in ((3,'B6',.09),(5.5,'E6',.08),(10,'F#6',.07),(17,'C7',.08),(20,'A6',.08),(28,'B6',.09),(31.5,'G6',.08),(41,'F6',.08),(45,'A6',.07),(53,'F#6',.09),(56,'B6',.08),(66,'E6',.1),(71,'B6',.07)): e.n('glk',m(n),q,6,v,np.sin(q)*.5)
    e.ezgi('hn',24,"E4:4 | G4:3 F#4:1 | B3:4",.2,.4); e.ezgi('solo',36,"A5:4 | B5:2 A5:2 | F5:4 | E5:3 F#5:1 | G5:4 | F#5:2 B4:2 | E5:8",.26,-.2)
    for q,n in ((0,'E2'),(12,'F2'),(24,'E2'),(36,'D2'),(48,'C2'),(60,'E2'),(8,'B4'),(20,'E5'),(33,'D5'),(46,'A4'),(57,'E5'),(69,'B4')): e.n('pno',m(n),q,8,.34,0)
    e.p.bitir('MUZ_Deep_Space.ogg',(t+3)*e.b,5.,.46,-21,6)
def ev():
    e=Eser(68,170); A="Bb:4 F/A:4 Gm7:4 Eb:4 Bb/D:4 Eb:4 Cm7:4 F7sus:4"; B="Gm:4 Dm7:4 Eb:4 Bb/D:4 Cm7:4 Bb/D:4 Eb6:4 F:4"
    T="D4:3 F4:1 | F4:3 C4:1 | D4:2 Bb3:2 | G4:4 | F4:3 D4:1 | Eb4:2 G4:2 | F4:3 Eb4:1 | C4:4"
    e.ezgi('hn',0,T,.36,.15); t=e.yay(0,A,.18,50,70)
    t1=t; e.ezgi('vln',t1,T,.4,-.3,1); e.ezgi('hn',t1,"Bb3:4 | A3:4 | Bb3:4 | Bb3:4 | Bb3:4 | Bb3:4 | C4:4 | A3:4",.2,.2); e.kir('hrp',t1,A,[0,1,2,3,4,3,2,1],.5,.3,50,77,5,-.2,2.5); t=e.yay(t1,A,.3)
    t2=t; e.kir('hrp',t2,B,[0,1,2,3,4,3,2,1],.5,.32,50,77,5,-.2,2.5); t=e.yay(t2,B,.36,55,79); e.ezgi('vln',t2,"Bb5:3 A5:1 | F5:4 | G5:3 Bb5:1 | F5:4 | Eb5:2 G5:2 | F5:3 D5:1 | G5:2 C6:2 | A5:4",.42,-.3); e.ezgi('ob',t2+16,"G4:4 | F4:4 | Bb4:4 | C5:4",.26,.1)
    t3=t; e.kir('hrp',t3,A,[0,1,2,3,4,3,2,1],.5,.32,50,77,5,-.2,2.5); t=e.yay(t3,A,.42,55,79); e.ezgi('vln',t3,T,.46,-.3,1); e.ezgi('hn',t3,T,.36,.2); 
    t4=t; e.yay(t4,"Eb:4 Bb/D:4 Cm7:4 F7sus:4 Bbadd9:9",.32,53,77,dol=yuksel(0,1,16,.7,25,.5)); e.ezgi('hn',t4,"G4:4 | F4:4 | Eb4:4 | C4:4 | D4:8",.28,.2); e.kir('hrp',t4+16,"Bbadd9:4",[0,1,2,3,4,5,6,7],.5,.28,50,77,5,-.2,4)
    e.p.bitir('MUZ_Earth_Return.ogg',(t4+27)*e.b,2.8,.32)
def kizil():
    e=Eser(120,170); D=[0,2,4,3,2, 1,3,4,2,3]; A="Dm7:10 G/D:10 Dm7:10 C/D:10"; B="Bbmaj7:10 C6:10 Dm7:10 Am7:10 Bbmaj7:10 F/A:10 Gm7:10 C7sus:10"
    t=e.kir('hrp',0,A,D,.5,.4,50,76,5,-.2,2,dol=yuksel(0,.6,20,1)); 
    for i in range(0,40,5): e.n('cb',38 if 38>=28 else 38,i,3,.3,.4); e.n('vc',50,i+3,1.8,.24,.3)
    t1=t; e.kir('hrp',t1,A+' '+A,D,.5,.38,50,76,5,-.2,2); t=e.yay(t1,A+' '+A,.2,53,74)
    e.ezgi('vc',t1,"D4:6 E4:4 | F4:5 D4:5 | G4:6 F4:2 E4:2 | D4:10",.42,.25); e.ezgi('hn',t1+40,"A3:3 D4:7 | B3:3 D4:3 G4:4 | F4:5 E4:5 | C4:3 D4:7",.36,.15)
    t2=t; e.kir('hrp',t2,B,D,.5,.38,50,77,5,-.2,2); t=e.yay(t2,B,.32,55,79); e.ezgi('vln',t2,"D5:3 F5:2 A5:5 | G5:5 E5:5 | F5:3 G5:2 A5:5 | C6:5 A5:5 | Bb5:5 A5:3 F5:2 | A5:5 C6:5 | Bb5:3 A5:2 G5:5 | G5:10",.42,-.3); e.ezgi('hn',t2+40,"F4:10 | A4:10 | Bb4:5 G4:5 | G4:10",.38,.15)
    t3=t; e.kir('hrp',t3,A,D,.5,.36,50,76,5,-.2,2,dol=yuksel(0,1,40,.6)); t=e.yay(t3,A,.26,53,74,dol=yuksel(0,1,40,.6)); e.ezgi('hn',t3,"A3:3 D4:7 | B3:3 D4:3 G4:4 | F4:5 E4:5 | D4:10",.32,.15); e.yay(t,"Dsus2:14",.2,53,74); e.n('glk',m('A6'),t,8,.08)
    e.p.bitir('MUZ_Mars_Initiative.ogg',(t+20)*e.b,2.8,.3)
if __name__=='__main__':
    F=dict(op=gece_vardiyasi,la=uzun_yol,tr=uc_gun,ln=inis,mb=yuva,ds=uzak,er=ev,ma=kizil)
    for k in (sys.argv[1:] or F): F[k]()
