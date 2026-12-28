"""AĞIR KURTARMA'nın kendi müziği (sahip, 28 Aralık 2026 16:07: "Bu görevin müzikleri olmak zorunda"). Beste bizim; çalan gerçek kayıtlar VSCO 2 CE (CC0), a9_my_muzik.py'nin orkestrası ve salonu.
yol: Eddie'nin sabahı. Sol majör, 88 vuruş; yürüyen bas ve piyano, çello ezgisi, sonra kemanlar. sicak: su ısınırken. Mi minör, 72 vuruş; tek notada ısrar eden çello, altta kontrbas, uzaktan timpani; ezgi yok, soru var.
python3 Tools/a9_ak_muzik.py <vsco> <yol|sicak>"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));VS,NE=sys.argv[1:3];C=H+'/../Kaynak_Varliklar/Florida/AgirKurtarma/gorev/ses/SW_AK_Muzik%s.wav'%dict(yol='Yol',sicak='Sicak')[NE]
sys.argv=['x',VS,'/tmp/w/%s.wav'%NE];os.makedirs('/tmp/w',exist_ok=True);s=open(H+'/a9_my_muzik.py',encoding='utf-8').read();B,O=(88.,40) if NE=='yol' else (72.,24)
exec(s[:s.index('# armoni')].replace('BPM=66.','BPM=%f'%B).replace('OLC=52','OLC=%d'%O).replace('default_rng(1969)','default_rng(%d)'%(1609 if NE=='yol' else 1610)))
def ust(q,o): return q[:-1]+str(int(q[-1])+o)
if NE=='yol':
    # G  D/F#  Em  C | G/B  C  Am7  D
    BA=['g1','f#1','e1','c2','b1','c2','a1','d2'];AK=[('g3','b3','d4'),('f#3','a3','d4'),('g3','b3','e4'),('g3','c4','e4'),('g3','b3','d4'),('g3','c4','e4'),('a3','c4','e4'),('f#3','a3','d4')]
    EZ=[[('d4',0,1),('g4',1,1.5),('a4',2.5,.5),('b4',3,1)],[('a4',0,2.5),('f#4',2.5,1.5)],[('g4',0,1),('e4',1,1.5),('d4',2.5,.5),('b3',3,1)],[('c4',0,3),('d4',3,1)],[('d4',0,1),('g4',1,1.5),('a4',2.5,.5),('b4',3,1)],[('c5',0,1.5),('b4',1.5,.5),('a4',2,2)],[('g4',0,1.5),('a4',1.5,.5),('c5',2,1),('b4',3,1)],[('a4',0,4)]]
    for b in range(O):
        k=b%8;bol=b//8;son=b>=36;g=(.32,.38,.44,.36,.30)[bol]
        # yürüyen kamyon: kontrbas 1 ve 3'te, piyano aralarda; hafif ileri yaslanır
        if not son or b%2==0:
            cal('bas',ust(BA[k],1) if nt(BA[k])<28 else BA[k],b,0,1.1,g*1.0,at=.012,bi=.25);cal('bas',ust(BA[k],1),b,2,.9,g*.72,at=.012,bi=.22)
            for v0,j in((.5,0),(1,1),(1.5,2),(2.5,1),(3,2),(3.5,0)): cal('piy',AK[k][j],b,v0,.45,g*(.62 if v0%1 else .82)*r.uniform(.9,1.06),bi=.35)
        if b%4==0: 
            for i,d in enumerate(AK[k]): cal('arp',ust(d,1),b,i*.25,2,g*.55,bi=1.2)
        for n_,v0,su in ([] if son else EZ[k]):
            if bol==0 and b>=4: cal('piy',ust(n_,1),b,v0,su,.44*r.uniform(.94,1.05),bi=.8)
            if bol in(1,3): cal('cel',ust(n_,-1),b,v0,su,.62,at=.07,bi=.35,kab=.3)
            if bol==2: cal('vln',n_,b,v0,su,.52,at=.09,bi=.4,kab=.3);cal('cel',ust(n_,-1),b,v0,su,.46,at=.07,bi=.4,kab=.3)
            if bol==3: cal('flu',ust(n_,1),b,v0,su,.34,at=.06,bi=.3,kab=.3)
            if bol==4: cal('piy',ust(n_,1),b,v0,su,.36,bi=.9)
        if bol in(1,2,3) and not son:
            for j,d in enumerate(AK[k][:2]): cal('vla',d,b,0,4,g*.5,at=.3,bi=.6,kab=.2)
            if bol==2: cal('kor',AK[k][0],b,0,4,.30,at=.2,bi=.6,kab=.2)
        if son and b==36:
            for a_,n_,q in(('bas','g2',.36),('cel','d3',.36),('vla','b3',.32),('vln','g4',.26),('piy','g3',.34),('arp','d5',.3)): cal(a_,n_,b,0,10,q,at=.6,bi=4.)
else:
    AR=['e2','e2','c2','d2','e2','e2','a1','b1']
    for b in range(O):
        k=b%8;u=b/(O-1.);g=.26+.34*u
        cal('bas',AR[k] if nt(AR[k])>=28 else ust(AR[k],1),b,0,4,g*.95,at=.35,bi=.8,kab=.25)
        for i in range(8 if b>=8 else 4): cal('cel','e3' if (i%8)!=(5 if b>=16 else 9) else 'f3',b,i*(.5 if b>=8 else 1.),.38,g*(.95 if i%4==0 else .66)*r.uniform(.92,1.06),at=.02,bi=.16)      # ısrar eden nota: ibre
        if b>=4: cal('vla','b3' if k%4<2 else 'c4',b,0,4,g*.55,at=.8,bi=.9,kab=.5)
        if b>=12: cal('vln',('e5','e5','f5','e5')[k%4],b,0,4,g*.34,at=1.2,bi=1.,kab=.5)
        if b in(7,15,21): cal('tim','e2',b,1,3,.18+.2*u,at=1.8,bi=.5)
        if b in(9,13,17,20): cal('kor','b2' if b!=17 else 'c3',b,0,3,.28+.15*u,at=.3,bi=.7,kab=.5)
exec(s[s.index('# salon'):].replace('OLC*4*V+8','OLC*4*V+%g'%(4 if NE=='yol' else 3)).replace('10**(-20/20)','10**(-21/20)'))
os.replace(sys.argv[2],C);print(C)
